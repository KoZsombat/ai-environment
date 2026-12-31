#!/usr/bin/env python3
"""Rasterize an SVG/HTML artifact to PNG (or WebP when a converter exists).

Usage:
  python3 render_asset.py art/art-1.svg --out art/art-1.png [--width 1440 --height 640]
  python3 render_asset.py prototype/index.html --out preview.png --width 1440 --height 900

Uses an installed Chrome/Chromium; no network, no Python dependencies. PNG is
always produced; --format webp converts with cwebp/ffmpeg when installed.
Optionally scale with --scale 2 for high-DPI assets.
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

CHROME_PATHS = [
    os.environ.get("CHROME_PATH", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]


def find_chrome():
    for p in CHROME_PATHS:
        if p and os.path.exists(p) and os.access(p, os.X_OK):
            return p
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


def main():
    ap = argparse.ArgumentParser(description="Rasterize SVG/HTML with headless Chrome.")
    ap.add_argument("source")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=640)
    ap.add_argument("--scale", type=int, default=1, choices=[1, 2, 3])
    ap.add_argument("--format", choices=["png", "webp"], default="png")
    ap.add_argument("--wait", type=int, default=400)
    a = ap.parse_args()
    src = Path(a.source).resolve()
    if not src.is_file():
        print(f"render_asset: missing source {src}", file=sys.stderr)
        return 2
    chrome = find_chrome()
    if not chrome:
        print("render_asset: Chrome/Chromium not found (set CHROME_PATH)", file=sys.stderr)
        return 2
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    png_out = out if out.suffix.lower() != ".webp" else out.with_suffix(".png")
    cmd = [
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
        "--no-first-run", "--disable-extensions", f"--force-device-scale-factor={a.scale}",
        f"--window-size={a.width},{a.height}", f"--screenshot={png_out.resolve()}",
        src.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if res.returncode != 0 or not png_out.is_file():
        print(f"render_asset: Chrome failed ({res.returncode}): {(res.stderr or '')[-400:]}", file=sys.stderr)
        return 2
    if a.format == "webp":
        converter = shutil.which("cwebp")
        if converter:
            r = subprocess.run([converter, "-quiet", str(png_out), "-o", str(out)], capture_output=True, text=True)
            if r.returncode != 0:
                print(f"render_asset: cwebp failed: {r.stderr[-300:]}", file=sys.stderr)
                return 2
        elif shutil.which("ffmpeg"):
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(png_out), "-quality", "90", str(out)], capture_output=True, text=True)
            if r.returncode != 0:
                print(f"render_asset: ffmpeg failed: {r.stderr[-300:]}", file=sys.stderr)
                return 2
        else:
            print("render_asset: cwebp/ffmpeg not installed; PNG written instead", file=sys.stderr)
            return 2
        png_out.unlink(missing_ok=True)
    print(f"render_asset: wrote {out} ({a.width * a.scale}x{a.height * a.scale})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
