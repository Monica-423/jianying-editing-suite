import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("deploy", ROOT / "scripts/deploy.py")
deploy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(deploy)


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.workspace = root / "deploy"
        self.home = root / "profile"
        for app in (".codex", ".workbuddy"):
            (self.home / app).mkdir(parents=True)
        self.first = "a" * 40
        self.second = "b" * 40
        self.suite = "jianying-editing-suite"
        self.transfer = "jianying-draft-transfer"
        for commit in (self.first, self.second):
            for name in (self.suite, self.transfer):
                skill = deploy.source_root(self.workspace, commit) / "skills" / name / "SKILL.md"
                skill.parent.mkdir(parents=True)
                skill.write_text(f"---\nname: {name}\ndescription: {commit}\n---\n", encoding="utf-8")
        config = self.workspace / ".local/runtime/runtime-config.json"
        config.parent.mkdir(parents=True)
        config.write_text("{}", encoding="utf-8")

    def test_selective_mount_and_atomic_version_switch_keep_project_data(self):
        private = self.workspace / "private/source.txt"
        private.parent.mkdir()
        private.write_bytes(b"project data")
        first = deploy.activate(self.workspace, self.home, self.first, [self.transfer])
        self.assertEqual(first["skills"], [self.transfer])
        self.assertEqual(len(first["mounted_files"]), 3)
        self.assertTrue(all(self.first in Path(path).read_text(encoding="utf-8")
                            for path in first["mounted_files"]))
        second = deploy.activate(self.workspace, self.home, self.second, [self.suite])
        self.assertEqual(second["skills"], [self.transfer, self.suite])
        self.assertEqual(len(second["mounted_files"]), 6)
        self.assertTrue(all(self.second in Path(path).read_text(encoding="utf-8")
                            for path in second["mounted_files"]))
        self.assertEqual(deploy.active_receipt(self.workspace)[1], deploy.source_root(self.workspace, self.second))
        self.assertEqual(private.read_bytes(), b"project data")

    def test_existing_unmanaged_skill_prevents_activation(self):
        entry = self.home / ".workbuddy/skills" / self.transfer / "SKILL.md"
        entry.parent.mkdir(parents=True)
        entry.write_text("user skill", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "different installation"):
            deploy.activate(self.workspace, self.home, self.first, None)
        self.assertEqual(entry.read_text(encoding="utf-8"), "user skill")
        self.assertFalse((self.workspace / deploy.ACTIVE).exists())
        self.assertFalse((self.home / ".codex/skills").exists())

    def test_workspace_relocation_requires_matching_previous_path(self):
        original = self.workspace.with_name("original")
        for path, content in deploy.forwarding_files(
            original, self.home, deploy.catalog(deploy.source_root(self.workspace, self.first)), [self.transfer]
        ):
            deploy.atomic_write(path, content)
        with self.assertRaisesRegex(ValueError, "different installation"):
            deploy.activate(self.workspace, self.home, self.first, None)
        moved = deploy.activate(self.workspace, self.home, self.first, None, original)
        self.assertEqual(len(moved["mounted_files"]), 6)
        self.assertTrue(all(self.workspace.as_posix() in Path(path).read_text(encoding="utf-8")
                            for path in moved["mounted_files"]))

    def test_public_paths_includes_docs_and_stage_exports_docs(self):
        self.assertIn("docs", deploy.PUBLIC_PATHS)
        staged_workspace = self.workspace.with_name("staged-docs")
        _, source = deploy.stage(staged_workspace, "HEAD")
        for doc in ("AI_AGENT_GUIDE.md", "ARCHITECTURE.md", "DEVELOPMENT.md", "DEVELOPMENT_LOG.md"):
            self.assertTrue((source / "docs" / doc).is_file(), f"Missing staged doc: {doc}")

    def test_auto_detects_claude_cursor_and_antigravity_clients(self):
        for rel in (".claude", ".cursor", ".gemini/config"):
            (self.home / rel).mkdir(parents=True)
        result = deploy.activate(self.workspace, self.home, self.first, [self.suite])
        self.assertEqual(
            result["clients"],
            ["agents", "codex", "claude", "cursor", "workbuddy", "antigravity"],
        )
        self.assertEqual(len(result["mounted_files"]), 6)
        self.assertTrue((self.home / ".claude/skills" / self.suite / "SKILL.md").is_file())
        self.assertTrue((self.home / ".cursor/skills" / self.suite / "SKILL.md").is_file())
        self.assertTrue((self.home / ".gemini/config/skills" / self.suite / "SKILL.md").is_file())

    def test_explicit_client_selection_and_status_ignores_later_installed_client(self):
        result = deploy.activate(
            self.workspace, self.home, self.first, [self.suite], clients=["claude", "agents"]
        )
        self.assertEqual(result["clients"], ["agents", "claude"])
        self.assertEqual(len(result["mounted_files"]), 2)
        self.assertTrue((self.home / ".agents/skills" / self.suite / "SKILL.md").is_file())
        self.assertTrue((self.home / ".claude/skills" / self.suite / "SKILL.md").is_file())
        self.assertFalse((self.home / ".codex/skills").exists())
        (self.home / ".cursor").mkdir()
        checked = deploy.status(self.workspace, self.home)
        self.assertEqual(checked["clients"], ["agents", "claude"])
        self.assertEqual(len(checked["mounted_files"]), 2)
        upgraded = deploy.activate(self.workspace, self.home, self.second, None)
        self.assertEqual(upgraded["clients"], ["agents", "claude"])
        self.assertEqual(len(upgraded["mounted_files"]), 4)

    def test_status_remains_compatible_with_legacy_receipt_without_clients(self):
        deploy.activate(self.workspace, self.home, self.first, [self.suite])
        receipt_path = self.workspace / deploy.ACTIVE
        legacy = json.loads(receipt_path.read_text(encoding="utf-8"))
        legacy.pop("clients")
        receipt_path.write_text(json.dumps(legacy, indent=2) + "\n", encoding="utf-8")
        checked = deploy.status(self.workspace, self.home)
        self.assertEqual(checked["clients"], ["agents", "codex", "workbuddy"])
        self.assertEqual(len(checked["mounted_files"]), 3)
