#!/usr/bin/env python3
"""Prepares receipts so Claude can read them with fewer credits.

Usage:
    <python> receipts.py scan PATH... [--since YYYY-MM-DD] [--match PATTERN] [--out DIR] [--max-mp 0.8]

PATH is a file or a folder (e.g. the Downloads folder). For every PDF or image found:
  - PDF: extracts its text (with pypdf, or the pdftotext program if it's installed) into a .txt
    file. Reading text costs far fewer credits than reading the PDF pages as images. A PDF with
    little or no text (a scan or photo) is marked needs_vision.
  - Image: saves a smaller JPEG copy (about 0.8 megapixels by default, rotated upright) that is
    still legible and costs fewer credits to read. Needs pillow; on macOS it falls back to the
    built-in sips tool. HEIC photos are converted to JPEG the same way.
Originals are never changed. Copies and text files go to --out (default: a folder in the
system's temporary directory, printed in the output).

Prints a JSON line with out_dir and counts, then one JSON line per receipt with "read" (what to read: the .txt file, the smaller image,
or the original), "kind", "pages", "chars" and "needs_vision" (true = read it as an image).

--since keeps only files modified on or after that date (for folders); --match keeps only names
matching a wildcard (odd spaces in WhatsApp names count as normal spaces, case is ignored).
"""
import argparse
import fnmatch
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".heif"}
ODD_SPACES = {" ": " ", " ": " ", " ": " ", " ": " "}
MIN_TEXT_PER_PAGE = 40  # fewer characters than this per page = probably a scan


def norm(s):
    for odd, plain in ODD_SPACES.items():
        s = s.replace(odd, plain)
    return s.casefold()


def candidates(paths, since, match):
    out = []
    for raw in paths:
        p = Path(raw).expanduser()
        if p.is_dir():
            files = [f for f in p.iterdir() if f.is_file() and not f.name.startswith(".")]
            if since:
                files = [f for f in files if datetime.fromtimestamp(f.stat().st_mtime) >= since]
        elif p.is_file():
            files = [p]
        else:
            print(f"Not found: {p}", file=sys.stderr)
            continue
        for f in files:
            if f.suffix.lower() != ".pdf" and f.suffix.lower() not in IMAGE_EXT:
                continue
            if match and not fnmatch.fnmatchcase(norm(f.name), norm(match)):
                continue
            out.append(f)
    return sorted(set(out), key=lambda f: f.stat().st_mtime)


def pdf_text(path):
    """Returns (text, pages) or (None, pages) if no extractor is available."""
    try:
        from pypdf import PdfReader  # optional
        reader = PdfReader(str(path))
        pages = [(pg.extract_text() or "") for pg in reader.pages]
        return "\n\n--- page break ---\n\n".join(pages), len(pages)
    except ImportError:
        pass
    except Exception as e:  # damaged or encrypted PDF
        return None, f"error: {e}"
    pages = count_pdf_pages(path)
    tool = shutil.which("pdftotext")
    if tool:
        try:
            r = subprocess.run([tool, "-layout", str(path), "-"], capture_output=True, timeout=60)
            if r.returncode == 0:
                return r.stdout.decode("utf-8", "replace").replace("\f", "\n\n--- page break ---\n\n"), pages
        except (OSError, subprocess.SubprocessError):
            pass
    return None, pages


def count_pdf_pages(path):
    try:
        data = path.read_bytes()
    except OSError:
        return None
    n = len(re.findall(rb"/Type\s*/Page(?![s\w])", data))
    return n or None


def shrink_image(path, target, max_mp):
    """Saves an upright, smaller JPEG copy at target. Returns (path_or_None, note)."""
    try:
        from PIL import Image, ImageOps  # optional
        try:
            import pillow_heif  # optional, for HEIC
            pillow_heif.register_heif_opener()
        except ImportError:
            pass
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im)
            w, h = im.size
            scale = min(1.0, (max_mp * 1_000_000 / float(w * h)) ** 0.5, 1568.0 / max(w, h))
            if scale < 1.0:
                im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
            im.convert("RGB").save(target, "JPEG", quality=82, optimize=True)
            return target, f"{w}x{h} -> {im.size[0]}x{im.size[1]}"
    except ImportError:
        pass
    except Exception as e:  # unreadable by pillow (e.g. HEIC without pillow-heif)
        note = f"pillow could not open it ({e.__class__.__name__})"
        if sys.platform != "darwin":
            return None, note
    if sys.platform == "darwin" and shutil.which("sips"):
        side = int((max_mp * 1_000_000 * 4 / 3) ** 0.5)  # long side for a 4:3 photo
        r = subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82",
                            "--resampleHeightWidthMax", str(min(side, 1568)), str(path), "--out", str(target)],
                           capture_output=True, timeout=60)
        if r.returncode == 0 and target.exists():
            return target, "resized with sips"
    return None, "no pillow: read the original (install pillow to save credits)"


def cmd_scan(a):
    since = datetime.strptime(a.since, "%Y-%m-%d") if a.since else None
    files = candidates(a.paths, since, a.match)
    key = hashlib.sha1("|".join(str(Path(p).resolve()) for p in a.paths).encode()).hexdigest()[:8]
    out_dir = Path(a.out) if a.out else Path(tempfile.gettempdir()) / "alliance-concur-travel" / f"receipts-{key}"
    out_dir.mkdir(parents=True, exist_ok=True)
    items = []
    for i, f in enumerate(files, 1):
        item = {"id": i, "file": f.name, "path": str(f), "modified": f"{datetime.fromtimestamp(f.stat().st_mtime):%Y-%m-%d %H:%M}"}
        if f.suffix.lower() == ".pdf":
            text, pages = pdf_text(f)
            item.update(kind="pdf", pages=pages)
            n_pages = pages if isinstance(pages, int) and pages > 0 else 1
            if text and len(text.strip()) >= MIN_TEXT_PER_PAGE * n_pages:
                txt = out_dir / f"{i:02d} {f.stem}.txt"
                txt.write_text(text, encoding="utf-8")
                item.update(read=str(txt), chars=len(text), needs_vision=False)
            else:
                item.update(read=str(f), chars=len(text.strip()) if text else 0, needs_vision=True,
                            note="scanned or no text extractor: read the PDF itself" if text is None or not text.strip()
                            else "little text: read the PDF itself")
        else:
            small, note = shrink_image(f, out_dir / f"{i:02d} {f.stem}.jpg", a.max_mp)
            item.update(kind="image", read=str(small or f), needs_vision=True, note=note)
        items.append(item)
    result = {"out_dir": str(out_dir), "count": len(items),
              "text_only": sum(1 for x in items if not x["needs_vision"]), "receipts": items}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    # One receipt per line: compact output costs fewer credits to read.
    head = {k: v for k, v in result.items() if k != "receipts"}
    print(json.dumps(head, ensure_ascii=False))
    for x in items:
        print(json.dumps(x, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("paths", nargs="+")
    s.add_argument("--since")
    s.add_argument("--match")
    s.add_argument("--out")
    s.add_argument("--max-mp", type=float, default=0.8)
    s.set_defaults(fn=cmd_scan)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
