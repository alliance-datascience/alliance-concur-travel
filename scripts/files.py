#!/usr/bin/env python3
"""File helpers that behave the same on Windows, macOS and Linux.

Usage:
    <python> files.py downloads                        # print the real Downloads folder
    <python> files.py recent [--dir DIR] [--n 20]      # newest files first: date, size, name
    <python> files.py copy PATTERN DEST_DIR [--name NEW_NAME] [--dir DIR]
    <python> files.py open PATH                        # open a folder or file in the file manager

copy: PATTERN is a wildcard (e.g. "WhatsApp Image 2026-11-20 at 11.10.21*") matched, ignoring
case, against the file names in DIR (default: Downloads). Odd spaces in names (WhatsApp on macOS
puts a narrow no-break space before AM/PM) count as normal spaces, so the pattern can be typed
plainly. With --name the pattern must match exactly one file, which is copied under the new name
(the original extension is added if missing). It never overwrites an existing file, and the
originals are never moved or changed (the copy keeps the file's date).
"""
import argparse
import fnmatch
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_setup import downloads_dir  # noqa: E402

ODD_SPACES = {" ": " ", " ": " ", " ": " ", " ": " "}


def norm(s):
    for odd, plain in ODD_SPACES.items():
        s = s.replace(odd, plain)
    return s.casefold()


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def files_in(d):
    return [p for p in Path(d).iterdir() if p.is_file() and not p.name.startswith(".")]


def cmd_downloads(_):
    print(downloads_dir())


def cmd_recent(a):
    d = Path(a.dir) if a.dir else downloads_dir()
    files = sorted(files_in(d), key=lambda p: p.stat().st_mtime, reverse=True)
    print(f"# {d}")
    for p in files[: a.n]:
        st = p.stat()
        print(f"{datetime.fromtimestamp(st.st_mtime):%Y-%m-%d %H:%M}  {human(st.st_size):>9}  {p.name}")


def cmd_copy(a):
    src = Path(a.dir) if a.dir else downloads_dir()
    pattern = norm(a.pattern)
    matches = sorted(p for p in files_in(src) if fnmatch.fnmatchcase(norm(p.name), pattern))
    if not matches:
        sys.exit(f"No file in {src} matches {a.pattern!r}")
    if a.name and len(matches) != 1:
        sys.exit(f"--name needs exactly one match; {len(matches)} files match: " + "; ".join(p.name for p in matches))
    dest = Path(a.dest)
    dest.mkdir(parents=True, exist_ok=True)
    for p in matches:
        new = a.name or p.name
        if a.name and not new.lower().endswith(p.suffix.lower()):
            new += p.suffix
        target = dest / new
        if target.exists():
            print(f"SKIPPED (already exists): {target}")
            continue
        shutil.copy2(p, target)
        print(f"COPIED: {p.name} -> {target}")


def cmd_open(a):
    p = Path(a.path)
    if not p.exists():
        sys.exit(f"Not found: {p}")
    if sys.platform.startswith("win"):
        os.startfile(str(p))  # noqa: S606 (Windows only)
    elif sys.platform == "darwin":
        subprocess.run(["open", str(p)], check=False)
    else:
        subprocess.run(["xdg-open", str(p)], check=False)
    print(f"OPENED: {p}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("downloads").set_defaults(fn=cmd_downloads)
    r = sub.add_parser("recent")
    r.add_argument("--dir")
    r.add_argument("--n", type=int, default=20)
    r.set_defaults(fn=cmd_recent)
    c = sub.add_parser("copy")
    c.add_argument("pattern")
    c.add_argument("dest")
    c.add_argument("--name")
    c.add_argument("--dir")
    c.set_defaults(fn=cmd_copy)
    o = sub.add_parser("open")
    o.add_argument("path")
    o.set_defaults(fn=cmd_open)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
