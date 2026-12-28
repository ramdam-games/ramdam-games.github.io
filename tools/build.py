"""Build the static Ramdam Games site from content/games.json into docs/."""
import datetime
import hashlib
import html
import json
import os
from urllib.parse import urljoin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
BASE = "https://ramdam-games.github.io/"
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
          "septembre", "octobre", "novembre", "décembre"]
FONTS = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800"
         "&family=Figtree:wght@400;500;600;700&family=Zilla+Slab:wght@500;700&display=swap")
LANGUAGES = {"fr": "Français", "en": "English"}
LOCALES = {"fr": "fr_FR", "en": "en_US"}
HOMES = {"fr": "", "en": "en/"}                       # where the home page is, in each language

e = html.escape


def asset_version(name):
    with open(os.path.join(DOCS, "assets", name), "rb") as f:
        data = f.read()
    if name.endswith((".css", ".js")):
        data = data.replace(b"\r\n", b"\n")          # git writes other line ends on Windows
    return hashlib.sha1(data).hexdigest()[:8]


def fr_date(iso):
    d = datetime.date.fromisoformat(iso)
    day = "1er" if d.day == 1 else str(d.day)
    return f"{day} {MONTHS[d.month - 1]} {d.year}"


def words(lang):
    """The words around the texts of a game. They are in French here, and in English in content/en/site.json."""
    return lambda text: text if lang == "fr" else DATA["en"]["words"][text]


def addresses(g):
    """Where the page of a game is, in each language it is written in."""
    out = {"fr": f"jeux/{g['slug']}/"}
    if g.get("en"):
        out["en"] = f"en/games/{g['slug']}/"
    return out


def home(up, lang):
    return f"{up}{HOMES[lang] or 'index.html'}"


def studio(lang):
    return DATA["studio"] if lang == "fr" else DATA["studio"] | DATA["en"]["studio"]


def preview(name, lang):
    """The picture that a link to a page shows, in the language of the page when tools/og_cards.py made one."""
    own = f"og/{lang}/{name}.jpg"
    return own if os.path.exists(os.path.join(DOCS, "assets", own)) else f"og/{name}.jpg"


def mark_svg(size=34):
    return (f'<svg class="mark" width="{size}" height="{size}" viewBox="0 0 64 64" aria-hidden="true">'
            '<path d="M32 2l6.4 9.2 10.8-3.1.6 11.2 10.5 4-6.4 9.2 6.4 9.2-10.5 4-.6 11.2-10.8-3.1L32 62l-6.4-9.2'
            '-10.8 3.1-.6-11.2-10.5-4 6.4-9.2-6.4-9.2 10.5-4 .6-11.2 10.8 3.1z" fill="var(--brand)"/>'
            '<path d="M23 44V20h10.5c5.6 0 9 3 9 7.6 0 3.3-1.8 5.6-4.8 6.6L43.5 44h-6.4l-5.1-9.2h-3.2V44z'
            'm5.8-14h4.2c2.4 0 3.7-1 3.7-2.6 0-1.7-1.3-2.6-3.7-2.6h-4.2z" fill="var(--brand-ink)"/></svg>')


