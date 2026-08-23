#!/usr/bin/env python3
"""Bulk resize/compress images. Requires Pillow."""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("error: Pillow required — run: pip install pillow", file=sys.stderr)
    raise SystemExit(1)

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}


def compute_size(w: int, h: int, max_side: int | None, scale: float | None) -> tuple[int, int]:
    if max_side:
        factor = max_side / max(w, h)
        if factor < 1:
            return max(1, round(w * factor)), max(1, round(h * factor))
        return w, h
    if scale and scale != 1.0:
        return max(1, round(w * scale)), max(1, round(h * scale))
    return w, h


def process(path: Path, out_dir: Path, args) -> tuple[Path | None, int, int]:
    try:
        with Image.open(path) as im:
            orig = im.size
            im.load()
            if im.mode in ("P", "RGBA") and args.format in ("jpg", "jpeg"):
                im = im.convert("RGB")
            new_size = compute_size(*orig, args.max_side, args.scale)
            if new_size != orig:
                im = im.resize(new_size, Image.LANCZOS)
            fmt = (args.format or path.suffix.lstrip(".")).lower()
            fmt = {"jpg": "JPEG", "png": "PNG", "webp": "WEBP"}.get(fmt, fmt.upper())
            out_path = out_dir / f"{path.stem}{args.suffix}.{args.format or path.suffix.lstrip('.')}"
            save_kwargs = {}
            if fmt == "JPEG":
                save_kwargs.update(quality=args.quality, optimize=True)
            elif fmt == "WEBP":
                save_kwargs.update(quality=args.quality)
            im.save(out_path, fmt, **save_kwargs)
            return out_path, orig, new_size
    except Exception as e:
        print(f"failed: {path.name}: {e}", file=sys.stderr)
        return None, 0, 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Bulk resize/compress images.")
    p.add_argument("inputs", nargs="+", type=Path,
                   help="files and/or directories")
    p.add_argument("--max-side", type=int, help="fit within NxN box (keeps aspect)")
    p.add_argument("--scale", type=float, help="scale factor, e.g. 0.5")
    p.add_argument("-f", "--format", choices=("jpg", "png", "webp"),
                   help="convert output format")
    p.add_argument("-q", "--quality", type=int, default=85, help="JPEG/WebP quality (default 85)")
    p.add_argument("-o", "--out-dir", type=Path, default=None,
                   help="output directory (default: alongside input)")
    p.add_argument("--suffix", default="_resized")
    args = p.parse_args(argv)

    if not args.max_side and not args.scale and not args.format:
        p.error("provide --max-side, --scale, or --format")

    files: list[Path] = []
    for item in args.inputs:
        if item.is_dir():
            files.extend(f for f in sorted(item.iterdir()) if f.suffix.lower() in SUPPORTED)
        elif item.is_file() and item.suffix.lower() in SUPPORTED:
            files.append(item)
        else:
            print(f"skipping (unsupported): {item}", file=sys.stderr)
    if not files:
        print("no images found.", file=sys.stderr)
        return 1

    out_dir = args.out_dir
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    total_before = total_after = 0
    for f in files:
        dest = out_dir or f.parent
        result, before, after = process(f, dest, args)
        if result is None:
            continue
        kb_b, kb_a = f.stat().st_size // 1024, result.stat().st_size // 1024
        total_before += kb_b
        total_after += kb_a
        print(f"{f.name}: {before[0]}x{before[1]} -> {after[0]}x{after[1]}, "
              f"{kb_b} KB -> {kb_a} KB ({result.name})")

    if total_before:
        saved = 100 * (total_before - total_after) / total_before
        print(f"\ntotal: {total_before:,} KB -> {total_after:,} KB ({saved:+.0f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
