#!/usr/bin/env python3
"""
Manage production runtime bundles (area/, data/, player/, gods/) for Haven MUD:
  1. Create a read-only .tgz backup bundle from a live or staged Haven directory.
  2. Pull a .tgz backup bundle directly from a remote server over SSH.
  3. Import a .tgz/.tar.gz archive, full Haven root directory, or area/ directory
     with dynamic production VNUM overrides in data/config.cfg.
  4. Reset the repository cleanly back to its standalone core defaults.

Examples:
    # Create a backup tarball on the production server (safe while MUD is running):
    python3 scripts/import_production_areas.py --backup /home/havenlive -o ~/haven-prod-data.tgz

    # Pull a live backup tarball over SSH into backups/ and import it locally:
    python3 scripts/import_production_areas.py --pull haven@server:/home/havenlive

    # Import an existing production .tgz tarball (area + data + player + gods):
    python3 scripts/import_production_areas.py ~/haven-prod-data.tgz

    # Import only areas + VNUM overrides (skip player/, gods/, and extra data/):
    python3 scripts/import_production_areas.py ~/haven-prod-data.tgz --areas-only

    # Reset workspace back to standalone core defaults (limbo.are + codespecii.are):
    python3 scripts/import_production_areas.py --reset
"""

import argparse
from datetime import datetime
import inspect
import os
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AREA_DIR = os.path.join(REPO_ROOT, "area")
DATA_DIR = os.path.join(REPO_ROOT, "data")
PLAYER_DIR = os.path.join(REPO_ROOT, "player")
GODS_DIR = os.path.join(REPO_ROOT, "gods")
IMPORT_DIR = os.path.join(REPO_ROOT, "import")
BACKUPS_DIR = os.path.join(REPO_ROOT, "backups")

AREA_LST_PATH = os.path.join(DATA_DIR, "area.lst")
CONFIG_CFG_PATH = os.path.join(DATA_DIR, "config.cfg")
LEGACY_LIMBO_BACKUP_PATH = os.path.join(DATA_DIR, "limbo.are.standalone.bak")
STANDALONE_BACKUP_DIR = os.path.join(DATA_DIR, ".standalone_backup")

CORE_AREAS = {"limbo.are", "codespecii.are"}

# Unlinked/superseded legacy files that collide with active areas
EXCLUDED_UNLINKED_AREAS = {"twocity4.are", "drachenx.are", "area0.are", "prelude.are"}

# Tracked standalone data/ files backed up before full bundle imports
TRACKED_DATA_FILES = [
    "area.lst",
    "command.dat",
    "config.cfg",
    "dictionary.lst",
    "guild.dat",
    "help.dat",
    "music.txt",
    "quest.dat",
    "social.dat",
]

# Transient or unsafe files never copied into or out of runtime bundles
SKIPPED_DATA_FILES = {
    "area.lst",
    "config.cfg",
    "config.bk",
    "shutdown.txt",
    "copyover.data",
    "nohup.out",
    ".gitkeep",
}

SKIPPED_PLAYER_FILES = {
    "romtmp",
    ".gitkeep",
    "nohup.out",
}

BUNDLE_DIRS = ("area", "data", "player", "gods", "import")

