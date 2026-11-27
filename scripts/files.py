#!/usr/bin/env python3
"""File helpers that behave the same on Windows, macOS and Linux.

Usage:
    <python> files.py downloads                        # print the real Downloads folder
    <python> files.py recent [--dir DIR] [--n 20]      # newest files first: date, size, name
    <python> files.py copy PATTERN DEST_DIR [--name NEW_NAME] [--dir DIR]
    <python> files.py open PATH                        # open a folder or file in the file manager
    <python> files.py mail --to ADDRESS --subject TEXT --body-file NOTE   # open a ready email draft
    <python> files.py notes                            # field notes not sent yet
    <python> files.py mark-sent NOTE --via email|github  # record that the person sent it

mail: opens a new email in the person's mail app with the note as its text, and also copies the
note to the clipboard (if the mail app doesn't open, or the note is too long for a mail link, they
paste it into a new email). It never sends anything: the person presses Send.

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
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_setup import downloads_dir, unsent_notes  # noqa: E402

MAILTO_MAX = 1800  # longer mail links get cut off by some mail apps (e.g. Outlook on Windows)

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
    open_target(str(p))
    print(f"OPENED: {p}")


def open_target(target):
    if sys.platform.startswith("win"):
        os.startfile(target)  # noqa: S606 (Windows only)
    elif sys.platform == "darwin":
        subprocess.run(["open", target], check=False)
    else:
        subprocess.run(["xdg-open", target], check=False)


def to_clipboard(text):
    """Best effort, on every OS. Returns True if the text was copied."""
    if sys.platform.startswith("win"):
        cmds = [(["clip"], text.encode("utf-16"))]  # clip.exe reads UTF-16 with a BOM
    elif sys.platform == "darwin":
        cmds = [(["pbcopy"], text.encode("utf-8"))]
    else:
        cmds = [(["wl-copy"], text.encode("utf-8")), (["xclip", "-selection", "clipboard"], text.encode("utf-8")),
                (["xsel", "--clipboard", "--input"], text.encode("utf-8"))]
    for cmd, data in cmds:
        if shutil.which(cmd[0]):
            try:
                if subprocess.run(cmd, input=data, timeout=10).returncode == 0:
                    return True
            except (OSError, subprocess.SubprocessError):
                pass
    return False


def cmd_mail(a):
    body = Path(a.body_file).read_text(encoding="utf-8")
    # The Status line and HTML comments are for the local copy, not for the reader.
    body = re.sub(r"<!--.*?-->", "", re.sub(r"^Status:.*\n+", "", body, count=1, flags=re.M), flags=re.S).strip() + "\n"
    copied = to_clipboard(body)
    q = lambda t: quote(t.replace("\r\n", "\n").replace("\n", "\r\n"), safe="")
    url = f"mailto:{a.to}?subject={q(a.subject)}&body={q(body)}"
    short = len(url) > MAILTO_MAX
    if short:
        hint = "Paste the field note here (it was copied to your clipboard)." if copied else \
            f"Paste the field note here (file: {a.body_file})."
        url = f"mailto:{a.to}?subject={q(a.subject)}&body={q(hint)}"
    open_target(url)
    print(f"OPENED: email draft to {a.to}, subject {a.subject!r}" + (" (note too long for a mail link: paste it)" if short else ""))
    print(f"CLIPBOARD: {'note copied' if copied else 'not copied'}")
    print("The person reviews it and presses Send. If no mail app opened, they write a new email to "
          f"{a.to} (e.g. in Outlook on the web) and paste the note.")


def cmd_notes(_):
    notes = unsent_notes()
    print("\n".join(notes) if notes else "No unsent field notes.")


def cmd_mark_sent(a):
    p = Path(a.note)
    text = p.read_text(encoding="utf-8")
    line = f"Status: sent by {a.via} on {datetime.now():%Y-%m-%d}"
    if re.search(r"^Status:.*$", text, re.M):
        text = re.sub(r"^Status:.*$", line, text, count=1, flags=re.M)
    else:
        text = line + "\n\n" + text
    p.write_text(text, encoding="utf-8")
    print(f"MARKED: {p.name} -> {line}")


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
    m = sub.add_parser("mail")
    m.add_argument("--to", required=True)
    m.add_argument("--subject", required=True)
    m.add_argument("--body-file", required=True)
    m.set_defaults(fn=cmd_mail)
    sub.add_parser("notes").set_defaults(fn=cmd_notes)
    k = sub.add_parser("mark-sent")
    k.add_argument("note")
    k.add_argument("--via", choices=["email", "github"], required=True)
    k.set_defaults(fn=cmd_mark_sent)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
