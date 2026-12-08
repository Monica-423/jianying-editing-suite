"""Analyze prepared footage using the project's dedicated Agent Plan credential."""
import asyncio
import json
import math
from pathlib import Path
import subprocess
import tempfile

from portable import dump, read, sha


CHUNK_US = 30_000_000
FRAME_SAMPLES_PER_CHUNK = 4


def chunk_ranges(duration_us):
    return [(start, min(start + CHUNK_US, duration_us))
            for start in range(0, duration_us, CHUNK_US)]


def frame_timestamps(start_us, end_us):
    length = end_us - start_us
    return [start_us + min(length - 1, round((index + 0.5) * length / FRAME_SAMPLES_PER_CHUNK))
            for index in range(FRAME_SAMPLES_PER_CHUNK)]


def _structured_scenes(text, start_us, end_us):
    """Return validated scene intervals when the model follows the JSON contract."""
    try:
        result = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        return None
    if not isinstance(result, dict) or not isinstance(result.get("scenes"), list):
        return None
    scenes = []
    length_seconds = (end_us - start_us) / 1_000_000
    for item in result["scenes"]:
        if not isinstance(item, dict):
            return None
        try:
            scene_start = float(item["start_seconds"])
            scene_end = float(item["end_seconds"])
        except (KeyError, TypeError, ValueError):
            return None
        if (not math.isfinite(scene_start) or not math.isfinite(scene_end) or
                scene_start < 0 or scene_end <= scene_start or scene_end > length_seconds):
            return None
        scenes.append({**item,
                       "start_us": start_us + round(scene_start * 1_000_000),
                       "end_us": start_us + round(scene_end * 1_000_000)})
    return scenes


def _chunk_record(response, start_us, end_us, text, frames=None):
    record = {"start_us": start_us, "end_us": end_us,
              "response_id": response.get("id"), "text": text}
    scenes = _structured_scenes(text, start_us, end_us)
    if scenes is not None:
        record["scenes"] = scenes
        record["scene_parse"] = "validated"
    else:
        record["scene_parse"] = "unavailable_or_invalid"
    if frames:
        record["frames"] = frames
    return record


