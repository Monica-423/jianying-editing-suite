"""Package an ordinary Jianying timeline and its referenced local media."""
from collections.abc import Callable
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import uuid
import zipfile

FORMAT = "jianying-editing-suite/draft-v1"
MAX_TOTAL = 100 * 1024**3
JSON_FILES = {"draft_content.json", "draft_meta_info.json", "timeline_layout.json",
              "draft_agency_config.json", "draft_biz_config.json"}
COPY_FILES = {"draft_cover.jpg", "draft_settings"}
MEDIA = re.compile(r"media/[a-f0-9]{64}\.[a-z0-9]{1,10}\Z")
TIMELINE = re.compile(r"Timelines/[0-9a-zA-Z_-]+/draft_content\.json\Z")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def dump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8") + b"\n"


def read(path):
    return json.loads(path.read_bytes().decode("utf-8-sig"))


def checked_path(path):
    for part in (path, *path.parents):
        info = part.lstat()
        if part.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"Linked path is unsupported: {path}")
    return path


def drafts(source):
    direct = [name for name in sorted(JSON_FILES | COPY_FILES) if (source / name).is_file()]
    nested = [p.relative_to(source).as_posix() for p in sorted(source.glob("Timelines/*/draft_content.json"))]
    required = {"draft_content.json", "draft_meta_info.json"}
    if not required.issubset(direct) or any(not TIMELINE.fullmatch(name) for name in nested):
        raise ValueError("This draft does not use a supported local timeline layout")
    return direct + nested


def walk(data, rewrite: Callable[[str, str], str], key=""):
    if isinstance(data, dict):
        return {k: walk(v, rewrite, k) for k, v in data.items()}
    if isinstance(data, list):
        return [walk(item, rewrite, key) for item in data]
    return rewrite(key, data) if isinstance(data, str) else data


def is_absolute(value):
    return bool(re.match(r"^(?:[a-zA-Z]:[/\\]|[/\\]|local://|file://)", value))


def windows_key(value):
    return value.removeprefix("local://").removeprefix("file://").lstrip("/").replace("\\", "/").casefold()


def check_timeline(timeline):
    media_ids = set()
    for lane in ("videos", "audios", "texts"):
        media_ids.update(item["id"] for item in timeline["materials"].get(lane, []))
    for track in timeline["tracks"]:
        if track["type"] not in {"video", "audio", "text"}:
            raise ValueError(f"Unsupported track type: {track['type']}")
        if any(item["material_id"] not in media_ids for item in track["segments"]):
            raise ValueError("Compound, effect-only or externally linked timeline segment")


def pack(source, output, decode):
    source = checked_path(source.absolute()).resolve()
    output = output.absolute()
    if output.exists() or output.is_relative_to(source):
        raise ValueError("Choose a new ZIP location outside the source draft")
    selected = drafts(source)
    before = {name: sha(checked_path(source / name)) for name in selected}
    documents = {}
    for name in selected:
        if not name.endswith(".json"):
            continue
        data = (source / name).read_bytes()
        if name == "draft_biz_config.json" and not data:
            continue  # Jianying can save this optional sidecar empty.
        try:
            documents[name] = decode(data)
        except (ValueError, RuntimeError) as error:
            raise ValueError(f"Cannot decode {name} for a portable draft ZIP") from error
    timelines = [value for name, value in documents.items() if name.endswith("draft_content.json")]
    assets = {}
    path_map = {}
    for timeline in timelines:
        check_timeline(timeline)
        for lane in ("videos", "audios"):
            for item in timeline["materials"].get(lane, []):
                raw = item["path"]
                if not raw or "://" in raw and not raw.startswith(("local://", "file://")):
                    raise ValueError("Download or relink every media item locally before packing")
                local = raw.removeprefix("local://").removeprefix("file://")
                if re.match(r"^/[a-zA-Z]:", local):
                    local = local[1:]
                path = checked_path((source / local).absolute())
                suffix = path.suffix.lower()
                token = f"media/{sha(path)}{suffix}"
                if not MEDIA.fullmatch(token):
                    raise ValueError(f"Unsupported media filename: {path.name}")
                assets[token] = path
                path_map[windows_key(raw)] = token

    def replace(key, value):
        if not value:
            return value
        if key in {"draft_root_path", "draft_fold_path", "draft_json_file"}:
            return ""
        if key == "draft_cover" and is_absolute(value):
            return "draft_cover.jpg" if "draft_cover.jpg" in selected else ""
        if windows_key(value) in path_map:
            return path_map[windows_key(value)]
        if is_absolute(value):
            raise ValueError(f"Unresolved external path in draft field: {key}")
        return value

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".draft-pack-") as tmp:
        tmp = Path(tmp)
        payload = {f"draft/{name}": dump(walk(value, replace)) for name, value in documents.items()}
        payload.update({f"draft/{name}": source / name for name in selected if name in COPY_FILES})
        payload.update(assets)
        entries = {
            name: {"size": value.stat().st_size if isinstance(value, Path) else len(value),
                   "sha256": sha(value) if isinstance(value, Path) else hashlib.sha256(value).hexdigest()}
            for name, value in payload.items()
        }
        if sum(row["size"] for row in entries.values()) > MAX_TOTAL:
            raise ValueError("Draft package exceeds the size limit")
        manifest = {"format": FORMAT, "files": entries}
        archive = tmp / "draft.zip"
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_STORED) as z:
            z.writestr("manifest.json", dump(manifest))
            for name, value in sorted(payload.items()):
                if isinstance(value, Path):
                    z.write(value, name)
                else:
                    z.writestr(name, value)
        with zipfile.ZipFile(archive) as z:
            verify_archive(z)
        if drafts(source) != selected or any(sha(source / name) != digest for name, digest in before.items()):
            raise ValueError("Source changed while packing; close editing and retry")
        publish_new(archive, output)
    return manifest