PRODUCTION_VNUM_OVERRIDES = [
    ("VnumTemple", 701),
    ("VnumAltar", 703),
    ("VnumDonate", 705),
    ("VnumSchool", 3700),
    ("VnumChat", 1200),
    ("VnumParadox", 30790),
    ("VnumDemise", 4201),
    ("VnumHonor", 4300),
    ("VnumCircle", 4400),
    ("VnumBalance", 4500),
    ("VnumPrelude", 150),
    ("HometownChester", 701),
    ("HometownGeneva", 10995),
    ("HometownFigueres", 13959),
    ("HometownVenice", 1954),
    ("ObjVnumPit", 705),
    ("ObjVnumSchoolMace", 802),
    ("ObjVnumSchoolDagger", 827),
    ("ObjVnumSchoolSword", 826),
    ("ObjVnumSchoolSpear", 809),
    ("ObjVnumSchoolStaff", 808),
    ("ObjVnumSchoolAxe", 807),
    ("ObjVnumSchoolFlail", 806),
    ("ObjVnumSchoolWhip", 805),
    ("ObjVnumSchoolPolearm", 804),
    ("ObjVnumSchoolLance", 836),
    ("ObjVnumSchoolVest", 825),
    ("ObjVnumSchoolShield", 824),
    ("ObjVnumSchoolBanner", 812),
    ("ObjVnumMap", 715),
    ("ObjVnumGuide", 3733),
    ("ObjVnumTome", 3310),
    ("ObjVnumTree", 26500),
    ("ObjVnumVein", 26510),
    ("ObjVnumPlank", 28850),
    ("ObjVnumBlock", 28855),
    ("ObjVnumBandage", 3735),
    ("ObjVnumTassMushroom", 30500),
    ("MobVnumCityguard", 708),
    ("MobVnumFido", 711),
    ("MobVnumPatrolman", 2106),
    ("GroupVnumTrolls", 2100),
    ("GroupVnumOgres", 2101),
]

OVERRIDE_KEYS = {k for k, _ in PRODUCTION_VNUM_OVERRIDES}


def is_archive_path(path):
    lower = path.lower()
    return lower.endswith((".tgz", ".tar.gz", ".tar"))


def write_lf_file(src_path, dst_path, preserve_stat=True):
    """Copy a text/latin-1 file with CRLF normalized to LF."""
    with open(src_path, "r", encoding="latin-1") as f:
        content = f.read().replace("\r\n", "\n")
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    with open(dst_path, "w", encoding="latin-1", newline="\n") as f:
        f.write(content)
    if preserve_stat:
        shutil.copystat(src_path, dst_path)


def ensure_standalone_backup():
    """Snapshot pristine standalone core areas and tracked data/ files once."""
    area_bak = os.path.join(STANDALONE_BACKUP_DIR, "area")
    data_bak = os.path.join(STANDALONE_BACKUP_DIR, "data")
    os.makedirs(area_bak, exist_ok=True)
    os.makedirs(data_bak, exist_ok=True)

    # Migrate legacy single-file backup if present
    if os.path.exists(LEGACY_LIMBO_BACKUP_PATH):
        dst = os.path.join(area_bak, "limbo.are")
        if not os.path.exists(dst):
            shutil.move(LEGACY_LIMBO_BACKUP_PATH, dst)
        else:
            os.remove(LEGACY_LIMBO_BACKUP_PATH)

    for core_area in CORE_AREAS:
        src = os.path.join(AREA_DIR, core_area)
        dst = os.path.join(area_bak, core_area)
        if os.path.isfile(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)

    for fname in TRACKED_DATA_FILES:
        src = os.path.join(DATA_DIR, fname)
        dst = os.path.join(data_bak, fname)
        if os.path.isfile(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)


def parse_objects_map(limbo_text):
    """Return ordered list of (vnum, entry_text) from #OBJECTS section."""
    m = re.search(r"^#OBJECTS\n(.*?)\n^#0\b", limbo_text, re.M | re.S)
    if not m:
        return []
    objs_body = m.group(1)
    entries = re.split(r"(?=^#\d+\b)", objs_body, flags=re.M)
    parsed = []
    for entry in entries:
        em = re.match(r"^#(\d+)\b", entry)
        if em:
            parsed.append((int(em.group(1)), entry.rstrip("\n")))
    return parsed


def merge_limbo(src_limbo_path, standalone_limbo_path, dst_limbo_path):
    """
    Merge production limbo.are (1-50) with standalone default harvesting
    objects (60-90) without duplicating VNUMs if importing a post-cutover backup.
    """
    with open(standalone_limbo_path, "r", encoding="latin-1") as f:
        standalone_text = f.read().replace("\r\n", "\n")

    with open(src_limbo_path, "r", encoding="latin-1") as f:
        src_text = f.read().replace("\r\n", "\n")

    existing_vnums = {vnum for vnum, _ in parse_objects_map(src_text)}
    missing_entries = [
        entry
        for vnum, entry in parse_objects_map(standalone_text)
        if vnum >= 60 and vnum not in existing_vnums
    ]

    if missing_entries:
        extra_objs = "\n".join(missing_entries)
        obj_sec = re.search(r"(^#OBJECTS\n.*?\n)(^#0\b)", src_text, re.M | re.S)
        if obj_sec:
            src_text = (
                src_text[: obj_sec.start(2)]
                + extra_objs
                + "\n"
                + src_text[obj_sec.start(2) :]
            )

    with open(dst_limbo_path, "w", encoding="latin-1", newline="\n") as f:
        f.write(src_text)


