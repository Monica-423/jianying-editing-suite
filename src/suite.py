"""Windows command line for the editing skill and portable draft handoff."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

from portable import checked_path, draft_identity, dump, extract, pack, publish_new, read, relink, sha


def setup(runtime):
    from dotenv import dotenv_values
    if not os.environ.get("VOLC_AGENT_API_KEY", "").strip():
        local_key = (dotenv_values(runtime / ".env").get("VOLC_AGENT_API_KEY") or "").strip()
        alternate = os.environ.get("ARK_API_KEY", "").strip()
        if local_key or alternate:
            os.environ["VOLC_AGENT_API_KEY"] = local_key or alternate
    os.environ["JY_RUNTIME_ROOT"] = str(runtime)
    os.environ.setdefault("JY_NATIVE_STATE_DIR", str(runtime / "state/native-adapters"))
    config = read(runtime / "runtime-config.json")
    media = runtime / config["media"]["ffmpeg"]
    os.environ["PATH"] = str(media.parent) + os.pathsep + os.environ["PATH"]
    sys.path.insert(0, str(runtime / "scripts"))


def write_index(path, payload, previous):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".jes-index-", delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(dump(payload))
    try:
        from draft_backend import running
        if running() or (path.read_bytes() if path.exists() else None) != previous:
            raise ValueError("The Jianying index changed or the editor reopened; close it and retry")
        if previous is None:
            publish_new(temporary, path)
        else:
            os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def restore(archive, projects, name, app, register):
    from draft_backend import running
    from native_bridge import validate
    projects = checked_path(projects.absolute()).resolve()
    if (not name.strip() or not re.fullmatch(r'[\w .()-]{1,80}', name) or
            name.strip(" .") != name or name.upper().split(".")[0] in
            {"CON", "PRN", "AUX", "NUL", *(f"{p}{i}" for p in ("COM", "LPT") for i in range(1, 10))}):
        raise ValueError("Choose a short Windows-safe draft name")
    destination = projects / name
    identity = draft_identity(archive, name)
    index = projects / "root_meta_info.json"
    if register and running():
        raise ValueError("Save and exit Jianying before registering the draft")
    previous = index.read_bytes() if register and index.exists() else None
    index_data = (json.loads(previous.decode("utf-8-sig")) if previous is not None else
                  {"all_draft_store": [], "draft_ids": 0, "root_path": projects.as_posix()})
    rows = index_data["all_draft_store"]
    if register and Path(index_data.get("root_path", projects)).resolve() != projects:
        raise ValueError("The selected directory does not match the draft index root")
    existing = next((row for row in rows if row.get("draft_id") == identity), None)
    if existing and Path(existing["draft_fold_path"]).resolve() == destination and destination.is_dir():
        return {"draft": str(destination), "registered": True, "reused": True, **validate(destination, app)}
    journal = projects / (".jes-recovery-" + identity + ".json")
    archive_hash = sha(archive)
    transaction = {"package": archive_hash, "name": name}
    if journal.exists() and (journal.is_symlink() or read(journal) != transaction):
        raise ValueError("Restore journal belongs to another transaction")
    if destination.exists():
        checked_path(destination)
        if not journal.is_file() or read(destination / "draft_meta_info.json")["draft_id"] != identity:
            raise ValueError("Destination belongs to an existing draft; choose another name")
    with tempfile.TemporaryDirectory(dir=projects.parent, prefix=".jes-restore-") as scratch:
        candidate = Path(scratch) / "candidate"
        candidate.mkdir()
        extract(archive, candidate)
        if sha(archive) != archive_hash:
            raise ValueError("Draft ZIP changed during restore")
        relink(candidate, destination, destination, identity)
        if destination.exists():
            for expected in candidate.rglob("*"):
                if expected.is_file() and sha(checked_path(destination / expected.relative_to(candidate))) != sha(expected):
                    raise ValueError("An existing recovery draft was changed; preserve it and choose another name")
        else:
            if not journal.exists():
                with journal.open("xb") as stream:
                    stream.write(dump(transaction))
            candidate.rename(destination)
    result = validate(destination, app)
    if register:
        meta = read(destination / "draft_meta_info.json")
        now = time.time_ns() // 1000
        entry = dict(meta)
        entry.update(draft_fold_path=destination.as_posix(), draft_json_file=(destination / "draft_content.json").as_posix(),
                     draft_cover=(destination / "draft_cover.jpg").as_posix() if (destination / "draft_cover.jpg").exists() else "",
                     streaming_edit_draft_ready=True, tm_draft_create=now, tm_draft_modified=now, tm_draft_removed=0)
        rows.append(entry)
        index_data["draft_ids"] = len(rows)
        write_index(index, index_data, previous)
        journal.unlink(missing_ok=True)
    return {"draft": str(destination), "registered": register, "reused": False, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--app", help="Optional explicit Jianying installation directory")
    actions = parser.add_subparsers(dest="command", required=True)
    actions.add_parser("doctor")
    prepare = actions.add_parser("prepare")
    prepare.add_argument("project", type=Path)
    prepare.add_argument("inputs", type=Path, nargs="+")
    analyze = actions.add_parser("analyze")
    analyze.add_argument("project", type=Path)
    build = actions.add_parser("build")
    build.add_argument("project", type=Path)
    package = actions.add_parser("pack")
    package.add_argument("draft", type=Path)
    package.add_argument("archive", type=Path)
    unpack = actions.add_parser("restore")
    unpack.add_argument("archive", type=Path)
    unpack.add_argument("--projects", type=Path)
    unpack.add_argument("--name", required=True)
    unpack.add_argument("--register", action="store_true")
    acceptance = actions.add_parser("acceptance")
    acceptance.add_argument("output", type=Path)
    acceptance.add_argument("--cloud", action="store_true")
    args = parser.parse_args()
    if args.app:
        os.environ["JY_APP_OVERRIDE"] = str(Path(args.app).resolve())
    setup(args.runtime.resolve())
    import native_runtime
    if args.command == "doctor":
        from runtime_env import doctor
        result = {"tools": doctor(task="install"), "jianying": native_runtime.doctor_report(args.app)}
    elif args.command == "prepare":
        from video import prepare as prepare_video
        result = prepare_video(args.inputs, args.project)
    elif args.command == "analyze":
        from analyze import analyze as analyze_video
        result = analyze_video(args.project)
    elif args.command == "build":
        from video import build as build_video
        os.environ["JY_DEFER_REGISTRATION"] = "1"
        result = build_video(args.project)
        state = read(args.project / "state.json")
        if state.get("stage") == "built":
            bundle = args.project / "delivery/Jianying-draft.zip"
            app = native_runtime.resolve_app(args.app)[0]
            from draft_ops import codec
            from native_bridge import validate
            draft = Path(state["draft"])
            validate(draft, app)
            if not bundle.exists():
                cover = draft / "draft_cover.jpg"
                if not cover.exists():
                    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", state["preview"],
                                    "-frames:v", "1", "-vf", "scale=480:-2", str(cover)], check=True)
                metadata = draft / "draft_meta_info.json"
                details = read(metadata)
                details["draft_cover"] = cover.name
                metadata.write_bytes(dump(details))
                pack(draft, bundle, codec(app)[0])
            write_handoff(args.project, state)
            result["bundle"] = str(bundle)
    elif args.command == "pack":
        from draft_ops import codec
        from native_bridge import validate
        app = native_runtime.resolve_app(args.app)[0]
        validate(args.draft, app)
        result = pack(args.draft, args.archive, codec(app)[0])
    elif args.command == "restore":
        app = native_runtime.resolve_app(args.app)[0]
        projects = args.projects or native_runtime.projects_root()
        if args.register and projects == args.archive.parent:
            raise ValueError("Keep the input archive outside the registered draft directory")
        result = restore(args.archive, projects, args.name, app, args.register)
    elif args.cloud:
        from cloud_smoke import run
        result = run(args.output)
        if result.get("status") != "passed":
            print(json.dumps(result, ensure_ascii=False))
            return 1
    else:
        from runtime_env import smoke
        result = smoke(args.output, local_only=False)
    print(json.dumps(result, ensure_ascii=False))
    return 0


def write_handoff(project, state):
    lines = ["# 剪映精调交接", "", "从剪映首页打开草稿，按以下时间段检查镜头、字幕、节奏与音量。", ""]
    timeline = read(Path(state["import_package"]) / "timeline.json")
    for row in timeline["visuals"]:
        start = row["start_us"] / 1_000_000
        end = start + row["duration_us"] / 1_000_000
        lines.append(f"- {start:.2f}s–{end:.2f}s · {row['id']}")
    (project / "delivery/精调交接.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Jianying editing suite: {error}", file=sys.stderr)
        sys.exit(2)
