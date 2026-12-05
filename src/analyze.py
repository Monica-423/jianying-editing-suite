"""Analyze prepared footage using the project's dedicated Agent Plan credential."""
import asyncio
import json
from pathlib import Path
import subprocess
import tempfile

from portable import dump, read, sha


def analyze(project):
    from pipeline import config
    from vision import analyze as vision
    from volc_audio import recognize

    cfg = config()
    if not cfg.get("VOLC_AGENT_API_KEY"):
        raise ValueError("Configure your Agent Plan key to analyze footage")
    project = Path(project).resolve()
    engineering = project / "engineering"
    evidence = engineering / "analysis"
    evidence.mkdir(exist_ok=True)
    report = {}
    prompt = "描述每张图可见的主体、动作、镜头运动线索与细节。区分确定和待核，按图片顺序回答。"
    for row in read(project / "sources.json"):
        source = Path(row["path"])
        tag = row["id"]
        if sha(source) != row["sha256"]:
            raise ValueError(f"Source changed since preparation: {tag}")
        frames = sorted(engineering.glob(f"{tag}-[0-9][0-9][0-9].jpg"))
        if frames:
            selected = [frames[i] for i in sorted({0, len(frames) // 2, len(frames) - 1})]
        else:
            selected = [engineering / f"{tag}-head.jpg"]
        imagery = vision(selected, prompt, evidence / f"{tag}-vision")
        transcripts = []
        probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a",
                                         "-show_entries", "stream=index", "-of", "csv=p=0", str(source)])
        if probe.strip():
            for start in range(0, (row["duration_us"] + 999999) // 1000000, 30):
                target = evidence / f"{tag}-asr-{start}.json"
                pending = target.with_suffix(".pending")
                if target.is_file():
                    transcripts.append(read(target))
                    continue
                if pending.exists():
                    raise ValueError(f"Reconcile the previous ASR request before rerunning: {pending.name}")
                with tempfile.TemporaryDirectory(dir=evidence) as scratch:
                    audio = Path(scratch) / "chunk.pcm"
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
        report[tag] = {"source_sha256": row["sha256"], "frames": [p.name for p in selected],
                       "vision": imagery, "transcripts": transcripts}
    (evidence / "analysis.json").write_bytes(dump(report))
    return {"sources": len(report), "analysis": str(evidence / "analysis.json")}