def page(*, title, description, body, theme, depth, path, og_image=None, body_class="", root=False, google=True, card=None,
         lang="fr", also=None):
    up = "/" if root else "../" * depth
    base = BASE
    own = "" if root else f'\n<link rel="canonical" href="{base}{path}">'
    if also and len(also) > 1:
        for code, address in [*also.items(), ("x-default", also["en"])]:
            own += f'\n<link rel="alternate" hreflang="{code}" href="{base}{address}">'
    if card:
        own += '\n<script type="application/ld+json">' + json.dumps(card, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    og = ""
    if og_image:
        image = f"{base}assets/{og_image}?v={asset_version(og_image)}"
        og = "\n".join([
            f'<meta property="og:image" content="{image}">',
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            f'<meta property="og:image:alt" content="{e(title)}">',
            f'<meta name="twitter:image" content="{image}">',
        ])
    fonts = f"""<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
""" if google else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ramdam Games">
<meta property="og:locale" content="{LOCALES[lang]}">
<meta name="theme-color" content="{THEME_COLORS[theme]}">
<meta property="og:url" content="{base}{path}">
{og}
<meta name="twitter:card" content="summary_large_image">{own}
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
{fonts}<link rel="stylesheet" href="{up}assets/site.css?v={asset_version("site.css")}">
</head>
<body class="t-{theme} {body_class}">
{nav(up, lang, also)}
{body}
{footer(up, lang)}
<script src="{up}assets/site.js?v={asset_version("site.js")}" defer></script>
</body>
</html>
"""


THEME_COLORS = {"studio": "#ff5a36", "fourriere": "#e0603a", "floriver": "#7abbec"}


def nav(up, lang="fr", also=None):
    t = words(lang)
    journal = "Journal" if lang == "fr" else f'Journal <small>({t("en français")})</small>'
    menu = [(f"{home(up, lang)}#{t('jeux')}", t("Jeux")), (f"{up}journal.html", journal), (f"{home(up, lang)}#studio", "Studio")]
    links = "".join(f'\n      <a href="{address}">{name}</a>' for address, name in menu)
    links += "".join(f'\n      <a href="{up}{address}" lang="{code}" hreflang="{code}">{LANGUAGES[code]}</a>'
                     for code, address in (also or {}).items() if code != lang)
    return f"""<header class="nav">
  <div class="nav-in">
    <a class="brand" href="{home(up, lang)}">{mark_svg()}<span>Ramdam Games</span></a>
    <nav aria-label="{t("Navigation principale")}">{links}
    </nav>
  </div>
</header>"""


SOCIALS = (("youtube", "YouTube"), ("tiktok", "TikTok"), ("instagram", "Instagram"))


def footer(up, lang="fr"):
    t = words(lang)
    s = studio(lang)
    games = "".join(f'<a href="{up}{addresses(g)[lang]}index.html">{e(g["title"])}</a>' if lang in addresses(g)
                    else f'<a href="{up}{addresses(g)["fr"]}index.html">{e(g["title"])} ({t("en français")})</a>' for g in DATA["games"])
    socials = "".join(f'<a href="{e(s[k])}">{n}</a>' for k, n in SOCIALS)
    return f"""<footer class="foot">
  <div class="foot-in">
    <div class="foot-brand">{mark_svg(42)}<div><strong>Ramdam Games</strong><span>{e(s["tagline"])}</span></div></div>
    <div class="foot-cols">
      <div><h4>{t("Jeux")}</h4>{games}</div>
      <div><h4>{t("Suivre")}</h4><a href="{up}journal.html">{t("Journal de développement")}</a><a href="{e(s["discord"])}">Discord</a><a href="{e(s["github"])}">GitHub</a>{socials}</div>
    </div>
  </div>
  <p class="foot-note">© 2026 Ramdam Games</p>
</footer>"""


def pills(g):
    items = [e(p) for p in g["platforms"]] + [e(g["players"])]
    return "".join(f"<li>{i}</li>" for i in items)


def status(g):
    return f'<span class="status status-{g["status_kind"]}">{e(g["status"])}</span>'


def door(name, state, text, address="", play="Jouer"):
    """A place where the game can be played, with its address once it is open."""
    link = f'<p><a class="btn" href="{e(address)}">{play}</a></p>' if address else ""
    return f"""<div class="door"><h3>{e(name)}</h3><span class="status status-{'live' if address else 'soon'}">{e(state)}</span><p>{e(text)}</p>{link}</div>"""


def game_title(g, cls="title"):
    file, w, h = g["logo"]
    return f'<h1 class="{cls} title-img"><img src="{{up}}assets/img/{file}" alt="{e(g["title"])}" width="{w}" height="{h}"></h1>'


def version_name(c):
    """A version from before a game changed its name carries the old one."""
    return f'{c["name"]} {c["version"]}' if c.get("name") else c["version"]


def entry_html(g, c, up, show_game=False, most=None):
    """A version, with all its lines or the first ones of each part: the page of a game leaves the others to its journal."""
    head = ""
    if show_game:
        head = f'<a class="entry-game" href="{up}jeux/{g["slug"]}/index.html">{e(g["title"])}</a>'
    sid = f'{g["slug"]}-{c["version"].replace(" ", "-").lower()}'
    lang = f' lang="{c["lang"]}"' if c.get("lang") else ""
    parts = [f'<article class="entry t-{g["theme"]}" id="{e(sid)}" data-game="{g["slug"]}">',
             f'<header>{head}<h3>{e(version_name(c))}</h3><time datetime="{c["date"]}">{fr_date(c["date"])}</time></header>']
    for key, label in (("new", "Nouveautés"), ("improved", "Améliorations"), ("fixed", "Corrections")):
        if c.get(key):
            cls = ' class="fix"' if key == "fixed" else ""
            parts.append(f'<h4>{label}</h4><ul{cls}{lang}>' + "".join(f"<li>{e(x)}</li>" for x in c[key][:most]) + "</ul>")
            left = len(c[key]) - (most or len(c[key]))
            if left > 0:
                parts.append(f'<p class="tech"><a href="journal.html#{e(sid)}">Et {left} autre{"s" if left > 1 else ""} dans le journal</a></p>')
    if c.get("tech"):
        n = c["tech"]
        parts.append(f'<p class="tech">Et {n} changement{"s" if n > 1 else ""} technique{"s" if n > 1 else ""} qui ne se voi{"en" if n > 1 else ""}t pas en jeu.</p>')
    parts.append("</article>")
    return "".join(parts)


def all_entries():
    out = []
    for g in DATA["games"]:
        for c in g["changelog"]:
            out.append((c["date"], g, c))
    out.sort(key=lambda t: t[0], reverse=True)
    return out


def written(c):
    """A version still in the English of the commits stays in the journal, off the home page and the page of its game."""
    return c.get("lang") != "en"


def build_home(lang="fr"):
    t = words(lang)
    up = "../" * HOMES[lang].count("/")
    games = [(g if lang == "fr" else g | g[lang], f"{up}{addresses(g)[lang]}index.html") for g in DATA["games"] if lang in addresses(g)]
    panes = []
    for g, address in games:
        journal = f'<a class="btn ghost" href="jeux/{g["slug"]}/journal.html">Journal</a>' if lang == "fr" else ""
        title = game_title(g, "pane-title").replace("{up}", up).replace("<h1", "<h2").replace("</h1>", "</h2>")
        panes.append(f"""<article class="pane t-{g['theme']}" style="background-image:url('{up}assets/img/{g['card_image']}')">
      <a class="pane-link" href="{address}" aria-label="{e(g['title'])}"></a>
      <div class="pane-shade"></div>
      <div class="pane-body">
        <p class="pane-genre">{e(g['genre'])}</p>
        {title}
        <p class="pane-short">{e(g['short'])}</p>
        <div class="pane-meta">{status(g)}<ul class="pills">{pills(g)}</ul></div>
        <div class="pane-actions"><a class="btn" href="{address}">{t("Découvrir le jeu")}</a>{journal}</div>
      </div>
    </article>""")
    news = ""                                          # the journal is only in French
    if lang == "fr":
        news = f"""

<section class="wrap block">
  <div class="block-head"><h2>Dernières nouvelles</h2><a class="more" href="journal.html">Tout le journal</a></div>
  <div class="news">{''.join(news_card(g, c, up) for _, g, c in [v for v in all_entries() if written(v[2])][:4])}</div>
</section>"""
    s = studio(lang)
    about = "".join(f"<p>{e(p)}</p>" for p in s["about"])
    n_versions = sum(len(g["changelog"]) for g in DATA["games"])
    cast = f"{up}assets/img/fourriere/cast/"
    perches = "".join(
        f'<img class="perch {cls}" src="{src}" alt="" style="--d:{d}">'
        for cls, src, d in (
            ("p-girafe back", cast + "girafe.webp", ".55"),
            ("p-autruche back", cast + "autruche.webp", ".45"),
            ("p-bernard", cast + "bernard.webp", "1"),
            ("p-lama", cast + "lama.webp", ".8"),
            ("p-mascotte", f"{up}assets/img/floriver/mascotte.webp", ".7"),
            ("p-poule", cast + "poule.webp", ".9"),
            ("p-monique", cast + "monique.webp", "1.25"),
            ("p-manchot", cast + "manchot.webp", "1.1"),
        ))
    runners = [("lapin", .5), ("zebre", 1.1), ("elephant", 1.45), ("cochon", .75), ("poule", .55),
               ("chasseur-filet", 1.6, "chaser"), ("autruche", 1.5), ("lion", 1), ("mouton", .8),
               ("chasseur-fusil", 1.3, "hunter"), ("chasseur-prise", 1.55, "chaser"),
               ("camionnette", 1.1, "van")]
    parade = "".join(
        f'<img class="{r[2] if len(r) > 2 else "runner"}" src="{cast}{r[0]}.webp" alt="" style="--h:{r[1]}">'
        for r in runners) * 2
    village_items = (
        ("village/eglise", 3, 96, 1, ".25"),
        ("village/granderoue", 49, 100, 1, ".25"),
        ("village/chateaueau", 84, 82, 1, ".25"),
        ("village/commerce1", -1, 74, 2, ".4"),
        ("village/lampadaire", 15, 50, 3, ".5"),
        ("village/mairie", 21, 64, 2, ".4"),
        ("village/lilas", 42, 56, 2, ".45"),
        ("village/manege", 57, 40, 3, ".55"),
        ("village/pavillon3", 70, 56, 2, ".4"),
        ("village/cypres", 95, 66, 2, ".45"),
        ("cast/maire", 33, 34, 4, ".7"),
        ("village/mascotte", 11, 30, 4, ".7"),
        ("cast/garde", 52, 33, 4, ".7"),
        ("cast/mmepichon", 83, 30, 4, ".7"),
    )
    village = "".join(
        f'<img src="{up}assets/img/fourriere/{src}.webp" alt="" style="left:{left}%;height:{h}%;z-index:{z};--d:{d};--i:{i}">'
        for i, (src, left, h, z, d) in enumerate(village_items))
    games_links = t(" et dans ").join(f'<a href="{address}">{e(g["title"])}</a>' for g, address in games)
    socials = "".join(f'<a class="btn ghost" href="{e(s[k])}">{n}</a>' for k, n in SOCIALS)
    body = f"""<main>
<section class="ramdam" aria-label="Ramdam Games">
  <div class="ramdam-in">
    <h1 class="wordmark" aria-label="Ramdam Games">
      <span class="word" aria-hidden="true"><span>R</span><span>a</span><span>m</span><span>d</span><span>a</span><span>m</span></span>
      {perches}
      <span class="games" aria-hidden="true">games</span>
    </h1>
    <p class="ramdam-sub">{t("Studio de jeux indépendant, en France. Tout le zoo s'est échappé ici, dans")} {games_links}.</p>
    <a class="ramdam-down" href="#{t("jeux")}">{t("Voir les jeux")}</a>
    <div class="village" aria-hidden="true">{village}</div>
  </div>
  <div class="parade" aria-hidden="true"><div class="parade-track">{parade}</div></div>
</section>

<section class="home-hero" id="{t("jeux")}">
  <div class="home-head wrap">
    <h2>{t("Les jeux")}</h2>
    <p class="lead">{t("Choisis un jeu pour voir ses images, ce qu'on y fait et tout ce qui a changé depuis la dernière version.")}</p>
  </div>
  <div class="picker">
    {''.join(panes)}
  </div>
</section>{news}

<section class="wrap block studio" id="studio">
  <div class="studio-text">
    <h2>{t("Le studio")}</h2>
    {about}
    <p class="studio-links"><a class="btn" href="{e(s['discord'])}">{t("Rejoindre le Discord")}</a><a class="btn ghost" href="{e(s['github'])}">GitHub</a>{socials}</p>
  </div>
  <dl class="studio-facts">
    <div><dt>{len(DATA['games'])}</dt><dd>{t("jeux en cours")}</dd></div>
    <div><dt>{n_versions}</dt><dd>{t("versions dans le journal")}</dd></div>
    <div><dt>2026</dt><dd>{t("année de création")}</dd></div>
  </dl>
</section>
</main>"""
    write(f"{HOMES[lang]}index.html", page(title="Ramdam Games", description=s["share"], body=body, theme="studio",
                                           depth=HOMES[lang].count("/"), path=HOMES[lang], og_image=preview("home", lang),
                                           body_class="home", lang=lang, also=HOMES))


def news_card(g, c, up):
    first = (c.get("new") or c.get("improved") or c.get("fixed"))[0]
    count = len(c.get("new", [])) + len(c.get("improved", [])) + len(c.get("fixed", []))
    sid = f'{g["slug"]}-{c["version"].replace(" ", "-").lower()}'
    return f"""<a class="news-card t-{g['theme']}" href="{up}jeux/{g['slug']}/journal.html#{e(sid)}">
      <span class="news-game">{e(g['title'])}</span>
      <strong>{e(version_name(c))}</strong>
      <time datetime="{c['date']}">{fr_date(c['date'])}</time>
      <p>{e(first)}</p>
      <span class="news-count">{count} changement{'s' if count > 1 else ''}</span>
    </a>"""


def playable(g, t):
    """The version people play in the browser, a number that the workflow Journal writes at each tag."""
    path = os.path.join(ROOT, "content", "playable", g["slug"] + ".txt")
    if not g.get("play") or not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [[t("Dans le navigateur"), "Version " + f.read().strip()]]


def card(g, address, lang):
    """What the page of a game says, as search engines and assistants read it (schema.org)."""
    maker = {"@type": "Organization", "name": DATA["studio"]["name"], "url": BASE}
    out = {
        "@context": "https://schema.org",
        "@type": "VideoGame",
        "name": g["title"],
        "url": BASE + address,
        "description": " ".join([g.get("search_text", g["short"]), *g["pitch"]]),
        "image": f"{BASE}assets/{preview(g['slug'], lang)}",
        "genre": g["genre"],
        "gamePlatform": [d[0] for d in g["where"] if len(d) > 3] or g["platforms"],      # where it is out already
        "author": maker,
        "publisher": maker,
    }
    if g.get("languages"):
        out["inLanguage"] = g["languages"]
    if g.get("play"):              # it is there, free, in the browser
        out |= {
            "@type": ["VideoGame", "WebApplication"],
            "applicationCategory": "GameApplication",
            "operatingSystem": "Any",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": 0, "priceCurrency": "EUR"},
            "potentialAction": {"@type": "PlayAction", "target": urljoin(BASE + address, g["play"])},
        }
    return out


def build_game(g, lang="fr"):
    t = words(lang)
    address = addresses(g)[lang]
    up = "../" * address.count("/")
    slug = g["slug"]
    folder = g.get("shots", g["theme"])
    img = f"{up}assets/img/"
    title = game_title(g).replace("{up}", up)
    pitch = "".join(f"<p>{e(p)}</p>" for p in g["pitch"])
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in g["facts"] + playable(g, t))
    features = "".join(f"""<div class="feature">
      <figure><img src="{img}{f['image']}" alt="" loading="lazy" width="1600" height="900"></figure>
      <div><h3>{e(f['title'])}</h3><p>{e(f['text'])}</p></div>
    </div>""" for f in g["features"])

    extra = ""
    if g.get("trailer"):
        extra += f"""<section class="wrap block" id="{t("bande-annonce")}">
  <div class="block-head"><h2>{t("Bande-annonce")}</h2></div>
  <div class="trailer"><video controls preload="none" playsinline poster="{img}{g['trailer_poster']}"><source src="{e(g['trailer'])}" type="video/mp4"></video></div>
  <p class="credit">{e(g['trailer_credit'])}</p>
</section>"""
    if g.get("cast"):
        tiles = "".join(f"""<figure class="tile"><img src="{img}fourriere/cast/{k}.webp" alt="{e(n)}" loading="lazy"><figcaption><strong>{e(n)}</strong><span>{e(d)}</span></figcaption></figure>""" for k, n, d in g["cast"])
        people = "".join(f"""<figure class="person"><img src="{img}fourriere/cast/{k}.webp" alt="{e(n)}" loading="lazy"><figcaption><strong>{e(n)}</strong><span>{e(d)}</span></figcaption></figure>""" for k, n, d in g["people"])
        gear = "".join(f"""<figure class="gear-item"><img src="{img}fourriere/cast/{k}.webp" alt="" loading="lazy"><figcaption>{e(n)}</figcaption></figure>""" for k, n in g["gear"])
        extra += f"""<section class="cast-band">
  <div class="wrap block">
    <div class="block-head"><h2>{e(g['cast_title'])}</h2><p>{e(g['cast_lead'])}</p></div>
    <div class="cast">{tiles}</div>
  </div>
</section>
<section class="wrap block">
  <div class="block-head"><h2>{e(g['people_title'])}</h2></div>
  <div class="people">{people}</div>
  <div class="gear">{gear}</div>
</section>"""
        if g.get("crew"):
            crew = "".join(f"""<figure class="person"><img src="{img}fourriere/cast/{k}.webp" alt="{e(n)}" loading="lazy"><figcaption><strong>{e(n)}</strong><span>{e(d)}</span></figcaption></figure>""" for k, n, d in g["crew"])
            extra += f"""<section class="wrap block">
  <div class="block-head"><h2>{e(g['crew_title'])}</h2><p>{e(g['crew_lead'])}</p></div>
  <div class="people">{crew}</div>
</section>"""
    if g.get("worlds"):
        tiles = "".join(f"""<figure class="world"><img src="{img}{g['theme']}/ile_{k}.webp" alt="" loading="lazy" width="390" height="480"><figcaption><strong>{e(n)}</strong><span>{e(d)}</span></figcaption></figure>""" for k, n, d in g["worlds"])
        extra += f"""<section class="sky-band">
  <div class="wrap block">
    <div class="block-head"><h2>{e(g['worlds_title'])}</h2><p>{e(g['worlds_lead'])}</p></div>
    <div class="worlds">{tiles}</div>
  </div>
</section>"""
    if g.get("phones"):
        shots = "".join(f"""<figure class="phone"><img src="{img}{folder}/{k}.jpg" alt="{e(g['title'])} {t("à")} {e(n)}" loading="lazy" width="640" height="1138"><figcaption>{e(n)}</figcaption></figure>""" for k, n in g["phones"])
        extra += f"""<section class="wrap block">
  <div class="block-head"><h2>{e(g['phones_title'])}</h2><p>{e(g['phones_lead'])}</p></div>
  <div class="phones">{shots}</div>
</section>"""

    n = len(g["gallery"])
    today = t("Captures du jeu tel qu'il est aujourd'hui.")
    if lang == "fr" and folder.endswith("/en"):
        today = "Captures du jeu tel qu'il est aujourd'hui, ici en anglais."
    bigs = next((b for b in range(0, n // 2 + 1) if (n + 3 * b) % 4 == 0), 0)
    big_at = {round(i * n / bigs) for i in range(bigs)} if bigs else set()
    gallery = "".join(f"""<a class="shot{' big' if i in big_at else ''}" href="{img}{folder}/{k}.jpg" data-caption="{e(c)}"><img src="{img}{folder}/thumbs/{k}.jpg" alt="{e(c)}" loading="lazy" width="640" height="360"></a>""" for i, (k, c) in enumerate(g["gallery"]))
    where = "".join(door(*d, play=t("Jouer")) for d in g["where"])
    links = "".join(f'<a href="{e(u)}">{e(n)}</a>' for n, u in g.get("links", []))
    recent = "".join(entry_html(g, c, up, most=10) for c in [c for c in g["changelog"] if written(c) and not c.get("name")][:2])
    if g.get("play"):
        first_btn = f'<a class="btn" href="{e(g["play"])}">{t("Jouer dans le navigateur")}</a>'
    elif g.get("trailer"):
        first_btn = f'<a class="btn" href="#{t("bande-annonce")}">{t("Voir la bande-annonce")}</a>'
    else:
        first_btn = f'<a class="btn" href="#images">{t("Voir les images")}</a>'
    if lang == "fr":
        second_btn = '<a class="btn ghost" href="journal.html">Journal de développement</a>'
        news = f"""

<section class="wrap block">
  <div class="block-head"><h2>Dernières versions</h2><a class="more" href="journal.html">Tout le journal</a></div>
  <div class="entries">{recent}</div>
</section>"""
    else:                                              # the journal is only in French
        second_btn = f'<a class="btn ghost" href="{e(DATA["studio"]["discord"])}">{t("Rejoindre le Discord")}</a>'
        if g.get("play") and g.get("trailer"):
            second_btn = f'<a class="btn ghost" href="#{t("bande-annonce")}">{t("Voir la bande-annonce")}</a>'
        news = ""
    if g.get("hero_card"):
        hc = g["hero_card"]
        pops = "".join(f'<img class="pop pop-{i}" src="{img}fourriere/cast/{k}.webp" alt="">' for i, k in enumerate(hc["pops"]))
        hero_open = '<section class="game-hero hero-card">'
        hero_art = f'<figure class="hero-photo"><img class="photo" src="{img}{g["hero_image"]}" alt="{e(hc["alt"])}" width="1600" height="900">{pops}</figure>'
    else:
        hi = g["hero_island"]
        clouds = "".join(f'<img class="cloud cloud-{k}" src="{img}{g["theme"]}/nuage{k}.webp" alt="">' for k in range(3))
        hero_open = f'<section class="game-hero hero-sky">{clouds}'
        hero_art = f"""<div class="hero-island"><img class="isle" src="{img}{g['theme']}/ile.webp" alt="{e(hi['alt'])}" width="976" height="1200"><img class="friend" src="{img}{g['theme']}/mascotte.webp" alt="{e(hi['friend'])}" width="304" height="420"></div>"""
    body = f"""<main>
{hero_open}
  <div class="game-hero-in wrap">
    {hero_art}
    <p class="crumbs"><a href="{home(up, lang)}">Ramdam Games</a> <span aria-hidden="true">/</span> {e(g['title'])}</p>
    {title}
    <p class="genre">{e(g['genre'])}</p>
    <p class="lead">{e(g['short'])}</p>
    <div class="hero-actions">{first_btn}{second_btn}</div>
    <div class="pane-meta">{status(g)}<ul class="pills">{pills(g)}</ul></div>
  </div>
</section>

<section class="wrap block intro">
  <div class="intro-text">{pitch}</div>
  <dl class="facts">{facts}</dl>
</section>

<section class="wrap block features">{features}</section>
{extra}
<section class="wrap block" id="images">
  <div class="block-head"><h2>{t("Images")}</h2><p>{today}</p></div>
  <div class="gallery">{gallery}</div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>{t("Où jouer")}</h2></div>
  <div class="doors">{where}</div>
  {f'<p class="small-links">{links}</p>' if links else ''}
</section>{news}
</main>
<dialog class="lightbox" aria-label="{t("Image agrandie")}">
  <button class="lb-close" type="button" aria-label="{t("Fermer")}">×</button>
  <button class="lb-prev" type="button" aria-label="{t("Image précédente")}">‹</button>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button class="lb-next" type="button" aria-label="{t("Image suivante")}">›</button>
</dialog>"""
    write(f"{address}index.html", page(title=f"{g.get('search_title', g['title'])} | Ramdam Games",
                                       description=g.get("search_text", g["short"]), body=body,
                                       theme=g["theme"], depth=address.count("/"), path=address, og_image=preview(slug, lang),
                                       card=card(g, address, lang), lang=lang, also=addresses(g)))
    if lang != "fr":
        return

    toc = "".join(f'<a href="#{g["slug"]}-{c["version"].replace(" ", "-").lower()}"><strong>{e(version_name(c))}</strong><span>{fr_date(c["date"])}</span></a>' for c in g["changelog"])
    entries = "".join(entry_html(g, c, up) for c in g["changelog"])
    jbody = f"""<main class="wrap journal-page">
  <header class="journal-head">
    <p class="crumbs"><a href="{up}index.html">Ramdam Games</a> <span aria-hidden="true">/</span> <a href="index.html">{e(g['title'])}</a> <span aria-hidden="true">/</span> Journal</p>
    <h1>Journal de développement</h1>
    <p class="lead">Tout ce qui change dans {e(g['title'])}, version après version.</p>
  </header>
  <div class="journal">
    <nav class="toc" aria-label="Versions">{toc}</nav>
    <div class="entries">{entries}</div>
  </div>
</main>"""
    write(f"jeux/{slug}/journal.html", page(title=f"Journal de {g['title']} | Ramdam Games",
                                           description=f"Notes de version et journal de développement de {g['title']}.",
                                           body=jbody, theme=g["theme"], depth=2, path=f"jeux/{slug}/journal.html", og_image=f"og/{slug}.jpg"))


def build_journal():
    up = ""
    chips = '<button type="button" class="chip on" data-filter="all">Tous les jeux</button>' + "".join(
        f'<button type="button" class="chip t-{g["theme"]}" data-filter="{g["slug"]}">{e(g["title"])}</button>' for g in DATA["games"])
    entries = "".join(entry_html(g, c, up, show_game=True) for _, g, c in all_entries())
    body = f"""<main class="wrap journal-page">
  <header class="journal-head">
    <p class="kicker">Ramdam Games</p>
    <h1>Journal de développement</h1>
    <p class="lead">Les notes de version de tous les jeux, de la plus récente à la plus ancienne.</p>
    <div class="chips" role="group" aria-label="Filtrer par jeu">{chips}</div>
  </header>
  <div class="entries all">{entries}</div>
</main>"""
    names = " et de ".join(g["title"] for g in DATA["games"])
    write("journal.html", page(title="Journal | Ramdam Games", description=f"Notes de version de {names}.",
                               body=body, theme="studio", depth=0, path="journal.html", og_image="og/home.jpg"))


def build_404():
    """There is only one for the whole site, so it speaks both languages."""
    body = """<main class="wrap block lost">
  <h1>Page introuvable</h1>
  <p>Elle a dû s'échapper avec le reste du zoo.</p>
  <p><a class="btn" href="/index.html">Retour à l'accueil</a></p>
  <p lang="en">Page not found. It must have escaped with the rest of the zoo. <a href="/en/">Go to the home page</a></p>
</main>"""
    write("404.html", page(title="Page introuvable | Ramdam Games", description="Page introuvable.", body=body,
                           theme="studio", depth=0, path="404.html", root=True))


def build_policies():
    """The privacy policy of a game, and the licences of the free software it is made with. The game and
    the stores link to them: their addresses never change. Nothing on them comes from outside the site,
    not even the letters."""
    for g in DATA["games"]:
        t = g["title"]
        policy(g, "privacy", "Confidentialité", f"{t} | Privacy policy, politique de confidentialité",
               f"What {t} keeps, what it sends and how to erase it. Ce que le jeu garde, ce qu'il envoie et comment l'effacer.")
        policy(g, "licences", "Licences", f"{t} | Licences",
               f"Les logiciels et les polices libres dont {t} est fait, et leurs licences.")


def policy(g, name, crumb, title, description):
    source = os.path.join(ROOT, "content", name, g["slug"] + ".html")
    if os.path.exists(source):
        with open(source, encoding="utf-8") as f:
            text = f.read()
        body = f"""<main class="wrap policy">
  <p class="crumbs"><a href="../../index.html">Ramdam Games</a> <span aria-hidden="true">/</span> <a href="index.html">{e(g['title'])}</a> <span aria-hidden="true">/</span> {crumb}</p>
{text}</main>"""
        write(f"jeux/{g['slug']}/{name}.html", page(
            title=title, description=description, body=body, theme=g["theme"], depth=2,
            path=f"jeux/{g['slug']}/{name}.html", og_image=f"og/{g['slug']}.jpg", google=False))


def build_redirects():
    """The first site of Bloomstead, now Floriver, had an address of its own, and another before it."""
    pages = {"index.html": "", "privacy.html": "privacy.html", "versions.html": "journal.html", "game.html": ""}
    for old in ("bloomstead", "bloomstead-privacy"):
        for name, now in pages.items():
            target = "/jeux/floriver/" + now
            write(f"{old}/{name}", f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Floriver</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://ramdam-games.github.io{target}">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}" + location.hash);</script>
</head>
<body><p>This page moved to <a href="{target}">ramdam-games.github.io{target}</a>.</p></body>
</html>
""")


