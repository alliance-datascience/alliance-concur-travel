#!/usr/bin/env python3
"""Checks what the alliance-concur-travel skill needs on this computer.

Usage:
    <python> check_setup.py [--no-network]

Works on Windows, macOS and Linux with Python 3.8+ and only the standard library.
It installs nothing and changes nothing. It prints a JSON report:

  ready               every required item is present
  python_for_scripts  the Python to use for every script of the skill (save it in the profile)
  missing             what's missing, whether it's required and whether it needs admin rights
  install_commands    commands that would install what's missing (run only with the person's OK)
  admin               whether this user is an administrator (true / false / null = unknown)
  downloads_dir       the real Downloads folder (follows OneDrive redirection on Windows)
  update_available    whether a newer release of the skill exists (null = couldn't check)
  unsent_field_notes  feedback notes from earlier uses that haven't been sent yet

If Python itself is missing this script can't run: see references/setup.md.
"""
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

REPO = "alliance-datascience/alliance-concur-travel"
SKILL_DIR = Path(__file__).resolve().parent.parent
PROFILE_DIR = Path.home() / ".claude" / "alliance-concur-travel"
VENV_DIR = PROFILE_DIR / ".venv"
MIN_PY = (3, 8)
# (import name, pip name, required, what it's for)
PACKAGES = [
    ("openpyxl", "openpyxl", True, "Excel expense sheet"),
    ("reportlab", "reportlab", False, "PDF of the expense sheet (without it, export the Excel file to PDF)"),
    ("PIL", "pillow", False, "smaller copies of receipt photos, so reading them costs fewer credits"),
    ("pypdf", "pypdf", False, "reading PDF receipts as text, which costs fewer credits than reading them as images"),
]
PROBE = (
    "import json, importlib.util\n"
    "try:\n    from importlib.metadata import version\nexcept ImportError:\n    version = None\n"
    "out = {}\n"
    "for mod, dist in %r:\n"
    "    if importlib.util.find_spec(mod) is None:\n        out[mod] = None\n        continue\n"
    "    try:\n        out[mod] = version(dist) if version else 'installed'\n"
    "    except Exception:\n        out[mod] = 'installed'\n"
    "print(json.dumps(out))\n"
) % ([(m, d) for m, d, _, _ in PACKAGES],)


def run(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.SubprocessError) as e:
        return None, str(e)


def os_name():
    s = platform.system()
    return {"Darwin": "macOS", "Windows": "Windows", "Linux": "Linux"}.get(s, s)


def os_version(name):
    if name == "macOS":
        return platform.mac_ver()[0]
    if name == "Windows":
        return f"{platform.release()} (build {platform.version()})"
    if name == "Linux":
        try:
            for line in Path("/etc/os-release").read_text().splitlines():
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip('"')
        except OSError:
            pass
    return platform.release()


def is_admin(name):
    try:
        if name == "Windows":
            code, out = run(["whoami", "/groups"])
            if code == 0:
                # BUILTIN\Administrators; listed even when the window isn't elevated.
                return "S-1-5-32-544" in out
            import ctypes
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            return True
        if name == "macOS" and shutil.which("dseditgroup"):
            user = os.environ.get("USER") or Path.home().name
            code, _ = run(["dseditgroup", "-o", "checkmember", "-m", user, "admin"])
            if code in (0, 67):  # 0 = member, 67 = not a member
                return code == 0
        code, out = run(["id", "-Gn"])
        if code == 0:
            groups = set(out.split())
            wanted = {"admin"} if name == "macOS" else {"sudo", "wheel", "admin"}
            return bool(groups & wanted)
    except Exception:
        pass
    return None


def downloads_dir(name=None):
    name = name or os_name()
    if name == "Windows":
        try:
            import ctypes
            import uuid
            guid = (ctypes.c_ubyte * 16).from_buffer_copy(
                uuid.UUID("374DE290-123F-4565-9164-39C4925E467B").bytes_le)  # FOLDERID_Downloads
            path = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(path)) == 0:
                value = path.value
                ctypes.windll.ole32.CoTaskMemFree(path)
                if value:
                    return Path(value)
        except Exception:
            pass
    elif name == "Linux":
        code, out = run(["xdg-user-dir", "DOWNLOAD"])
        if code == 0 and out.strip() and out.strip() != str(Path.home()):
            return Path(out.strip())
    return Path.home() / "Downloads"


def venv_python():
    return VENV_DIR / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def probe(python):
    code, out = run([str(python), "-c", PROBE], timeout=60)
    if code != 0 or not out.strip():
        return None
    try:
        return json.loads(out.strip().splitlines()[-1])
    except ValueError:
        return None


def other_pythons(name):
    """Other Python 3 interpreters on this computer (they may already have the libraries)."""
    names = ["python.exe", "python3.exe"] if name == "Windows" else ["python3", "python"]
    seen, found = {Path(sys.executable).resolve()}, []
    for d in os.environ.get("PATH", "").split(os.pathsep):
        for n in names:
            p = Path(d) / n
            if not p.is_file() or "WindowsApps" in str(p):  # the Microsoft Store stub opens the Store
                continue
            if name == "macOS" and str(p).startswith("/usr/bin/"):
                # /usr/bin/python3 opens an install dialog when Apple's command line tools are missing.
                code, _ = run(["xcode-select", "-p"], timeout=10)
                if code != 0:
                    continue
            try:
                r = p.resolve()
            except OSError:
                continue
            if r not in seen:
                seen.add(r)
                found.append(p)
    return found