def read_config_base(config_path=None):
    """Read non-VNUM keys from a config.cfg file."""
    target = config_path if (config_path and os.path.isfile(config_path)) else CONFIG_CFG_PATH
    base_lines = []
    if os.path.exists(target):
        with open(target, "r", encoding="latin-1") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped == "End":
                    continue
                key = stripped.split()[0]
                if key not in OVERRIDE_KEYS:
                    base_lines.append(stripped)
    if not base_lines:
        base_lines = [
            "Slaughter 0",
            "Doubledam 0",
            "Doubleexp 0",
            "Nosun 0",
            "Spookums 0",
            "Arena 0",
            "Resolver 0",
            "Wizlock 0",
            "Newlock 0",
            "Gxp 0",
            "Gqp 0",
            "Xpmult 1",
            "Manualxp 0",
            "Maxon 0",
        ]
    return base_lines


def write_config(include_production_overrides=True, source_config_path=None):
    base_lines = read_config_base(source_config_path)
    with open(CONFIG_CFG_PATH, "w", encoding="latin-1", newline="\n") as f:
        for line in base_lines:
            f.write(line + "\n")
        if include_production_overrides:
            for key, val in PRODUCTION_VNUM_OVERRIDES:
                f.write(f"{key} {val}\n")
        f.write("End\n")


def resolve_area_list(src_area_dir, src_data_dir=None, area_lst_arg=None):
    """Determine the ordered list of area files to load."""
    candidates = []
    if area_lst_arg:
        candidates.append(area_lst_arg)
    if src_data_dir:
        candidates.append(os.path.join(src_data_dir, "area.lst"))
    candidates.append(os.path.join(src_area_dir, "area.lst"))
    candidates.append(os.path.join(os.path.dirname(src_area_dir.rstrip("/")), "data", "area.lst"))

    for cand in candidates:
        if cand and os.path.isfile(cand):
            areas = []
            with open(cand, "r", encoding="latin-1") as f:
                for line in f:
                    name = line.strip()
                    if not name or name.startswith("$"):
                        break
                    areas.append(name)
            return areas, cand

    all_files = sorted(
        f for f in os.listdir(src_area_dir)
        if f.endswith(".are") and f not in EXCLUDED_UNLINKED_AREAS
    )
    return all_files, None


def safe_extract_tar(archive_path, dest_dir):
    """Safely extract a tar/tgz archive while blocking path traversal and special files."""
    dest_real = os.path.realpath(dest_dir)
    with tarfile.open(archive_path, "r:*") as tf:
        safe_members = []
        for member in tf.getmembers():
            norm_name = posixpath.normpath(member.name)
            if norm_name in ("", "."):
                continue
            if norm_name.startswith("/") or norm_name.startswith("../") or "/../" in norm_name or norm_name == "..":
                raise ValueError(f"Unsafe path in archive: {member.name}")
            if member.isdev() or member.ischr() or member.isblk() or member.isfifo():
                continue
            if member.issym() or member.islnk():
                link_target = posixpath.normpath(
                    posixpath.join(posixpath.dirname(norm_name), member.linkname)
                )
                if link_target.startswith("/") or link_target.startswith(".."):
                    raise ValueError(f"Unsafe link target in archive: {member.name} -> {member.linkname}")
            target_path = os.path.realpath(os.path.join(dest_real, norm_name))
            if target_path != dest_real and not target_path.startswith(dest_real + os.sep):
                raise ValueError(f"Archive member escapes destination: {member.name}")
            safe_members.append(member)

        extract_kwargs = {}
        if "filter" in inspect.signature(tf.extractall).parameters:
            extract_kwargs["filter"] = "data"
        tf.extractall(dest_dir, members=safe_members, **extract_kwargs)