def build_moved_games():
    """A game that changed its name keeps its old address alive, anchors of journal versions included."""
    base = "https://ramdam-games.github.io"
    for g in DATA["games"]:
        image = f"{base}/assets/og/{g['slug']}.jpg?v={asset_version('og/' + g['slug'] + '.jpg')}"
        for old in g.get("former_slugs", []):
            for name, title, description in (
                    ("index.html", f"{g['title']} | Ramdam Games", g["short"]),
                    ("journal.html", f"Journal de {g['title']} | Ramdam Games",
                     f"Notes de version et journal de développement de {g['title']}.")):
                target = f"/jeux/{g['slug']}/" + ("" if name == "index.html" else name)
                write(f"jeux/{old}/{name}", f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{e(title)}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{base}{target}">
<meta http-equiv="refresh" content="0; url={target}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{base}{target}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace("{target}" + location.hash.replace("#{old}-", "#{g['slug']}-"));</script>
</head>
<body><p>Cette page a changé d'adresse. Elle se trouve maintenant ici.</p><p><a href="{target}">ramdam-games.github.io{target}</a></p></body>
</html>
""")


def build_sitemap():
    """The pages that somebody may look for, with the day of the last version they tell."""
    last = max(g["changelog"][0]["date"] for g in DATA["games"])
    pages = [*((path, last) for path in HOMES.values()), ("journal.html", last)]
    for g in DATA["games"]:
        for name in ["", "journal.html"] + ([g["play"]] if g.get("play") else []):
            pages.append((f"jeux/{g['slug']}/{name}", g["changelog"][0]["date"]))
        if g.get("en"):
            pages.append((addresses(g)["en"], g["changelog"][0]["date"]))
    urls = "".join(f"<url><loc>{BASE}{path}</loc><lastmod>{day}</lastmod></url>\n" for path, day in pages)
    write("sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}</urlset>
""")