def unsent_notes():
    d = PROFILE_DIR / "field-notes"
    if not d.is_dir():
        return []
    out = []
    for f in sorted(d.glob("*.md")):
        try:
            head = f.read_text(encoding="utf-8", errors="replace")[:400]
        except OSError:
            continue
        if not re.search(r"^Status: sent", head, re.M):
            out.append(str(f))
    return out


def find_chrome(name):
    if name == "macOS":
        cands = [Path("/Applications/Google Chrome.app"), Path.home() / "Applications/Google Chrome.app"]
    elif name == "Windows":
        cands = [Path(os.environ[e]) / "Google/Chrome/Application/chrome.exe"
                 for e in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA") if os.environ.get(e)]
    else:
        for exe in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
            if shutil.which(exe):
                return shutil.which(exe)
        cands = []
    return next((str(c) for c in cands if c.exists()), None)


def skill_version():
    try:
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        m = re.search(r'^\s*version:\s*"?([0-9][0-9.]*)"?', text, re.M)
        return m.group(1) if m else None
    except OSError:
        return None


def latest_version():
    url = f"https://api.github.com/repos/{REPO}/releases/latest"
    data = None
    try:
        import urllib.request
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                   "User-Agent": "alliance-concur-travel-skill"})
        with urllib.request.urlopen(req, timeout=6) as r:
            data = json.load(r)
    except Exception:
        # Some Python installs lack SSL certificates; the system's curl usually has them.
        curl = shutil.which("curl.exe") or shutil.which("curl")
        if curl:
            code, out = run([curl, "-sL", "--max-time", "6", "-H", "User-Agent: alliance-concur-travel-skill", url])
            try:
                data = json.loads(out) if code == 0 else None
            except ValueError:
                data = None
    tag = (data or {}).get("tag_name") or ""
    return tag.lstrip("vV") or None


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or ""))


def main():
    network = "--no-network" not in sys.argv
    name = os_name()
    admin = is_admin(name)
    py_ok = sys.version_info[:2] >= MIN_PY
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    has_pip = importlib.util.find_spec("pip") is not None
    externally_managed = (not in_venv) and Path(sysconfig.get_paths()["stdlib"], "EXTERNALLY-MANAGED").exists()
    has_venv = importlib.util.find_spec("venv") is not None and importlib.util.find_spec("ensurepip") is not None

    pkgs = probe(sys.executable) or {m: None for m, _, _, _ in PACKAGES}
    python_for_scripts = sys.executable
    vp = venv_python()
    venv_pkgs = probe(vp) if vp.exists() else None
    required = [m for m, _, req, _ in PACKAGES if req]
    python_note = None
    if venv_pkgs and all(venv_pkgs.get(m) for m in required) and not all(pkgs.get(m) for m in required):
        pkgs, python_for_scripts = venv_pkgs, str(vp)
    if not all(pkgs.get(m) for m in required):
        # Another Python on this computer may already have the libraries: use it instead of installing.
        best = None
        for other in other_pythons(name):
            op = probe(other)
            if op and all(op.get(m) for m in required):
                score = sum(1 for v in op.values() if v)
                if best is None or score > best[0]:
                    best = (score, other, op)
        if best:
            _, other, op = best
            pkgs, python_for_scripts = op, str(other)
            python_note = f"{sys.executable} lacks the libraries; {other} already has them, so the scripts use it."

    missing, commands = [], []
    if not py_ok:
        missing.append({"item": f"Python {MIN_PY[0]}.{MIN_PY[1]} or newer (found {platform.python_version()})",
                        "kind": "program", "required": True, "for": "all the skill's scripts", "needs_admin": True})
    lacking = [(m, d, req, why) for m, d, req, why in PACKAGES if not pkgs.get(m)]
    for m, d, req, why in lacking:
        missing.append({"item": d, "kind": "python library", "required": req, "for": why, "needs_admin": False})
    if lacking and py_ok:
        names = " ".join(d for _, d, _, _ in lacking)
        if has_pip and not externally_managed:
            commands.append(f'"{python_for_scripts}" -m pip install{"" if in_venv else " --user"} {names}')
        elif has_venv:
            commands.append(f'"{sys.executable}" -m venv "{VENV_DIR}"')
            commands.append(f'"{vp}" -m pip install ' + " ".join(d for _, d, _, _ in PACKAGES))
            python_for_scripts = str(vp)
        else:
            missing.append({"item": "Python's pip and venv modules", "kind": "program", "required": True,
                            "for": "installing the Python libraries", "needs_admin": True})
            if name == "Linux":
                commands.append("sudo apt install python3-pip python3-venv   # Debian/Ubuntu; Fedora: sudo dnf install python3-pip")

    chrome = find_chrome(name)
    current = skill_version()
    latest = latest_version() if network else None
    report = {
        "os": name,
        "os_version": os_version(name),
        "arch": platform.machine(),
        "admin": admin,
        "python": {"executable": sys.executable, "version": platform.python_version(), "ok": py_ok,
                   "pip": has_pip, "venv_module": has_venv, "externally_managed": externally_managed,
                   "in_venv": in_venv},
        "packages": pkgs,
        "python_for_scripts": python_for_scripts,
        "python_note": python_note,
        "ready": py_ok and all(pkgs.get(m) for m in required),
        "missing": missing,
        "install_commands": commands,
        "downloads_dir": str(downloads_dir(name)),
        "downloads_exists": downloads_dir(name).is_dir(),
        "profile_dir": str(PROFILE_DIR),
        "profile_exists": (PROFILE_DIR / "profile.md").is_file(),
        "chrome": chrome,
        "git": shutil.which("git"),
        "gh": shutil.which("gh"),
        "skill_version": current,
        "latest_version": latest,
        "update_available": (vtuple(latest) > vtuple(current)) if (latest and current) else None,
        "unsent_field_notes": unsent_notes(),
    }
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