def detect_source_layout(base_path):
    """
    Detect whether base_path is:
      - a Haven root containing area/ (and optionally data/, player/, gods/, import/),
      - a wrapper directory containing a single Haven root subdirectory, or
      - a plain area/ directory directly containing .are files.
    Returns dict of resolved directory paths.
    """
    def check_root(candidate):
        area_sub = os.path.join(candidate, "area")
        if os.path.isdir(area_sub):
            layout = {"root": candidate, "area": area_sub}
            for sub in ("data", "player", "gods", "import"):
                p = os.path.join(candidate, sub)
                if os.path.isdir(p):
                    layout[sub] = p
            return layout
        return None

    direct = check_root(base_path)
    if direct:
        return direct

    # Check single top-level wrapper directory (e.g. havenlive/area, havenlive/data, ...)
    entries = [
        os.path.join(base_path, e)
        for e in os.listdir(base_path)
        if not e.startswith(".") and os.path.isdir(os.path.join(base_path, e))
    ]
    if len(entries) == 1:
        nested = check_root(entries[0])
        if nested:
            return nested

    # Fallback: direct area directory containing .are files
    has_are = any(f.endswith(".are") for f in os.listdir(base_path) if os.path.isfile(os.path.join(base_path, f)))
    if has_are:
        parent_data = os.path.join(os.path.dirname(base_path.rstrip("/")), "data")
        layout = {"root": None, "area": base_path}
        if os.path.isdir(parent_data):
            layout["data"] = parent_data
        return layout

    raise ValueError(
        f"Could not locate an 'area/' directory or '.are' files inside {base_path}"
    )


def import_data_directory(src_data_dir):
    """Copy production runtime data/ files (excluding area.lst, config.cfg, and transient locks)."""
    copied = 0
    for entry in sorted(os.listdir(src_data_dir)):
        if entry in SKIPPED_DATA_FILES or entry.startswith("."):
            continue
        if entry.endswith((".bak", ".pre-init", ".tmp")):
            continue
        if entry == "helps.dat" and os.path.isfile(os.path.join(src_data_dir, "help.dat")):
            continue
        src_path = os.path.join(src_data_dir, entry)
        if not os.path.isfile(src_path):
            continue
        dst_path = os.path.join(DATA_DIR, entry)
        write_lf_file(src_path, dst_path, preserve_stat=True)
        copied += 1
    return copied


def import_tree_files(src_dir, dst_dir, skip_names=None):
    """Copy runtime files (such as player/, player/bk/, gods/, import/) preserving timestamps."""
    skip_names = skip_names or set()
    copied = 0
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        rel_root = os.path.relpath(root, src_dir)
        target_root = dst_dir if rel_root == "." else os.path.join(dst_dir, rel_root)
        os.makedirs(target_root, exist_ok=True)

        for fname in sorted(files):
            if fname in skip_names or fname.startswith(".") or fname.endswith((".o", ".tmp")):
                continue
            if fname.startswith("core"):
                continue
            src_path = os.path.join(root, fname)
            if not os.path.isfile(src_path):
                continue
            dst_path = os.path.join(target_root, fname)
            # Normalize CRLF if present while strictly preserving original mtime for laston/finger
            with open(src_path, "rb") as f:
                raw = f.read()
            if b"\r\n" in raw:
                raw = raw.replace(b"\r\n", b"\n")
                with open(dst_path, "wb") as f:
                    f.write(raw)
                shutil.copystat(src_path, dst_path)
            else:
                shutil.copy2(src_path, dst_path)
            copied += 1
    return copied


