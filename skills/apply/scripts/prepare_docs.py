#!/usr/bin/env python3
"""Get documents ready for the e-PASS form: pdf, png or jpg, 2 MB at most.

  prepare_docs.py check FILE...                     size and type of each file
  prepare_docs.py join FRONT [BACK] --out FILE.pdf  one image per side, one PDF page

Works offline. Never changes the original files. `join` needs Pillow (pip install Pillow).
"""
import argparse
import io
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LIMIT = 2 * 1024 * 1024
TARGET = int(LIMIT * 0.9)
KINDS = {".pdf": b"%PDF", ".png": b"\x89PNG", ".jpg": b"\xff\xd8", ".jpeg": b"\xff\xd8"}
PAGE = (2480, 3508)  # A4 at 300 dpi


def check(paths):
    good = True
    for p in map(Path, paths):
        problems = []
        if not p.is_file():
            problems.append("not found")
        else:
            magic = KINDS.get(p.suffix.lower())
            if magic is None:
                problems.append(f"type {p.suffix or '(none)'} is not accepted, use pdf, png or jpg")
            elif not p.read_bytes()[:1024].lstrip().startswith(magic):
                problems.append(f"the content is not really {p.suffix}")
            if p.stat().st_size > LIMIT:
                problems.append("over 2 MB")
        size = f"{p.stat().st_size / 1024:.0f} KB" if p.is_file() else "-"
        print(f"{'OK ' if not problems else 'FIX'}  {p.name}  {size}  {'; '.join(problems)}".rstrip())
        good = good and not problems
    return 0 if good else 1


def load(path, tmp):
    from PIL import Image, ImageOps

    path = Path(path)
    if path.suffix.lower() in (".heic", ".heif"):
        try:
            import pillow_heif
            pillow_heif.register_heif_opener()
        except ImportError:
            if not shutil.which("sips"):
                sys.exit("HEIC photo: pip install pillow-heif, or export it as JPG")
            jpg = Path(tmp) / (path.stem + ".jpg")
            subprocess.run(["sips", "-s", "format", "jpeg", str(path), "--out", str(jpg)],
                           check=True, stdout=subprocess.DEVNULL)
            path = jpg
    im = ImageOps.exif_transpose(Image.open(path))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        white = Image.new("RGB", im.size, "white")
        white.paste(im, mask=im.getchannel("A"))
        return white
    return im.convert("RGB")


def join(images, out):
    try:
        from PIL import Image
    except ImportError:
        sys.exit("Pillow is missing: pip install Pillow")
    out = Path(out)
    if out.suffix.lower() != ".pdf":
        sys.exit("--out must end in .pdf")
    if out.exists():
        sys.exit(f"{out} already exists, choose another name")
    with tempfile.TemporaryDirectory() as tmp:
        sides = [load(p, tmp) for p in images]
    page = Image.new("RGB", PAGE, "white")
    margin, gap = 200, 150
    slot = (PAGE[1] - 2 * margin - gap * (len(sides) - 1)) // len(sides)
    for i, im in enumerate(sides):
        scale = min((PAGE[0] - 2 * margin) / im.width, slot / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        page.paste(im, ((PAGE[0] - im.width) // 2, margin + i * (slot + gap) + (slot - im.height) // 2))
    for dpi, quality in ((300, 88), (300, 75), (220, 80), (200, 70), (150, 70)):
        small = page if dpi == 300 else page.resize((PAGE[0] * dpi // 300, PAGE[1] * dpi // 300), Image.LANCZOS)
        buf = io.BytesIO()
        small.save(buf, "PDF", resolution=dpi, quality=quality)
        if buf.tell() <= TARGET:
            break
    else:
        sys.exit("Could not get it under 2 MB")
    out.write_bytes(buf.getvalue())
    print(f"{out}  {buf.tell() / 1024:.0f} KB, {dpi} dpi. Open it and check that every number is readable.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("files", nargs="+")
    j = sub.add_parser("join")
    j.add_argument("images", nargs="+")
    j.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "check":
        return check(a.files)
    if len(a.images) > 2:
        ap.error("join takes one or two images")
    return join(a.images, a.out)


if __name__ == "__main__":
    sys.exit(main())
