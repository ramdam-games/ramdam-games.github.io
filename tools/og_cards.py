"""Render the 1200x630 link-preview images (Discord, social networks) from the real pages.

Needs the local server (python -m http.server 8765 --directory docs) and Microsoft Edge.
Run it again after a change to a page opening, then tools/build.py so the image URLs get a new stamp.
Names after the command remake only those pictures: python tools/og_cards.py en/home en/who-let-the-zoo-out
"""
import os
import subprocess
import sys
import tempfile
import time

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BASE = "http://localhost:8765/"
NAV = 58
CARDS = {
    "home": "index.html",
    "who-let-the-zoo-out": "jeux/who-let-the-zoo-out/index.html",
    "en/home": "en/index.html",
    "en/who-let-the-zoo-out": "en/games/who-let-the-zoo-out/index.html",
}
COVERS = {"floriver": os.path.expanduser("~/Desktop/Bloomstead/media/store/web_wide.jpg")}   # tools/render_shots.py of the game


def shoot(url, path):
    # a profile of its own, or an open Edge window takes the order and no picture comes
    subprocess.run([EDGE, "--headless=new", f"--user-data-dir={path}.profile", "--no-first-run", "--disable-gpu",
                    "--hide-scrollbars", "--virtual-time-budget=9000", "--window-size=1440,1000",
                    f"--screenshot={path}", url], check=True, capture_output=True)
    # Edge may answer before the picture is written
    size = -1
    for _ in range(60):
        now = os.path.getsize(path) if os.path.exists(path) else 0
        if now and now == size:
            return
        size = now
        time.sleep(.5)
    raise SystemExit(f"no picture of {url}")


def main():
    out = os.path.join(ROOT, "docs", "assets", "og")
    os.makedirs(os.path.join(out, "en"), exist_ok=True)
    wanted = sys.argv[1:] or [*CARDS, *COVERS]
    if unknown := set(wanted) - {*CARDS, *COVERS}:
        raise SystemExit(f"no such picture: {', '.join(sorted(unknown))}")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name, rel in CARDS.items():
            if name not in wanted:
                continue
            raw = os.path.join(tmp, name.replace("/", "_") + ".png")
            shoot(BASE + rel, raw)
            im = Image.open(raw).convert("RGB")
            height = round(1440 * 630 / 1200)
            top = NAV + 12 if name.endswith("home") else NAV
            card = im.crop((0, top, 1440, top + height)).resize((1200, 630), Image.LANCZOS)
            card.save(os.path.join(out, name + ".jpg"), "JPEG", quality=88, optimize=True, progressive=True)
            print(name, "ok")
    for name, src in COVERS.items():
        if name not in wanted:
            continue
        im = Image.open(src).convert("RGB")
        im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
        top = (im.height - 630) // 2
        im.crop((0, top, 1200, top + 630)).save(os.path.join(out, name + ".jpg"), "JPEG", quality=88, optimize=True, progressive=True)
        print(name, "ok (cover)")


if __name__ == "__main__":
    main()