def write(rel, text):
    path = os.path.join(DOCS, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    global DATA
    with open(os.path.join(ROOT, "content", "games.json"), encoding="utf-8") as f:
        DATA = json.load(f)
    with open(os.path.join(ROOT, "content", "en", "site.json"), encoding="utf-8") as f:
        DATA["en"] = json.load(f)
    for g in DATA["games"]:
        with open(os.path.join(ROOT, "content", "journal", g["slug"] + ".json"), encoding="utf-8") as f:
            g["changelog"] = json.load(f)
        english = os.path.join(ROOT, "content", "en", g["slug"] + ".json")
        if os.path.exists(english):
            with open(english, encoding="utf-8") as f:
                g["en"] = json.load(f)
    build_home()
    build_home("en")
    for g in DATA["games"]:
        build_game(g)
        if g.get("en"):
            build_game(g | g["en"], "en")
    build_journal()
    build_404()
    build_policies()
    build_redirects()
    build_moved_games()
    build_sitemap()
    with open(os.path.join(DOCS, "assets", "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(mark_svg(64).replace('class="mark" ', 'xmlns="http://www.w3.org/2000/svg" ')
                .replace("var(--brand-ink)", "#1b0f0b").replace("var(--brand)", "#ff5a36"))
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print("built")


DATA = {}

if __name__ == "__main__":
    main()
