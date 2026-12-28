"""Copy and compress the game media used by the site into docs/assets/img.

Sources stay in the game projects; run again after new captures.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "assets", "img")
FOURRIERE = r"E:\CoopBase"
FLORIVER = os.path.join(os.path.expanduser("~"), "Desktop", "Bloomstead")
CUTOUTS = sys.argv[1] if len(sys.argv) > 1 else None

FOURRIERE_SHOTS = {
    "bernard-mairie": "Shots/c_show_1/show_boss_taunt.png",
    "mme-pichon": "Shots/faces1/face_MmePichon.png",
    "poele": "Shots/shops3/tour_shop_pan.png",
    "camionnette": "Shots/c_show_1/show_parked_side.png",
    "plage": "Shots/shops3/tour_shop_ShopBuoy.png",
    "fete": "Shots/people2/tour_people_talk_start.png",
    "lama": "Shots/c_show_1/show_animal_6.png",
    "fin": "Shots/ending1/tour_ending_2.png",
    "bave": "Shots/host/arrived_job.png",
    "lunette": "Shots/c_show_1/show_fps_aim.png",
    "fourriere": "Shots/c_show_1/show_pound.png",
    "maire": "Shots/faces1/face_Maire.png",
    "dede": "Shots/faces1/face_Dede.png",
    "hyper": "Shots/shops3/tour_shop_ShopMegaphone.png",
    "boss-charge": "Shots/boss3/tour_boss_charge.png",
    "carte": "Shots/ending1/tour_c1_map.png",
}

# the pictures of the Steam page, where the game is in English: both pages show them. Tools/film.ps1 of the game takes them
FOURRIERE_STEAM = {
    "pichon": "1_pichon",
    "gorille": "2_gorille",
    "vol": "3_vol",
    "vache": "4_vache",
    "piscine": "6_piscine",
    "hyper": "8_hyper",
    "camion": "9_camion",
    "marche": "12_marche",
    "mairie": "13_mairie",
    "nuit": "14_nuit",
}

# taken by the game: tools/render_shots.py site build/site --lang fr, then tools/site_islands.tscn,
# and tools/render_shots.py site build/site_en --lang en for the page in English
FLORIVER_SHOTS = ("titre", "prairie", "lagon", "clairiere", "jungle", "desert", "automne", "toundra", "cerisiers", "nuit", "pouvoirs",
                  "missions", "carte", "gagne", "jour")
FLORIVER_HOURS = ("h08", "h13", "h19", "h23")
FLORIVER_ISLANDS = ("prairie", "lagon", "clairiere", "jungle", "verger", "desert", "marais", "automne", "tresor", "toundra", "dunes",
                    "sakura", "geysers", "nuit", "corail", "etoiles")


def save_jpg(src, dst, width):
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "JPEG", quality=84, optimize=True, progressive=True)


def save_webp_alpha(src, dst, height, tight=False):
    im = Image.open(src).convert("RGBA")
    if tight:
        im = im.crop(im.getbbox())
    if im.height > height:
        im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=88, method=6)


def from_atlas(name, sprite):
    """A sprite of a sheet of Floriver."""
    folder = os.path.join(FLORIVER, "assets", "art")
    with open(os.path.join(folder, name + ".json"), encoding="utf-8") as f:
        x, y, w, h = json.load(f)["s"][sprite][:4]
    return Image.open(os.path.join(folder, name + ".png")).convert("RGBA").crop((x, y, x + w, y + h))


def fourriere_logo():
    """The wooden sign of the title screen, the name of the game on every page."""
    save_webp_alpha(os.path.join(FOURRIERE, "Assets", "Game", "UI", "title_logo_sign.png"), os.path.join(OUT, "fourriere", "logo.webp"), 640, tight=True)


def fourriere_steam():
    """The pictures of the page of the game, then the one of each home page."""
    out = os.path.join(OUT, "fourriere", "en")
    for name, shot in FOURRIERE_STEAM.items():
        src = os.path.join(FOURRIERE, "Store", "images", f"screenshot_{shot}.png")
        save_jpg(src, os.path.join(out, name + ".jpg"), 1600)
        save_jpg(src, os.path.join(out, "thumbs", name + ".jpg"), 640)
    for make, shot, folder in ((town_hall_card, "13_mairie", out), (square_card, "2_gorille", os.path.dirname(out))):
        make(os.path.join(FOURRIERE, "Store", "images", f"screenshot_{shot}.png")).save(
            os.path.join(folder, "accueil.jpg"), "JPEG", quality=86, optimize=True, progressive=True)


def fill_from_edges(im, box):
    """Paint over a part of a plain sky: each point follows the four edges of the box, so that no seam shows."""
    x0, y0, x1, y1 = box
    soft = im.crop((x0 - 8, y0 - 8, x1 + 9, y1 + 9)).filter(ImageFilter.GaussianBlur(2))
    at = lambda x, y: soft.getpixel((x - x0 + 8, y - y0 + 8))
    corners = at(x0, y0), at(x1, y0), at(x0, y1), at(x1, y1)
    for y in range(y0, y1 + 1):
        v = (y - y0) / (y1 - y0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / (x1 - x0)
            im.putpixel((x, y), tuple(
                round((1 - u) * l + u * r + (1 - v) * t + v * b
                      - (1 - u) * (1 - v) * tl - u * (1 - v) * tr - (1 - u) * v * bl - u * v * br)
                for l, r, t, b, tl, tr, bl, br in zip(at(x0, y), at(x1, y), at(x, y0), at(x, y1), *corners)))


def town_hall_card(src):
    """The picture of the home page in English: the gorilla on the town hall. What the game writes on the screen goes, the
    objective under the sky and the sight under the window, and the bottom gets dark under the words of the card."""
    im = Image.open(src).convert("RGB")
    fill_from_edges(im, (26, 24, 584, 204))
    im.paste(im.crop((952, 547, 970, 559)), (952, 535))
    return dark_below(im.crop((150, 0, 1550, 920)), [(0, 0), (.31, 0), (.45, .62), (.7, .86), (.84, 1), (1, 1)])


def square_card(src):
    """The picture of the home page in French: the gorilla in the square, without a word in English. The sight of the game
    is on his eye, the other eye lends its white."""
    im = Image.open(src).convert("RGB")
    white = Image.new("L", (15, 13), 0)
    ImageDraw.Draw(white).ellipse((-4, -13, 20, 11), fill=255)
    skin = im.crop((953, 549, 968, 550)).resize((15, 13))
    im.paste(Image.composite(im.crop((916, 525, 931, 538)), skin, white), (953, 534))
    return dark_below(im.crop((430, 385, 1500, 1080)), [(0, 0), (.3, 0), (.44, .6), (.64, .88), (.76, 1), (1, 1)])


def dark_below(im, stops):
    """The bottom of a picture gets dark, under the words of its card. Each stop is a height and how dark it is there."""
    shade = Image.new("L", (1, im.height))
    for y in range(im.height):
        t = y / (im.height - 1)
        k = next(i for i in range(1, len(stops)) if t <= stops[i][0])
        (t0, a), (t1, b) = stops[k - 1], stops[k]
        shade.putpixel((0, y), round(255 * (a + (b - a) * (t - t0) / (t1 - t0))))
    im.paste((18, 26, 50), mask=shade.resize(im.size))
    return im


def floriver_shots(shots, out):
    for name in FLORIVER_SHOTS:
        save_jpg(os.path.join(shots, name + ".jpg"), os.path.join(out, name + ".jpg"), 1600)
        save_jpg(os.path.join(shots, name + ".jpg"), os.path.join(out, "thumbs", name + ".jpg"), 640)
    for name in FLORIVER_HOURS:
        save_jpg(os.path.join(shots, name + ".jpg"), os.path.join(out, name + ".jpg"), 640)


def floriver():
    out = os.path.join(OUT, "floriver")
    shots = os.path.join(FLORIVER, "build", "site")
    floriver_shots(shots, out)
    floriver_shots(shots + "_en", os.path.join(out, "en"))
    for name in FLORIVER_ISLANDS:
        save_webp_alpha(os.path.join(shots, "ile_" + name + ".png"), os.path.join(out, "ile_" + name + ".webp"), 480)
    save_webp_alpha(os.path.join(shots, "ile.png"), os.path.join(out, "ile.webp"), 1200)
    save_webp_alpha(os.path.join(shots, "mascotte.png"), os.path.join(out, "mascotte.webp"), 420, tight=True)
    from_atlas("logo", "logo").save(os.path.join(out, "logo.webp"), "WEBP", quality=90, method=6)
    clouds = [from_atlas("sky", f"cloud{k}") for k in range(3)]
    for k, cloud in enumerate(clouds):
        cloud.save(os.path.join(out, f"nuage{k}.webp"), "WEBP", quality=84, method=6)
    card(Image.open(os.path.join(shots, "ile_large.png")).convert("RGBA"), clouds).save(
        os.path.join(out, "accueil.jpg"), "JPEG", quality=86, optimize=True, progressive=True)


def card(island, clouds):
    """The picture of the home page: the island in a morning sky."""
    size = 1400
    tones = [(0, (122, 187, 236)), (.42, (196, 206, 240)), (.74, (246, 214, 224)), (1, (253, 232, 212))]
    sky = Image.new("RGB", (1, size))
    for y in range(size):
        t = y / (size - 1)
        k = next(i for i in range(1, len(tones)) if t <= tones[i][0])
        (t0, a), (t1, b) = tones[k - 1], tones[k]
        sky.putpixel((0, y), tuple(round(p + (q - p) * (t - t0) / (t1 - t0)) for p, q in zip(a, b)))
    sky = sky.resize((size, size))
    for cloud, x, y, w in ((clouds[1], -120, 30, 520), (clouds[2], 1010, 300, 560), (clouds[0], -150, 560, 560)):
        c = cloud.resize((w, round(cloud.height * w / cloud.width)), Image.LANCZOS)
        sky.paste(c, (x, y), c)
    i = island.resize((980, round(island.height * 980 / island.width)), Image.LANCZOS)
    sky.paste(i, ((size - i.width) // 2, 12), i)
    return sky


def main():
    for name, rel in FOURRIERE_SHOTS.items():
        src = os.path.join(FOURRIERE, rel)
        save_jpg(src, os.path.join(OUT, "fourriere", name + ".jpg"), 1600)
        save_jpg(src, os.path.join(OUT, "fourriere", "thumbs", name + ".jpg"), 640)
    fourriere_logo()
    fourriere_steam()
    floriver()
    if CUTOUTS:
        for f in os.listdir(CUTOUTS):
            if f.endswith(".png"):
                save_webp_alpha(os.path.join(CUTOUTS, f), os.path.join(OUT, "fourriere", "cast", f[:-4] + ".webp"), 480)
    total = 0
    for dirpath, _, files in os.walk(OUT):
        total += sum(os.path.getsize(os.path.join(dirpath, f)) for f in files)
    print(f"media: {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