def allowed_entry(name):
    return bool(MEDIA.fullmatch(name) or name.startswith("draft/") and
                (name[6:] in JSON_FILES | COPY_FILES or TIMELINE.fullmatch(name[6:])))


def publish_new(source, destination):
    if os.name == "nt":
        source.rename(destination)
    else:
        os.link(source, destination)


def verify_archive(archive, output=None):
    infos = archive.infolist()
    items = {item.filename: item for item in infos}
    if len(items) != len(infos) or len({n.casefold() for n in items}) != len(infos) or len(infos) > 10000:
        raise ValueError("Duplicate or excessive members")
    if "manifest.json" not in items or items["manifest.json"].file_size > 2_000_000:
        raise ValueError("Missing or oversized draft manifest")
    manifest = json.loads(archive.read("manifest.json"))
    files = manifest["files"]
    required = {"draft/draft_content.json", "draft/draft_meta_info.json"}
    if (manifest["format"] != FORMAT or set(items) != {"manifest.json", *files} or
            not required.issubset(files) or any(not allowed_entry(n) for n in files)):
        raise ValueError("Draft ZIP does not match its manifest")
    if sum(items[name].file_size for name in files) > MAX_TOTAL:
        raise ValueError("Draft ZIP exceeds the size limit")
    for name, expected in files.items():
        info = items[name]
        if info.is_dir() or stat.S_ISLNK(info.external_attr >> 16) or info.file_size != expected["size"]:
            raise ValueError(f"Unexpected entry type or size: {name}")
        with archive.open(info) as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected["sha256"] or (MEDIA.fullmatch(name) and PurePosixPath(name).stem != actual):
            raise ValueError(f"Invalid SHA-256: {name}")
    if output is not None:
        for name in files:
            path = output / name.removeprefix("draft/")
            path.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(name) as source, path.open("xb") as dest:
                shutil.copyfileobj(source, dest)
    return manifest


def relink(folder, destination, path_base, draft_id):
    for name in drafts(folder):
        if not name.endswith(".json"):
            continue
        path = folder / name
        data = read(path)

        def replace(key, value):
            if MEDIA.fullmatch(value):
                if not (folder / value).is_file():
                    raise ValueError(f"Media is missing from the package: {value}")
                return (path_base / value).as_posix()
            if is_absolute(value):
                raise ValueError(f"Unexpected external path in package: {key}")
            return value

        data = walk(data, replace)
        if name.endswith("draft_content.json"):
            check_timeline(data)
        if name == "draft_meta_info.json":
            data.update(draft_id=draft_id, draft_name=destination.name, draft_is_invisible=False,
                        draft_fold_path=destination.as_posix(), draft_root_path=str(destination.parent))
        path.write_bytes(dump(data))


def extract(archive, output):
    with zipfile.ZipFile(archive) as package:
        return verify_archive(package, output)


def draft_identity(archive, name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{FORMAT}/{sha(archive)}/{name.casefold()}")).upper()