def do_import_layout(layout, area_lst_arg=None, areas_only=False):
    ensure_standalone_backup()

    src_area_dir = layout["area"]
    src_data_dir = layout.get("data")
    areas, _ = resolve_area_list(src_area_dir, src_data_dir, area_lst_arg)

    standalone_limbo = os.path.join(STANDALONE_BACKUP_DIR, "area", "limbo.are")
    dst_limbo = os.path.join(AREA_DIR, "limbo.are")
    if not os.path.isfile(standalone_limbo):
        standalone_limbo = dst_limbo

    # Restore pristine standalone codespecii.are before applying external areas
    standalone_codespec = os.path.join(STANDALONE_BACKUP_DIR, "area", "codespecii.are")
    if os.path.isfile(standalone_codespec):
        shutil.copy2(standalone_codespec, os.path.join(AREA_DIR, "codespecii.are"))

    src_limbo = os.path.join(src_area_dir, "limbo.are")
    if os.path.isfile(src_limbo):
        merge_limbo(src_limbo, standalone_limbo, dst_limbo)

    # Clear any stale external .are files from previous imports first
    for fname in os.listdir(AREA_DIR):
        if fname.endswith(".are") and fname not in CORE_AREAS:
            os.remove(os.path.join(AREA_DIR, fname))

    copied_areas = 0
    ordered_areas = ["limbo.are", "codespecii.are"]

    for fname in areas:
        if fname in CORE_AREAS or fname in EXCLUDED_UNLINKED_AREAS:
            continue
        src_path = os.path.join(src_area_dir, fname)
        if not os.path.isfile(src_path):
            print(f"Warning: {fname} listed in area.lst but not found in {src_area_dir}, skipping.")
            continue
        dst_path = os.path.join(AREA_DIR, fname)
        write_lf_file(src_path, dst_path, preserve_stat=True)
        ordered_areas.append(fname)
        copied_areas += 1

    copied_data = 0
    copied_players = 0
    copied_gods = 0
    copied_imports = 0

    if not areas_only:
        if src_data_dir and os.path.abspath(src_data_dir) != os.path.abspath(DATA_DIR):
            copied_data = import_data_directory(src_data_dir)
        if "player" in layout and os.path.abspath(layout["player"]) != os.path.abspath(PLAYER_DIR):
            copied_players = import_tree_files(layout["player"], PLAYER_DIR, SKIPPED_PLAYER_FILES)
        if "gods" in layout and os.path.abspath(layout["gods"]) != os.path.abspath(GODS_DIR):
            copied_gods = import_tree_files(layout["gods"], GODS_DIR, {".gitkeep"})
        if "import" in layout and os.path.abspath(layout["import"]) != os.path.abspath(IMPORT_DIR):
            copied_imports = import_tree_files(layout["import"], IMPORT_DIR, {".gitkeep"})

    with open(AREA_LST_PATH, "w", encoding="latin-1", newline="\n") as f:
        for fname in ordered_areas:
            f.write(fname + "\n")
        f.write("$\n")

    src_cfg = None
    if not areas_only and src_data_dir:
        cand_cfg = os.path.join(src_data_dir, "config.cfg")
        if os.path.isfile(cand_cfg):
            src_cfg = cand_cfg

    write_config(include_production_overrides=True, source_config_path=src_cfg)

    summary = [
        f"{copied_areas} external areas ({len(ordered_areas)} total in data/area.lst)",
        "production VNUM overrides in data/config.cfg",
    ]
    if not areas_only:
        if copied_data:
            summary.append(f"{copied_data} data files")
        if copied_players:
            summary.append(f"{copied_players} player saves")
        if copied_gods:
            summary.append(f"{copied_gods} god files")
        if copied_imports:
            summary.append(f"{copied_imports} import staging files")

    print("Import complete: " + ", ".join(summary) + ".")


