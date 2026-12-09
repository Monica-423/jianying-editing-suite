from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import importlib.util
import json
import subprocess
import sys
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import portable
from suite import prepare_inputs, publish_delivery, restore


class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.draft = self.root / "source"
        self.draft.mkdir()
        self.media = self.root / "raw.mp4"
        self.media.write_bytes(b"synthetic-media")
        timeline = {"materials": {"videos": [{"id": "clip", "path": str(self.media)}]},
                    "tracks": [{"type": "video", "segments": [{"material_id": "clip"}]}]}
        (self.draft / "draft_content.json").write_bytes(portable.dump(timeline))
        (self.draft / "draft_meta_info.json").write_bytes(portable.dump({"draft_id": "original", "tm_duration": 3000000}))
        self.zip = self.root / "example.zip"

    def test_rebased_copy_with_source_unavailable(self):
        portable.pack(self.draft, self.zip, json.loads)
        source_digest = portable.sha(self.draft / "draft_content.json")
        self.media.rename(self.root / "moved-away.mp4")
        output = self.root / "恢复目录 with spaces"
        output.mkdir()
        portable.extract(self.zip, output)
        portable.relink(output, output, output, "new-identity")
        timeline = portable.read(output / "draft_content.json")
        asset = Path(timeline["materials"]["videos"][0]["path"])
        self.assertEqual(asset.read_bytes(), b"synthetic-media")
        self.assertEqual(asset.parent, output / "media")
        self.assertEqual(portable.sha(self.draft / "draft_content.json"), source_digest)

    def test_empty_optional_business_config_and_undecodable_timeline(self):
        (self.draft / "draft_biz_config.json").touch()
        portable.pack(self.draft, self.zip, json.loads)
        with zipfile.ZipFile(self.zip) as archive:
            self.assertNotIn("draft/draft_biz_config.json", archive.namelist())

        timeline = self.draft / "draft_content.json"
        timeline.write_bytes(b"opaque saved draft")
        invalid = self.root / "undecodable.zip"
        with self.assertRaisesRegex(ValueError, "Cannot decode draft_content.json"):
            portable.pack(self.draft, invalid, json.loads)
        self.assertFalse(invalid.exists())
        self.assertEqual(timeline.read_bytes(), b"opaque saved draft")

    def test_rejects_missing_or_tampered_media_and_unsafe_member(self):
        portable.pack(self.draft, self.zip, json.loads)
        with zipfile.ZipFile(self.zip) as original:
            payload = {name: original.read(name) for name in original.namelist()}
        media = next(name for name in payload if name.startswith("media/"))
        for case, override in (("tampered", {**payload, media: b"bad-data"}),
                               ("missing", {k: v for k, v in payload.items() if k != media}),
                               ("unsafe", {**payload, "../outside": b"bad"})):
            with self.subTest(case=case):
                bad = self.root / (case + ".zip")
                with zipfile.ZipFile(bad, "x") as archive:
                    for name, data in override.items():
                        archive.writestr(name, data)
                with self.assertRaises(ValueError):
                    portable.extract(bad, self.root / "unpacked")
                self.assertFalse((self.root / "unpacked").exists())
        self.media.unlink()
        with self.assertRaises(FileNotFoundError):
            portable.pack(self.draft, self.root / "missing-source.zip", json.loads)

    def test_register_resume_and_duplicate_with_mocked_native_reader(self):
        portable.pack(self.draft, self.zip, json.loads)
        projects = self.root / "Projects"
        projects.mkdir()
        running = [True]

        def validate(path, app):
            asset = portable.read(path / "draft_content.json")["materials"]["videos"][0]["path"]
            self.assertTrue(Path(asset).is_file())
            return {"native_read": "passed"}

        with patch.dict(sys.modules, {
            "draft_backend": SimpleNamespace(running=lambda: running[0]),
            "native_bridge": SimpleNamespace(validate=validate),
        }):
            with self.assertRaisesRegex(ValueError, "exit Jianying"):
                restore(self.zip, projects, "草稿", None, True)
            running[0] = False
            staged = restore(self.zip, projects, "草稿", None, False)
            self.assertFalse(staged["registered"])
            installed = restore(self.zip, projects, "草稿", None, True)
            self.assertTrue(installed["registered"])
            self.assertTrue(restore(self.zip, projects, "草稿", None, True)["reused"])
        index = portable.read(projects / "root_meta_info.json")
        self.assertEqual(index["draft_ids"], 1)
        self.assertEqual(index["all_draft_store"][0]["draft_name"], "草稿")

    def test_preserves_index_changed_during_registration(self):
        portable.pack(self.draft, self.zip, json.loads)
        projects = self.root / "Projects"
        projects.mkdir()
        existing = {"root_path": str(projects), "all_draft_store": [], "draft_ids": 0}
        index = projects / "root_meta_info.json"
        index.write_bytes(portable.dump(existing))
        concurrent = {**existing, "user_field": "new value"}

        def validate(path, app):
            index.write_bytes(portable.dump(concurrent))
            return {"native_read": "passed"}

        with patch.dict(sys.modules, {
            "draft_backend": SimpleNamespace(running=lambda: False),
            "native_bridge": SimpleNamespace(validate=validate),
        }):
            with self.assertRaisesRegex(ValueError, "index changed"):
                restore(self.zip, projects, "草稿", None, True)
        self.assertEqual(portable.read(index), concurrent)

    def test_registration_records_indexed_draft_and_pending_interface_checks(self):
        from suite import record_registration, record_ui_verification

        project = self.root / "suite-project"
        (project / "engineering").mkdir(parents=True)
        (project / "state.json").write_bytes(portable.dump({"stage": "built"}))
        projects = self.root / "Projects"
        destination = projects / "已登记草稿"
        destination.mkdir(parents=True)
        (destination / "draft_meta_info.json").write_bytes(portable.dump({"draft_id": "registered-id"}))
        archive = self.root / "draft.zip"
        archive.write_bytes(b"verified archive")
        (projects / "root_meta_info.json").write_bytes(portable.dump({"all_draft_store": [{
            "draft_id": "registered-id", "draft_fold_path": str(destination),
        }]}))

        receipt = record_registration(project, archive, {
            "draft": str(destination), "registered": True, "native_read": "passed",
        })
        self.assertTrue(receipt["homepage_indexed"])
        saved = portable.read(project / "engineering/registration.json")
        state = portable.read(project / "state.json")
        self.assertEqual(saved["status"], "registered")
        self.assertEqual(saved["homepage_card"], "pending_ui_verification")
        self.assertEqual(state["stage"], "registered")
        record_ui_verification(project, "visible", "passed")
        rerun = record_registration(project, archive, {
            "draft": str(destination), "registered": True, "native_read": "passed",
        })
        self.assertTrue(rerun["homepage_indexed"])
        self.assertEqual(portable.read(project / "engineering/registration.json")["homepage_card"], "visible")
        self.assertEqual(portable.read(project / "state.json")["in_app_playback"], "passed")

    def test_registration_requires_existing_suite_project_state(self):
        from suite import record_registration

        with self.assertRaisesRegex(ValueError, "state.json"):
            record_registration(self.root / "missing-project", self.zip, {"draft": str(self.draft)})

    def test_publish_relinks_draft_and_adds_zip_only_on_request(self):
        portable.pack(self.draft, self.zip, json.loads)
        suite = self.root / "workspace"
        package = suite / "剪映导入包"
        audio = package / "001-音频"
        audio.mkdir(parents=True)
        (audio / "001-旁白.wav").write_bytes(b"audio")
        (package / "timeline.json").write_bytes(portable.dump({"sources": [{
            "id": "S001", "path": str(self.media), "original_path": str(self.media),
            "input_directory": str(self.root), "sha256": portable.sha(self.media),
        }]}))
        (suite / "完整预览.mp4").touch()
        destination = self.root / "素材" / "剪映交付" / "任务"
        state = {"import_package": str(package)}
        delivered = publish_delivery(state, self.zip, destination, False)
        self.assertEqual({path.name for path in destination.iterdir()}, {"剪映导入包", "剪映草稿"})
        timeline = portable.read(Path(delivered["draft"]) / "draft_content.json")
        asset = Path(timeline["materials"]["videos"][0]["path"])
        self.assertEqual(asset.parent, Path(delivered["draft"]) / "media")
        self.media.unlink()
        self.assertEqual(asset.read_bytes(), b"synthetic-media")
        self.assertNotIn("path", portable.read(Path(delivered["import_package"]) / "timeline.json")["sources"][0])
        with_zip = publish_delivery(state, self.zip, destination, True)
        self.assertEqual(portable.sha(Path(with_zip["bundle"])), portable.sha(self.zip))
        self.assertNotIn("bundle", publish_delivery(state, self.zip, destination, False))
        self.assertTrue(Path(with_zip["bundle"]).is_file())

    def test_prepare_input_folder_orders_video_and_preserves_delivery_origin(self):
        folder = self.root / "素材"
        folder.mkdir()
        for name in ("z.MOV", "A.mp4", "notes.txt"):
            (folder / name).touch()
        sources, destination = prepare_inputs([folder], None)
        self.assertEqual([path.name for path in sources], ["A.mp4", "z.MOV"])
        self.assertEqual(destination, folder.resolve())
        self.assertEqual(prepare_inputs([self.media], folder), ([self.media], folder.resolve()))

    def test_native_bridge_transport_keeps_cwd_outside_request_tempdir(self):
        runtime_scripts = (
            Path(__file__).resolve().parents[1]
            / "third-party/jianying-draft-collab/skills/jianying-draft-collab/assets/runtime/scripts"
        )
        pipeline_stub = SimpleNamespace(
            read=portable.read,
            write=lambda path, value: Path(path).write_bytes(portable.dump(value)),
            sha=portable.sha,
        )
        spec = importlib.util.spec_from_file_location("_test_native_bridge", runtime_scripts / "native_bridge.py")
        bridge = importlib.util.module_from_spec(spec)
        explicit_cwd = self.root / "explicit-cwd"
        explicit_cwd.mkdir()
        local_state = self.root / "runtime-state"
        local_module = local_state / "local" / "adapter.py"
        local_module.parent.mkdir(parents=True)
        local_module.write_text("# reviewed stub\n", encoding="utf-8")

        with patch.dict(sys.modules, {"pipeline": pipeline_stub}), patch.object(
            sys, "path", [str(runtime_scripts), *sys.path]
        ):
            spec.loader.exec_module(bridge)
            captured = []

            def fake_run(cmd, **kwargs):
                request_path = Path(cmd[-1])
                captured.append((request_path.parent.resolve(), portable.read(request_path)))
                if Path(cmd[1]).name == "native_local_worker.py" or Path(cmd[2]).name == "native_local_worker.py":
                    return subprocess.CompletedProcess(cmd, 0, b'{"native_local_result":{"ok":true}}\n', b"")
                return subprocess.CompletedProcess(cmd, 0, b'{"err_code":0,"result":{"ok":true}}\n', b"")

            bundled = {"kind": "bundled_lyra", "host": "vebun.exe", "cli": "lyra-cli.exe"}
            local_py = {"kind": "local_python", "module": str(local_module)}
            with patch.object(bridge.subprocess, "run", side_effect=fake_run), patch.object(
                bridge.runtime, "state_root", return_value=local_state
            ):
                bridge.transport(self.root / "app", ["draft", "extract"], bundled)
                bridge.transport(self.root / "app", ["draft", "extract"], bundled, cwd=explicit_cwd)
                bridge.transport(self.root / "app", ["draft", "extract"], local_py)
                bridge.transport(self.root / "app", ["draft", "extract"], local_py, cwd=explicit_cwd)

        self.assertEqual(len(captured), 4)
        for index in (0, 2):
            temp_dir, payload = captured[index]
            self.assertEqual(Path(payload["cwd"]).resolve(), bridge.ROOT.resolve())
            self.assertNotEqual(Path(payload["cwd"]).resolve(), temp_dir)
        for index in (1, 3):
            _, payload = captured[index]
            self.assertEqual(Path(payload["cwd"]).resolve(), explicit_cwd.resolve())


if __name__ == "__main__":
    unittest.main()
