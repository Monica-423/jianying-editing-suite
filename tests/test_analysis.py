import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "third-party/jianying-draft-collab/skills/jianying-draft-collab/assets/runtime/scripts"))
import portable
from analyze import analyze, _structured_scenes


class UnsupportedVideoInput(ValueError):
    pass


class AnalysisTests(unittest.TestCase):
    def test_scene_intervals_are_validated_and_shifted_to_source_time(self):
        text = json.dumps({"overall": "人物行走", "scenes": [
            {"start_seconds": 1.25, "end_seconds": 2.5, "subject": "行人"},
        ]})
        self.assertEqual(_structured_scenes(text, 30_000_000, 60_000_000)[0]["start_us"],
                         31_250_000)
        self.assertIsNone(_structured_scenes(
            '{"scenes":[{"start_seconds":2,"end_seconds":1}]}', 0, 3_000_000))

    def test_partial_direct_video_rejection_resumes_as_timed_agent_plan_frames(self):
        with TemporaryDirectory() as folder:
            project = Path(folder)
            engineering = project / "engineering"
            engineering.mkdir()
            source = project / "source.mp4"
            source.write_bytes(b"stable video source")
            for name in ("S001-001.jpg", "S001-002.jpg", "S001-head.jpg", "S001-tail.jpg"):
                (engineering / name).write_bytes(name.encode())
            (project / "sources.json").write_bytes(portable.dump([{
                "id": "S001", "path": str(source), "sha256": portable.sha(source),
                "duration_us": 31_000_000,
            }]))

            calls = []

            def video_request(path, prompt, output):
                calls.append((Path(path).name, prompt))
                if len(calls) == 2:
                    raise UnsupportedVideoInput("unsupported")
                return {"id": "timed-frames", "output": [{"type": "message", "content": [
                    {"type": "output_text", "text": '{"overall":"行人进入画面", "scenes":[]}'},
                ]}]}

            def frame_request(frames, prompt, output):
                calls.append(([Path(frame).name for frame in frames], prompt))
                return {"id": "timed-frames", "output": [{"type": "message", "content": [
                    {"type": "output_text", "text": '{"overall":"行人进入画面", "scenes":[]}'},
                ]}]}

            def encode_clip(command, **kwargs):
                Path(command[-1]).touch()

            modules = {
                "pipeline": SimpleNamespace(config=lambda: {"VOLC_AGENT_API_KEY": "fixture"}),
                "vision": SimpleNamespace(
                    UnsupportedVideoInput=UnsupportedVideoInput,
                    analyze=frame_request,
                    analyze_video=video_request,
                    output_text=lambda response: "\n".join(
                        content["text"] for item in response["output"]
                        for content in item["content"] if content["type"] == "output_text"
                    ),
                ),
                "volc_audio": SimpleNamespace(recognize=lambda pcm, cfg: {"words": []}),
            }
            with patch.dict(sys.modules, modules), \
                    patch("analyze.subprocess.run", side_effect=encode_clip), \
                    patch("analyze.subprocess.check_output", return_value=b""):
                result = analyze(project)

            report = json.loads(Path(result["analysis"]).read_text(encoding="utf-8-sig"))
            understanding = report["S001"]["video_understanding"]
            self.assertEqual(understanding["mode"], "agent_plan_video_with_timed_frame_fallback")
            self.assertEqual(understanding["chunks"][0]["response_id"], "timed-frames")
            self.assertEqual(len(understanding["chunks"]), 2)
            self.assertEqual([row["mode"] for row in understanding["chunks"]],
                             ["agent_plan_video", "agent_plan_timed_frames"])
            self.assertEqual(understanding["chunks"][0]["scene_parse"], "validated")
            self.assertEqual([row["timestamp_us"] for row in understanding["frames"]],
                             [30_125_000, 30_375_000, 30_625_000, 30_875_000])
            self.assertTrue(all((project / row["path"]).is_file()
                                for row in understanding["frames"]))
            self.assertEqual(calls[0][0], "000000000000.mp4")
            self.assertIn("30.000", calls[-1][1])
            self.assertIn("31.000", calls[-1][1])


if __name__ == "__main__":
    unittest.main()