def do_import(source_path, area_lst_arg=None, areas_only=False):
    source_path = os.path.abspath(source_path)
    if not os.path.exists(source_path):
        print(f"Error: source path not found: {source_path}", file=sys.stderr)
        sys.exit(1)

    if os.path.isfile(source_path):
        if not tarfile.is_tarfile(source_path):
            print(f"Error: file is not a valid tar/tgz archive: {source_path}", file=sys.stderr)
            sys.exit(1)
        with tempfile.TemporaryDirectory(prefix="haven-import-") as tmpdir:
            try:
                safe_extract_tar(source_path, tmpdir)
                layout = detect_source_layout(tmpdir)
            except Exception as exc:
                print(f"Error extracting bundle {source_path}: {exc}", file=sys.stderr)
                sys.exit(1)
            do_import_layout(layout, area_lst_arg=area_lst_arg, areas_only=areas_only)
    elif os.path.isdir(source_path):
        try:
            layout = detect_source_layout(source_path)
        except Exception as exc:
            print(f"Error inspecting directory {source_path}: {exc}", file=sys.stderr)
            sys.exit(1)
        do_import_layout(layout, area_lst_arg=area_lst_arg, areas_only=areas_only)
    else:
        print(f"Error: unsupported source path: {source_path}", file=sys.stderr)
        sys.exit(1)


def should_exclude_from_backup(rel_parts):
    """Filter out transient locks, sockets, tempfiles, and git metadata when creating a bundle."""
    name = rel_parts[-1]
    top = rel_parts[0]
    if name in (".git", ".gitkeep", "nohup.out", ".standalone_backup"):
        return True
    if name.startswith("core") or name.endswith((".o", ".bak", ".pre-init", ".tmp")):
        return True
    if top == "player" and name == "romtmp":
        return True
    if top == "data" and name in ("shutdown.txt", "copyover.data", "config.bk"):
        return True
    return False


