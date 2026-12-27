"""Build the public source archive from explicit products and the upstream manifest."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VENDOR = "third-party/jianying-draft-collab/"
SKILL = VENDOR + "skills/jianying-draft-collab/"
VERSION = "0.1.4"
PUBLIC = {
    "README.md", "README.en.md", "INSTALL_PROMPT.md", "INSTALL_PROMPT.en.md",
    "AGENTS.md", "AGENTS.en.md", "VERIFICATION.md", "LICENSE", "NOTICE",
    "THIRD_PARTY.md", ".gitattributes", ".gitignore", ".github/workflows/windows.yml", "scripts/run.ps1",
    "scripts/setup.ps1", "scripts/release.py", "scripts/deploy.py", "src/suite.py", "src/portable.py", "src/analyze.py",
    "docs/ARCHITECTURE.md", "docs/ARCHITECTURE.en.md", "docs/DEVELOPMENT.md", "docs/DEVELOPMENT.en.md",
    "docs/AI_AGENT_GUIDE.md", "docs/AI_AGENT_GUIDE.en.md", "docs/DEVELOPMENT_LOG.md",
    "docs/ASC_MAINTENANCE.md", "docs/ASC_MAINTENANCE.en.md",
    "docs/assets/cover-zh-light.svg", "docs/assets/cover-zh-dark.svg",
    "docs/assets/cover-en-light.svg", "docs/assets/cover-en-dark.svg",
    "docs/assets/workflow-zh-light.svg", "docs/assets/workflow-zh-dark.svg",
    "docs/assets/workflow-en-light.svg", "docs/assets/workflow-en-dark.svg",
    "asc/README.md", "asc/manifest.json", "scripts/sync_asc_suites.py",
    "examples/production-plan.json", "examples/visual-assets.json", "tests/test_handoff.py", "tests/test_deploy.py", "tests/test_analysis.py",
    "skills/jianying-editing-suite/SKILL.md", "skills/jianying-media-prepare/SKILL.md",
    "skills/jianying-media-analysis/SKILL.md", "skills/jianying-voice-captions/SKILL.md",
    "skills/jianying-music/SKILL.md", "skills/jianying-visual-assets/SKILL.md",
    "skills/jianying-draft-build/SKILL.md", "skills/jianying-draft-transfer/SKILL.md",
    "skills/jianying-draft-import/SKILL.md",
}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def files():
    manifest = json.loads((ROOT / VENDOR / "skill-manifest.json").read_bytes())
    for path, entry in manifest["files"].items():
        if sha(ROOT / (SKILL + path)) != entry["sha256"]:
            raise ValueError(f"Vendored source changed: {path}")
    vendor_files = {SKILL + name for name in manifest["files"]}
    vendor_files |= {VENDOR + name for name in ("LICENSE", "THIRD_PARTY_NOTICES.md", "install.ps1", "skill-manifest.json")}
    asc_manifest_path = ROOT / "asc/manifest.json"
    asc_manifest = json.loads(asc_manifest_path.read_bytes())
    if asc_manifest.get("protocol") != "ASC 2.0" or len(asc_manifest.get("suites", [])) != 9:
        raise ValueError("ASC manifest must describe nine ASC 2.0 suites")
    asc_files = set()
    for suite in asc_manifest["suites"]:
        rel = Path(suite["path"])
        if rel.is_absolute() or ".." in rel.parts or rel.parts[:1] != ("suites",):
            raise ValueError(f"Unsafe ASC suite path: {suite['path']}")
        suite_root = ROOT / "asc" / rel
        if not suite_root.is_dir():
            raise ValueError(f"Missing ASC suite snapshot: {suite['name']}")
        source = json.loads((suite_root / "asc-source.json").read_bytes())
        if source.get("name") != suite["name"] or source.get("revision") != suite["revision"]:
            raise ValueError(f"ASC suite revision mismatch: {suite['name']}")
        asc_files.update(path.relative_to(ROOT).as_posix() for path in suite_root.rglob("*") if path.is_file())
        if not (suite_root / "asc.mjs").is_file() or not (suite_root / "domain/adapter.mjs").is_file():
            raise ValueError(f"Incomplete ASC suite snapshot: {suite['name']}")
    if len({suite["name"] for suite in asc_manifest["suites"]}) != 9:
        raise ValueError("ASC manifest suite names must be unique")
    public = sorted(PUBLIC | vendor_files | asc_files)
    for name in public:
        path = ROOT / name
        if not path.is_file() or path.resolve() != path or not path.is_relative_to(ROOT):
            raise ValueError(f"Non-local or missing public file: {name}")
    return public


def build(output, example=None):
    output.mkdir(parents=True, exist_ok=True)
    expected = files()
    artifact = output / f"jianying-editing-suite-v{VERSION}-source.zip"
    prefix = f"jianying-editing-suite-v{VERSION}/"
    with zipfile.ZipFile(artifact, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in expected:
            archive.writestr(zipfile.ZipInfo(prefix + name), (ROOT / name).read_bytes(),
                             compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(artifact) as archive:
        if archive.namelist() != [prefix + name for name in expected]:
            raise ValueError("Public archive directory does not match")
        for name in expected:
            if hashlib.sha256(archive.read(prefix + name)).hexdigest() != sha(ROOT / name):
                raise ValueError(f"Public archive file differs: {name}")
    assets = [artifact]
    if example is not None:
        sys.path.insert(0, str(ROOT / "src"))
        from portable import verify_archive
        with zipfile.ZipFile(example) as draft:
            verify_archive(draft)
        sample = output / "synthetic-example-draft.zip"
        with example.open("rb") as source, sample.open("xb") as target:
            shutil.copyfileobj(source, target)
        if sha(example) != sha(sample):
            raise ValueError("The synthetic draft copy changed")
        assets.append(sample)
    sums = output / "SHA256SUMS.txt"
    with sums.open("x", encoding="ascii") as stream:
        for asset in assets:
            stream.write(f"{sha(asset)}  {asset.name}\n")
    print(f"{len(expected)} files verified in {artifact.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--synthetic-example", type=Path)
    args = parser.parse_args()
    build(args.output.resolve(), args.synthetic_example)
