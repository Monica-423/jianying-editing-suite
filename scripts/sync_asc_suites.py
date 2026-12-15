"""Sync registered ASC 2.0 suite revisions into the product source tree."""
import argparse
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "asc"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode("utf-8").strip()


def sync(workspace_root):
    workspace = workspace_root.resolve()
    registry_path = workspace / "registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    entries = [entry for entry in registry["suites"] if entry["name"].startswith("jianying-")]
    if len(entries) != 9:
        raise ValueError(f"Expected nine Jianying suites in registry, found {len(entries)}")

    records = []
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".sync-", dir=DEST) as temp_name:
        stage = Path(temp_name) / "suites"
        stage.mkdir()
        for entry in entries:
            repo = workspace / entry["path"]
            if git(repo, "status", "--porcelain"):
                raise ValueError(f"Suite has uncommitted changes: {entry['name']}")
            head = git(repo, "rev-parse", "HEAD")
            if head != entry["revision"]:
                raise ValueError(f"Registry revision differs from HEAD for {entry['name']}")
            snapshot = subprocess.check_output(["git", "-C", str(repo), "archive", "--format=zip", head])
            target = stage / entry["name"]
            target.mkdir()
            with zipfile.ZipFile(BytesIO(snapshot)) as archive:
                for member in archive.infolist():
                    path = PurePosixPath(member.filename)
                    mode = member.external_attr >> 16
                    if (path.is_absolute() or any(part in ("", ".", "..") for part in path.parts)
                            or stat.S_ISLNK(mode)):
                        raise ValueError(f"Unsafe path in {entry['name']} archive: {member.filename}")
                    output = target.joinpath(*path.parts)
                    if member.is_dir():
                        output.mkdir(parents=True, exist_ok=True)
                    else:
                        output.parent.mkdir(parents=True, exist_ok=True)
                        output.write_bytes(archive.read(member))
            (target / "asc-source.json").write_text(
                json.dumps({"name": entry["name"], "revision": head}, indent=2) + "\n",
                encoding="utf-8",
            )
            records.append({"name": entry["name"], "path": f"suites/{entry['name']}", "revision": head})

        manifest = {
            "schema": 1,
            "protocol": "ASC 2.0",
            "source_workspace": "EveOfRSI/workspace-showcase",
            "source_registry_revision": git(workspace, "rev-parse", "HEAD"),
            "suites": records,
        }
        (stage.parent / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        staged_suites = stage.parent / "suites"
        current = DEST / "suites"
        backup = stage.parent / "previous-suites"
        if current.exists():
            current.replace(backup)
        try:
            staged_suites.replace(current)
            shutil.copy2(stage.parent / "manifest.json", DEST / "manifest.json")
        except Exception:
            if current.exists():
                shutil.rmtree(current)
            if backup.exists():
                backup.replace(current)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace-root", required=True, type=Path,
                        help="Root of the registered ASC workspace containing registry.json")
    args = parser.parse_args()
    result = sync(args.workspace_root)
    print(json.dumps({"ok": True, "protocol": result["protocol"],
                      "workspace_revision": result["source_registry_revision"],
                      "suites": len(result["suites"])}, ensure_ascii=False))