def do_backup(haven_root, output_path=None):
    """Create a clean, read-only .tgz bundle of area/, data/, player/, gods/, and import/."""
    haven_root = os.path.abspath(haven_root)
    if not os.path.isdir(haven_root):
        print(f"Error: Haven root directory not found: {haven_root}", file=sys.stderr)
        sys.exit(1)

    for required in ("area", "data"):
        if not os.path.isdir(os.path.join(haven_root, required)):
            print(
                f"Error: '{required}/' directory missing in {haven_root}. "
                "Pass the Haven root directory (e.g. /home/havenlive).",
                file=sys.stderr,
            )
            sys.exit(1)

    if not output_path:
        os.makedirs(BACKUPS_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output_path = os.path.join(BACKUPS_DIR, f"haven-prod-data-{stamp}.tgz")
    else:
        output_path = os.path.abspath(output_path)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

    counts = {}
    with tarfile.open(output_path, "w:gz") as tf:
        for subdir in BUNDLE_DIRS:
            full_sub = os.path.join(haven_root, subdir)
            if not os.path.isdir(full_sub):
                continue
            added = 0
            for root, dirs, files in os.walk(full_sub):
                dirs[:] = sorted(d for d in dirs if not d.startswith("."))
                for fname in sorted(files):
                    full_path = os.path.join(root, fname)
                    rel_path = os.path.relpath(full_path, haven_root)
                    rel_parts = rel_path.split(os.sep)
                    if should_exclude_from_backup(rel_parts):
                        continue
                    if not os.path.isfile(full_path):
                        continue
                    tf.add(full_path, arcname=posixpath.join(*rel_parts), recursive=False)
                    added += 1
            counts[subdir] = added

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    breakdown = ", ".join(f"{k}: {v}" for k, v in counts.items())
    print(f"Created production backup bundle: {output_path} ({size_mb:.2f} MB; {breakdown})")
    return output_path


def do_pull(remote_spec, output_path=None, ssh_port=None, ssh_key=None, import_after=True, areas_only=False):
    """
    Pull a production backup bundle over SSH without interrupting the live game.
    Accepts either:
      - [user@]host:/path/to/existing-backup.tgz (copied via scp)
      - [user@]host:/path/to/havenlive          (streamed read-only via ssh + tar)
    """
    if ":" not in remote_spec:
        print(
            "Error: --pull requires [user@]host:/remote/path (e.g. haven@server:/home/havenlive)",
            file=sys.stderr,
        )
        sys.exit(1)

    host_part, remote_path = remote_spec.split(":", 1)
    if not host_part or not remote_path:
        print(f"Error: invalid remote specification: {remote_spec}", file=sys.stderr)
        sys.exit(1)

    if not output_path:
        os.makedirs(BACKUPS_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output_path = os.path.join(BACKUPS_DIR, f"haven-prod-data-{stamp}.tgz")
    else:
        output_path = os.path.abspath(output_path)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

    if is_archive_path(remote_path):
        cmd = ["scp"]
        if ssh_port:
            cmd.extend(["-P", str(ssh_port)])
        if ssh_key:
            cmd.extend(["-i", os.path.expanduser(ssh_key)])
        cmd.extend([remote_spec, output_path])
        print(f"Downloading remote archive {remote_spec} -> {output_path} ...")
        res = subprocess.run(cmd)
        if res.returncode != 0:
            sys.exit(res.returncode)
    else:
        ssh_cmd = ["ssh"]
        if ssh_port:
            ssh_cmd.extend(["-p", str(ssh_port)])
        if ssh_key:
            ssh_cmd.extend(["-i", os.path.expanduser(ssh_key)])

        quoted_root = shlex.quote(remote_path)
        remote_script = (
            f"cd {quoted_root} && "
            "dirs=''; "
            "for d in area data player gods import; do [ -d \"$d\" ] && dirs=\"$dirs $d\"; done; "
            "if [ -z \"$dirs\" ]; then echo 'No Haven runtime directories found' >&2; exit 1; fi; "
            "tar -czf - "
            "--exclude='.git' "
            "--exclude='.gitkeep' "
            "--exclude='nohup.out' "
            "--exclude='core*' "
            "--exclude='*.o' "
            "--exclude='*.bak' "
            "--exclude='player/romtmp' "
            "--exclude='data/shutdown.txt' "
            "--exclude='data/copyover.data' "
            "--exclude='data/config.bk' "
            "--exclude='data/.standalone_backup' "
            "$dirs"
        )
        ssh_cmd.extend([host_part, remote_script])
        print(f"Streaming read-only backup from {remote_spec} -> {output_path} ...")
        with open(output_path, "wb") as out_f:
            res = subprocess.run(ssh_cmd, stdout=out_f)
        if res.returncode != 0:
            if os.path.exists(output_path):
                os.remove(output_path)
            sys.exit(res.returncode)

    if not tarfile.is_tarfile(output_path):
        print(f"Error: pulled file is not a valid tar archive: {output_path}", file=sys.stderr)
        sys.exit(1)

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Saved backup bundle to {output_path} ({size_mb:.2f} MB).")

    if import_after:
        do_import(output_path, areas_only=areas_only)
    return output_path


def clear_directory_preserving_gitkeep(target_dir, preserve_subdirs=()):
    """Remove runtime files in target_dir while keeping .gitkeep placeholders."""
    if not os.path.isdir(target_dir):
        return 0
    removed = 0
    preserve_set = set(preserve_subdirs)
    for entry in os.listdir(target_dir):
        if entry == ".gitkeep":
            continue
        full_path = os.path.join(target_dir, entry)
        if entry in preserve_set and os.path.isdir(full_path):
            removed += clear_directory_preserving_gitkeep(full_path)
            continue
        if os.path.isdir(full_path) and not os.path.islink(full_path):
            shutil.rmtree(full_path)
        else:
            os.remove(full_path)
        removed += 1
    return removed


def do_reset():
    """Remove imported production files and restore standalone repository defaults."""
    removed_areas = 0
    for fname in os.listdir(AREA_DIR):
        if fname.endswith(".are") and fname not in CORE_AREAS:
            os.remove(os.path.join(AREA_DIR, fname))
            removed_areas += 1

    # Restore core area files from standalone backup
    area_bak = os.path.join(STANDALONE_BACKUP_DIR, "area")
    if os.path.isdir(area_bak):
        for core_area in CORE_AREAS:
            bak_file = os.path.join(area_bak, core_area)
            if os.path.isfile(bak_file):
                shutil.copy2(bak_file, os.path.join(AREA_DIR, core_area))
    elif os.path.exists(LEGACY_LIMBO_BACKUP_PATH):
        shutil.move(LEGACY_LIMBO_BACKUP_PATH, os.path.join(AREA_DIR, "limbo.are"))

    # Remove untracked runtime data/ spools and restore standalone tracked data/ files
    tracked_set = set(TRACKED_DATA_FILES)
    removed_data = 0
    for entry in os.listdir(DATA_DIR):
        if entry == ".standalone_backup":
            continue
        full_path = os.path.join(DATA_DIR, entry)
        if entry not in tracked_set and os.path.isfile(full_path):
            os.remove(full_path)
            removed_data += 1

    data_bak = os.path.join(STANDALONE_BACKUP_DIR, "data")
    if os.path.isdir(data_bak):
        for fname in TRACKED_DATA_FILES:
            bak_file = os.path.join(data_bak, fname)
            if os.path.isfile(bak_file):
                shutil.copy2(bak_file, os.path.join(DATA_DIR, fname))
    else:
        with open(AREA_LST_PATH, "w", encoding="latin-1", newline="\n") as f:
            f.write("limbo.are\ncodespecii.are\n$\n")
        write_config(include_production_overrides=False)

    if os.path.isdir(STANDALONE_BACKUP_DIR):
        shutil.rmtree(STANDALONE_BACKUP_DIR)
    if os.path.exists(LEGACY_LIMBO_BACKUP_PATH):
        os.remove(LEGACY_LIMBO_BACKUP_PATH)

    removed_players = clear_directory_preserving_gitkeep(PLAYER_DIR, preserve_subdirs=("bk",))
    removed_gods = clear_directory_preserving_gitkeep(GODS_DIR)
    removed_imports = clear_directory_preserving_gitkeep(IMPORT_DIR) if os.path.isdir(IMPORT_DIR) else 0

    print(
        f"Reset complete: removed {removed_areas} external areas, "
        f"{removed_data} runtime data spools, {removed_players} player files, "
        f"{removed_gods} god files, {removed_imports} import files; "
        "restored standalone defaults."
    )


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Backup, pull, or import Haven MUD production bundles (.tgz or directory) "
            "with runtime VNUM overrides, or reset back to standalone defaults."
        )
    )
    parser.add_argument(
        "source",
        nargs="?",
        help="Path to a production .tgz/.tar.gz bundle, Haven root directory, or area/ directory",
    )
    parser.add_argument(
        "--area-lst",
        dest="area_lst",
        help="Optional explicit path to production area.lst",
    )
    parser.add_argument(
        "--areas-only",
        action="store_true",
        help="Only import area/*.are files, data/area.lst, and data/config.cfg VNUM overrides (skip player/, gods/, and other data/ files)",
    )
    parser.add_argument(
        "--backup",
        metavar="HAVEN_ROOT",
        help="Create a read-only .tgz backup bundle (area/, data/, player/, gods/) from HAVEN_ROOT",
    )
    parser.add_argument(
        "--pull",
        metavar="[USER@]HOST:/PATH",
        help="Pull a .tgz backup bundle over SSH from a remote Haven root or remote .tgz file and import it",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output .tgz file path for --backup or --pull (defaults to backups/haven-prod-data-<timestamp>.tgz)",
    )
    parser.add_argument(
        "-p",
        "--port",
        type=int,
        help="Optional SSH port for --pull",
    )
    parser.add_argument(
        "-i",
        "--identity",
        help="Optional SSH private key path for --pull",
    )
    parser.add_argument(
        "--no-import",
        action="store_true",
        help="With --pull, only download the .tgz backup bundle without importing it yet",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Remove imported production files and restore standalone defaults",
    )
    args = parser.parse_args()

    modes = sum(bool(x) for x in (args.reset, args.backup, args.pull, args.source))
    if modes != 1:
        parser.print_help()
        sys.exit(1)

    if args.reset:
        do_reset()
    elif args.backup:
        do_backup(args.backup, output_path=args.output)
    elif args.pull:
        do_pull(
            args.pull,
            output_path=args.output,
            ssh_port=args.port,
            ssh_key=args.identity,
            import_after=not args.no_import,
            areas_only=args.areas_only,
        )
    else:
        do_import(args.source, area_lst_arg=args.area_lst, areas_only=args.areas_only)


if __name__ == "__main__":
    main()