def analyze(project):
    from pipeline import config
    from vision import UnsupportedVideoInput, analyze as vision, analyze_video, output_text
    from volc_audio import recognize

    cfg = config()
    if not cfg.get("VOLC_AGENT_API_KEY"):
        raise ValueError("Configure your Agent Plan key to analyze footage")
    project = Path(project).resolve()
    engineering = project / "engineering"
    evidence = engineering / "analysis"
    evidence.mkdir(exist_ok=True)
    report = {}
    prompt = (
        "你是视频剪辑分析员。请只依据给出的画面分析，严格输出 JSON，不要 Markdown。"
        "格式为 {\"overall\":\"场景与动作顺序\",\"scenes\":[{\"start_seconds\":0.0,"
        "\"end_seconds\":1.0,\"subject\":\"可见主体\",\"action\":\"画面动作\","
        "\"camera\":\"机位或运动变化\",\"edit_in\":\"建议入点依据\","
        "\"edit_out\":\"建议出点依据\",\"uncertainties\":[]}]}。"
        "秒数相对本次片段。区分画面事实与推断，不要补写画面之外的地点或事件。"
    )
    for row in read(project / "sources.json"):
        source = Path(row["path"])
        tag = row["id"]
        if sha(source) != row["sha256"]:
            raise ValueError(f"Source changed since preparation: {tag}")
        duration_us = row["duration_us"]
        video_model = cfg.get("VIDEO_MODEL") or cfg.get("VISION_MODEL", "doubao-seed-2.1-pro")
        video_chunks = []
        mode = "agent_plan_video"
        fallback_from = None
        ranges = chunk_ranges(duration_us)
        with tempfile.TemporaryDirectory(prefix=f"{tag}-video-") as scratch:
            scratch_path = Path(scratch)
            for chunk_index, (start_us, end_us) in enumerate(ranges):
                clip = scratch_path / f"{start_us:012d}.mp4"
                subprocess.run([
                    "ffmpeg", "-v", "error", "-nostdin", "-y", "-threads", "2",
                    "-ss", f"{start_us / 1_000_000:.6f}", "-i", str(source),
                    "-t", f"{(end_us - start_us) / 1_000_000:.6f}",
                    "-vf", "fps=2,scale=640:640:force_original_aspect_ratio=decrease:force_divisible_by=2",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(clip),
                ], check=True)
                chunk_prompt = (prompt + f" 本片段对应原片 {start_us / 1e6:.3f} 到 "
                                f"{end_us / 1e6:.3f} 秒。")
                try:
                    response = analyze_video(clip, chunk_prompt, evidence / f"{tag}-video")
                except UnsupportedVideoInput:
                    fallback_from = chunk_index
                    break
                description = output_text(response)
                if not description:
                    raise ValueError(f"{tag}: Agent Plan returned no readable video analysis")
                chunk_record = _chunk_record(response, start_us, end_us, description)
                chunk_record["mode"] = "agent_plan_video"
                chunk_record["model"] = video_model
                video_chunks.append(chunk_record)

            frame_records = []
            if fallback_from is not None:
                mode = "agent_plan_video_with_timed_frame_fallback"
                frame_directory = evidence / f"{tag}-frames"
                frame_directory.mkdir(exist_ok=True)
                for start_us, end_us in ranges[fallback_from:]:
                    frames = []
                    records = []
                    for sample_number, timestamp_us in enumerate(frame_timestamps(start_us, end_us)):
                        frame = frame_directory / f"{start_us:012d}-{sample_number:02d}.jpg"
                        subprocess.run([
                            "ffmpeg", "-v", "error", "-nostdin", "-y", "-threads", "2",
                            "-ss", f"{timestamp_us / 1_000_000:.6f}", "-i", str(source),
                            "-frames:v", "1", "-vf", "scale=960:960:force_original_aspect_ratio=decrease",
                            "-q:v", "3", str(frame),
                        ], check=True)
                        frames.append(frame)
                        records.append({"path": str(frame.relative_to(project)),
                                        "timestamp_us": timestamp_us})
                    frame_times = ", ".join(
                        f"第 {index + 1} 张对应原片 {timestamp / 1_000_000:.3f} 秒"
                        for index, timestamp in enumerate(row["timestamp_us"] for row in records)
                    )
                    frame_prompt = (prompt + f" 本次所给帧属于原片 {start_us / 1e6:.3f} 到 "
                                    f"{end_us / 1e6:.3f} 秒。图像按顺序对应：{frame_times}。"
                                    "按所列时间顺序分析，"
                                    "只描述可见画面，不推断帧间未显示的动作。")
                    response = vision(frames, frame_prompt, evidence / f"{tag}-frame-analysis")
                    description = output_text(response)
                    if not description:
                        raise ValueError(f"{tag}: Agent Plan returned no readable frame analysis")
                    chunk_record = _chunk_record(response, start_us, end_us,
                                                 description, records)
                    chunk_record["mode"] = "agent_plan_timed_frames"
                    chunk_record["model"] = cfg.get("VISION_MODEL", "doubao-seed-2.1-pro")
                    video_chunks.append(chunk_record)
                    frame_records.extend(records)
                if fallback_from == 0:
                    mode = "agent_plan_timed_frames"
            models = sorted({chunk["model"] for chunk in video_chunks})

        transcripts = []
        probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a",
                                         "-show_entries", "stream=index", "-of", "csv=p=0", str(source)])
        if probe.strip():
            for start in range(0, (duration_us + 999999) // 1000000, 30):
                target = evidence / f"{tag}-asr-{start}.json"
                pending = target.with_suffix(".pending")
                if target.is_file():
                    transcripts.append(read(target))
                    continue
                if pending.exists():
                    raise ValueError(f"Reconcile the previous ASR request before rerunning: {pending.name}")
                with tempfile.TemporaryDirectory(dir=evidence) as audio_scratch:
                    audio = Path(audio_scratch) / "chunk.pcm"
                    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(start), "-i", str(source),
                                    "-map", "0:a:0", "-t", "30", "-vn", "-ac", "1", "-ar", "16000",
                                    "-f", "s16le", str(audio)], check=True)
                    pcm = audio.read_bytes()
                    if not pcm:
                        continue
                    with pending.open("x", encoding="utf-8") as stream:
                        json.dump({"source_sha256": row["sha256"], "offset_seconds": start}, stream)
                    result = asyncio.run(recognize(pcm, cfg))
                record = {"offset_seconds": start, "words": result["words"], "log_id": result.get("log_id")}
                temporary = target.with_suffix(".tmp")
                temporary.write_bytes(dump(record))
                temporary.replace(target)
                pending.unlink()
                transcripts.append(record)
        report[tag] = {
            "source_sha256": row["sha256"],
            "video_understanding": {
                "mode": mode,
                "model": models[0] if len(models) == 1 else "mixed",
                "models": models,
                "duration_us": duration_us,
                "chunk_duration_us": CHUNK_US,
                "chunks": video_chunks,
                "frames": frame_records,
            },
            "transcripts": transcripts,
        }
    (evidence / "analysis.json").write_bytes(dump(report))
    return {"sources": len(report), "analysis": str(evidence / "analysis.json")}
