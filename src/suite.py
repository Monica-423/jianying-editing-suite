"""Windows command line for the editing skill and portable draft handoff."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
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


def validate_suite_project(project):
    root = Path(project).resolve()
    state_path = root / "state.json"
    if not state_path.is_file():
        raise ValueError("--project must point to a prepared suite project with state.json")
    return root, state_path


def record_registration(project, archive, result, homepage_card=None, playback=None):
    root, state_path = validate_suite_project(project)
    state = read(state_path)
    destination = Path(result["draft"]).resolve()
    meta = read(destination / "draft_meta_info.json")
    projects = destination.parent
    index_path = projects / "root_meta_info.json"
    index = read(index_path) if index_path.is_file() else {"all_draft_store": []}
    indexed = any(
        row.get("draft_id") == meta.get("draft_id") and
        Path(row.get("draft_fold_path", "")).resolve() == destination
        for row in index.get("all_draft_store", [])
    )
    archive_hash = sha(archive)
    receipt_path = root / "engineering" / "registration.json"
    previous = read(receipt_path) if receipt_path.is_file() else {}
    same_registration = (previous.get("archive_sha256") == archive_hash and
                         previous.get("draft_id") == meta.get("draft_id"))
    receipt = {
        "status": "registered" if result.get("registered") else "restored",
        "archive_sha256": archive_hash,
        "draft": str(destination),
        "draft_id": meta.get("draft_id"),
        "registered": bool(result.get("registered")),
        "homepage_indexed": indexed,
        "homepage_card": (homepage_card or
                          (previous.get("homepage_card") if same_registration else None) or
                          ("pending_ui_verification" if indexed else "not_indexed")),
        "in_app_playback": (playback or
                            (previous.get("in_app_playback") if same_registration else None) or
                            "pending_ui_verification"),
        "native_validation": {key: value for key, value in result.items()
                               if key not in ("draft", "registered", "reused")},
    }
    engineering = root / "engineering"
    engineering.mkdir(exist_ok=True)
    temporary = receipt_path.with_suffix(".json.tmp")
    temporary.write_bytes(dump(receipt))
    temporary.replace(receipt_path)
    state["registration"] = receipt
    state["stage"] = "registered" if receipt["registered"] and indexed else "restored"
    state["in_app_playback"] = receipt["in_app_playback"]
    temporary_state = state_path.with_suffix(".json.tmp")
    temporary_state.write_bytes(dump(state))
    temporary_state.replace(state_path)
    validation_path = engineering / "validation.json"
    if validation_path.is_file():
        validation = read(validation_path)
        validation["registration"] = receipt
        temporary_validation = validation_path.with_suffix(".json.tmp")
        temporary_validation.write_bytes(dump(validation))
        temporary_validation.replace(validation_path)
    return {**result, "project_receipt": str(receipt_path), "homepage_indexed": indexed}


def record_ui_verification(project, homepage_card=None, playback=None):
    root, state_path = validate_suite_project(project)
    receipt_path = root / "engineering" / "registration.json"
    if not receipt_path.is_file():
        raise ValueError("Restore and validate the draft before recording editor checks")
    if homepage_card is None and playback is None:
        raise ValueError("Record at least one observed homepage or playback result")
    receipt = read(receipt_path)
    if homepage_card is not None:
        receipt["homepage_card"] = homepage_card
    if playback is not None:
        receipt["in_app_playback"] = playback
    temporary = receipt_path.with_suffix(".json.tmp")
    temporary.write_bytes(dump(receipt))
    temporary.replace(receipt_path)
    state = read(state_path)
    state["registration"] = receipt
    state["in_app_playback"] = receipt["in_app_playback"]
    temporary_state = state_path.with_suffix(".json.tmp")
    temporary_state.write_bytes(dump(state))
    temporary_state.replace(state_path)
    validation_path = root / "engineering" / "validation.json"
    if validation_path.is_file():
        validation = read(validation_path)
        validation["registration"] = receipt
        temporary_validation = validation_path.with_suffix(".json.tmp")
        temporary_validation.write_bytes(dump(validation))
        temporary_validation.replace(validation_path)
    return receipt


def restore(archive, projects, name, app, register, *, scratch_root=None):
    from draft_backend import running
    from native_bridge import validate
    projects = checked_path(projects.absolute()).resolve()
    if (not name.strip() or len(name) > 80 or re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or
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
    # The candidate must be on the destination volume for the final atomic rename.
    scratch_parent = scratch_root if scratch_root and scratch_root.anchor == projects.anchor else projects.parent
    with tempfile.TemporaryDirectory(dir=scratch_parent, prefix=".jes-restore-") as scratch:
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


def prepare_inputs(inputs, input_directory):
    if len(inputs) == 1 and inputs[0].is_dir():
        folder = inputs[0].absolute()
        if input_directory is None:
            input_directory = folder
        extensions = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".mts", ".m2ts", ".wmv"}
        inputs = sorted(
            (path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in extensions),
            key=lambda path: path.name.casefold(),
        )
        if not inputs:
            raise ValueError(f"No supported videos in {folder}")
    inputs = [path.absolute() for path in inputs]
    input_root = (input_directory or inputs[0].parent).resolve(strict=True)
    if not input_root.is_dir():
        raise ValueError(f"Select an input directory for delivery: {input_root}")
    return inputs, input_root


def publish_delivery(state, bundle, destination, include_zip):
    name = "剪映草稿"
    identity = draft_identity(bundle, name)
    draft = destination / name
    package = destination / "剪映导入包"
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".jes-delivery-") as scratch:
            candidate = Path(scratch) / "delivery"
            if not destination.exists():
                shutil.copytree(state["import_package"], candidate / package.name)
                timeline_path = candidate / package.name / "timeline.json"
                timeline = read(timeline_path)
                for source in timeline["sources"]:
                    for key in ("path", "original_path", "input_directory"):
                        source.pop(key, None)
                timeline_path.write_bytes(dump(timeline))
                candidate_draft = candidate / name
                extract(bundle, candidate_draft)
                relink(candidate_draft, draft, draft, identity)
                if include_zip:
                    shutil.copy2(bundle, candidate / "Jianying-draft.zip")
                candidate.rename(destination)
    except FileExistsError:
        # A concurrent run may have published the same immutable build.
        if not destination.is_dir():
            raise
    checked_path(destination)
    metadata = draft / "draft_meta_info.json"
    if not metadata.is_file() or read(metadata).get("draft_id") != identity or not package.is_dir():
        raise ValueError(f"Delivery already belongs to another project: {destination}")
    result = {"user_delivery": str(destination), "import_package": str(package), "draft": str(draft)}
    if include_zip:
        released = destination / "Jianying-draft.zip"
        if not released.exists():
            with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".jes-delivery-") as scratch:
                copy = Path(scratch) / released.name
                shutil.copy2(bundle, copy)
                try:
                    publish_new(copy, released)
                except FileExistsError:
                    pass
        if sha(checked_path(released)) != sha(bundle):
            raise ValueError(f"A different handoff ZIP exists: {released}")
        result["bundle"] = str(released)
    return result


def deliver_build(project, state, result, app, projects, include_zip):
    from draft_backend import running
    from draft_ops import codec
    from native_bridge import validate
    from pipeline import write

    engineering = project / "engineering"
    draft = Path(state["draft"])
    bundle = engineering / "draft-registration.zip"
    if not bundle.exists():
        cover = draft / "draft_cover.jpg"
        if not cover.exists():
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", state["preview"],
                            "-frames:v", "1", "-vf", "scale=480:-2", str(cover)], check=True)
        metadata = draft / "draft_meta_info.json"
        details = read(metadata)
        details["draft_cover"] = cover.name
        write(metadata, details)
        pack(draft, bundle, codec(app)[0])
    write_handoff(project, state)
    sources = read(project / "sources.json")
    first = sources[0]
    input_root = Path(first.get("input_directory") or Path(first.get("original_path", first["path"])).parent)
    destination = input_root / "剪映交付" / project.name
    delivered = publish_delivery(state, bundle, destination, include_zip)
    validate(Path(delivered["draft"]), app)
    state["user_delivery"] = delivered
    write(project / "state.json", state)
    if running():
        registration = {"registered": False, "reason": "save_and_exit_jianying_then_repeat_build"}
    else:
        name = read(draft / "draft_meta_info.json")["draft_name"]
        registration = restore(bundle, projects, name, app, True, scratch_root=engineering)
        registration = record_registration(project, bundle, registration)
    return {**result, **delivered, "registration": registration}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--app", help="Optional explicit Jianying installation directory")
    actions = parser.add_subparsers(dest="command", required=True)
    actions.add_parser("doctor")
    prepare = actions.add_parser("prepare")
    prepare.add_argument("project", type=Path)
    prepare.add_argument("inputs", type=Path, nargs="+")
    prepare.add_argument("--input-directory", type=Path, help="Folder to receive completed delivery")
    analyze = actions.add_parser("analyze")
    analyze.add_argument("project", type=Path)
    build = actions.add_parser("build")
    build.add_argument("project", type=Path)
    build.add_argument("--handoff-zip", action="store_true",
                       help="Include Jianying-draft.zip for an explicit handoff request")
    package = actions.add_parser("pack")
    package.add_argument("draft", type=Path)
    package.add_argument("archive", type=Path)
    unpack = actions.add_parser("restore")
    unpack.add_argument("archive", type=Path)
    unpack.add_argument("--projects", type=Path)
    unpack.add_argument("--name", required=True)
    unpack.add_argument("--register", action="store_true")
    unpack.add_argument("--project", type=Path,
                        help="Record registration and editor verification status in the suite project")
    unpack.add_argument("--homepage-card", choices=("visible", "not_visible"),
                        help="Record the observed homepage card after opening Jianying")
    unpack.add_argument("--playback", choices=("passed", "failed"),
                        help="Record the observed in-app playback result")
    import_draft = actions.add_parser("import-draft", help="Install a handoff ZIP in the Jianying homepage")
    import_draft.add_argument("archive", type=Path)
    import_draft.add_argument("--name", required=True)
    import_draft.add_argument("--project", type=Path)
    editor_check = actions.add_parser("record-ui")
    editor_check.add_argument("project", type=Path)
    editor_check.add_argument("--homepage-card", choices=("visible", "not_visible"))
    editor_check.add_argument("--playback", choices=("passed", "failed"))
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
        inputs, input_root = prepare_inputs(args.inputs, args.input_directory)
        if args.workspace and args.workspace.resolve() / "private/jobs" not in args.project.resolve().parents:
            raise ValueError("Prepare new projects under the suite workspace's private/jobs directory")
        result = prepare_video(inputs, args.project, input_directory=input_root)
    elif args.command == "analyze":
        from analyze import analyze as analyze_video
        result = analyze_video(args.project)
    elif args.command == "build":
        from video import build as build_video
        result = build_video(args.project, defer_registration=True)
        state = read(args.project / "state.json")
        if state.get("stage") == "built":
            app = native_runtime.resolve_app(args.app)[0]
            result = deliver_build(args.project.resolve(), state, result, app,
                                   native_runtime.projects_root(), args.handoff_zip)
    elif args.command == "pack":
        from draft_ops import codec
        from native_bridge import validate
        app = native_runtime.resolve_app(args.app)[0]
        validate(args.draft, app)
        result = pack(args.draft, args.archive, codec(app)[0])
    elif args.command in ("restore", "import-draft"):
        app = native_runtime.resolve_app(args.app)[0]
        importing = args.command == "import-draft"
        projects = (getattr(args, "projects", None) or native_runtime.projects_root()).resolve()
        register = importing or args.register
        if args.project:
            validate_suite_project(args.project)
        if register and projects == args.archive.resolve().parent:
            raise ValueError("Keep the input archive outside the registered draft directory")
        scratch = args.workspace.resolve() / "private" if args.workspace else None
        if scratch is not None:
            scratch.mkdir(parents=True, exist_ok=True)
        result = restore(args.archive, projects, args.name, app, register, scratch_root=scratch)
        if args.project:
            result = record_registration(args.project, args.archive, result,
                                         getattr(args, "homepage_card", None), getattr(args, "playback", None))
    elif args.command == "record-ui":
        result = record_ui_verification(args.project, args.homepage_card, args.playback)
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
