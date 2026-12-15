"""Stage and activate a committed Jianying skills suite in a separate workspace."""
import argparse
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_PATHS = (
    "AGENTS.md", "AGENTS.en.md", "README.md", "README.en.md",
    "INSTALL_PROMPT.md", "INSTALL_PROMPT.en.md", "VERIFICATION.md",
    "LICENSE", "NOTICE", "THIRD_PARTY.md", ".gitattributes", ".gitignore", ".github",
    "docs", "examples", "scripts", "skills", "src", "tests", "third-party",
)
CLIENT_ROOTS = {
    "agents": (".agents",),
    "codex": (".codex",),
    "claude": (".claude",),
    "cursor": (".cursor",),
    "workbuddy": (".workbuddy",),
    "antigravity": (".gemini", "config"),
}
ACTIVE = "deployment.json"
MARKER = "<!-- Managed by jianying-editing-suite -->"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def source_root(workspace, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Expected a complete Git commit ID")
    return workspace / "releases" / commit


def stage(workspace, ref):
    commit = git("rev-parse", "--verify", f"{ref}^{{commit}}").decode("ascii").strip()
    source = source_root(workspace, commit)
    source.parent.mkdir(parents=True, exist_ok=True)
    (workspace / "private").mkdir(exist_ok=True)
    snapshot = git("archive", "--format=zip", commit, "--", *PUBLIC_PATHS)
    with tempfile.TemporaryDirectory(dir=source.parent, prefix=".stage-") as directory:
        candidate = Path(directory) / "source"
        with zipfile.ZipFile(BytesIO(snapshot)) as archive:
            for member in archive.infolist():
                path = PurePosixPath(member.filename)
                if (path.is_absolute() or any(part in ("..", ".local", "private", ".env") for part in path.parts)
                        or stat.S_ISLNK(member.external_attr >> 16)):
                    raise ValueError(f"Unexpected deployment file: {member.filename}")
            archive.extractall(candidate)
        catalog(candidate)
        if source.exists():
            expected = {path.relative_to(candidate): path.read_bytes()
                        for path in candidate.rglob("*") if path.is_file()}
            actual = {path.relative_to(source): path.read_bytes()
                      for path in source.rglob("*") if path.is_file()}
            if actual != expected:
                raise ValueError(f"Existing staged snapshot differs from Git: {source}")
        else:
            candidate.rename(source)
    return commit, source


def catalog(source):
    skills = {}
    for path in sorted((source / "skills").glob("*/SKILL.md")):
        contents = path.read_text(encoding="utf-8")
        frontmatter = re.match(r"\A---\n(.+?)\n---(?:\n|$)", contents, re.S)
        if not frontmatter:
            raise ValueError(f"Invalid skill frontmatter: {path}")
        name = re.search(r"^name: (jianying-[a-z0-9-]+)$", frontmatter[1], re.M)
        description = re.search(r"^description: (.+)$", frontmatter[1], re.M)
        if not name or name[1] != path.parent.name or not description:
            raise ValueError(f"Invalid skill frontmatter: {path}")
        skills[name[1]] = description[1]
    if "jianying-editing-suite" not in skills or len(skills) < 2:
        raise ValueError(f"Split skill packages missing: {source}")
    return skills


def client_skills_dir(home, client):
    if client not in CLIENT_ROOTS:
        raise ValueError(f"Unknown client: {client}")
    return home.joinpath(*CLIENT_ROOTS[client], "skills")


def detect_clients(home):
    return [
        name for name, parts in CLIENT_ROOTS.items()
        if name == "agents" or home.joinpath(*parts).is_dir()
    ]


def select_clients(home, requested=None, previous_clients=None):
    if requested:
        unknown = [name for name in requested if name not in CLIENT_ROOTS]
        if unknown:
            raise ValueError(f"Unknown client: {', '.join(unknown)}")
        chosen = set(requested)
        return [name for name in CLIENT_ROOTS if name in chosen]
    if previous_clients:
        chosen = set(previous_clients)
        return [name for name in CLIENT_ROOTS if name in chosen]
    return detect_clients(home)


def profiles(home, clients=None):
    selected = detect_clients(home) if clients is None else select_clients(home, clients)
    return [client_skills_dir(home, name) for name in selected]


def forwarding_skill(workspace, name, description):
    return (
        f"---\nname: {name}\ndescription: {description}\n---\n\n{MARKER}\n\n"
        f"将 `{workspace.as_posix()}` 作为部署工作区。读取其中的 `{ACTIVE}`，"
        f"使用 `source` 指定的相对路径定位本次部署的源码根。读取该源码根中的 "
        f"`skills/{name}/SKILL.md`，并按其中流程执行。"
        "调用运行脚本时传入部署工作区的 `-Workspace`。整片项目的源素材副本和中间文件保存在部署工作区的 "
        "`private/jobs/`，按技能说明回传交付物。\n"
    )


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".jianying-", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def active_receipt(workspace):
    path = workspace / ACTIVE
    receipt = json.loads(path.read_text(encoding="utf-8"))
    source = source_root(workspace, receipt["commit"])
    if receipt["source"] != source.relative_to(workspace).as_posix() or receipt["schema"] != 1:
        raise ValueError(f"Invalid deployment receipt: {path}")
    if "clients" in receipt:
        clients = receipt["clients"]
        if not isinstance(clients, list) or not clients or any(name not in CLIENT_ROOTS for name in clients):
            raise ValueError(f"Invalid deployment clients in receipt: {path}")
    return receipt, source


def forwarding_files(workspace, home, skills, selected, clients=None):
    for profile in profiles(home, clients):
        for name in selected:
            yield profile / name / "SKILL.md", forwarding_skill(workspace, name, skills[name])


def activate(workspace, home, commit, requested, previous_workspace=None, clients=None):
    source = source_root(workspace, commit)
    skills = catalog(source)
    if not (workspace / ".local/runtime/runtime-config.json").is_file():
        raise ValueError(f"Install the deployment runtime before activation: {workspace}")
    active = workspace / ACTIVE
    previous_receipt = active_receipt(workspace)[0] if active.is_file() else {}
    previous = previous_receipt.get("skills", [])
    selected = sorted((set(requested) | set(previous)) if requested else skills)
    for name in selected:
        if name not in skills:
            raise ValueError(f"Unknown skill: {name}")
    selected_clients = select_clients(home, clients, previous_receipt.get("clients"))
    files = list(forwarding_files(workspace, home, skills, selected, selected_clients))
    allowed_targets = {workspace.as_posix()}
    if previous_workspace is not None:
        allowed_targets.add(previous_workspace.as_posix())
    for path, _ in files:
        if path.is_file():
            existing = path.read_text(encoding="utf-8")
            if MARKER not in existing or all(
                f"将 `{target}` 作为部署工作区。" not in existing for target in allowed_targets
            ):
                raise ValueError(f"Existing skill belongs to a different installation: {path}")
    for path, content in files:
        atomic_write(path, content)
    receipt = {
        "schema": 1,
        "commit": commit,
        "source": source.relative_to(workspace).as_posix(),
        "skills": selected,
        "clients": selected_clients,
    }
    atomic_write(active, json.dumps(receipt, indent=2) + "\n")
    return status(workspace, home)


def status(workspace, home):
    receipt, source = active_receipt(workspace)
    selected_clients = select_clients(home, receipt.get("clients"))
    files = []
    for path, content in forwarding_files(workspace, home, catalog(source), receipt["skills"], selected_clients):
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            raise ValueError(f"Skill entry is missing or out of sync: {path}")
        files.append(str(path))
    return {**receipt, "clients": selected_clients, "workspace": str(workspace), "mounted_files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--home", type=Path, default=Path.home())
    commands = parser.add_subparsers(dest="command", required=True)
    staging = commands.add_parser("stage")
    staging.add_argument("--ref", default="HEAD")
    activation = commands.add_parser("activate")
    activation.add_argument("commit")
    activation.add_argument("--skill", action="append", help="Mount this skill. Repeat for additional skills.")
    activation.add_argument(
        "--client",
        action="append",
        choices=tuple(CLIENT_ROOTS),
        help="Mount only for this Agent client. Repeat for additional clients.",
    )
    activation.add_argument(
        "--previous-workspace", type=Path, help="Allow replacing managed entries for this former deployment."
    )
    commands.add_parser("status")
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    home = args.home.resolve()
    if workspace == ROOT or workspace.is_relative_to(ROOT):
        parser.error("Choose a workspace outside the source tree")
    try:
        if args.command == "stage":
            commit, source = stage(workspace, args.ref)
            result = {"commit": commit, "source": str(source)}
        elif args.command == "activate":
            previous = args.previous_workspace.resolve() if args.previous_workspace else None
            result = activate(workspace, home, args.commit, args.skill, previous, args.client)
        else:
            result = status(workspace, home)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
