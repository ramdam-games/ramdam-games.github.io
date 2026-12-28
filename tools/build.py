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
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
FONTS = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800"
         "&family=Figtree:wght@400;500;600;700&family=Zilla+Slab:wght@500;700&display=swap")

e = html.escape


def asset_version(name):
    with open(os.path.join(DOCS, "assets", name), "rb") as f:
        data = f.read()
    if name.endswith((".css", ".js")):
        data = data.replace(b"\r\n", b"\n")          # git writes other line ends on Windows
    return hashlib.sha1(data).hexdigest()[:8]


def day(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def address(g):
    """Where the page of a game is. What was in jeux/ before and may not move is still there, see build_policies."""
    return f"games/{g['slug']}/"


def mark_svg(size=34):
    return (f'<svg class="mark" width="{size}" height="{size}" viewBox="0 0 64 64" aria-hidden="true">'
            '<path d="M32 2l6.4 9.2 10.8-3.1.6 11.2 10.5 4-6.4 9.2 6.4 9.2-10.5 4-.6 11.2-10.8-3.1L32 62l-6.4-9.2'
            '-10.8 3.1-.6-11.2-10.5-4 6.4-9.2-6.4-9.2 10.5-4 .6-11.2 10.8 3.1z" fill="var(--brand)"/>'
            '<path d="M23 44V20h10.5c5.6 0 9 3 9 7.6 0 3.3-1.8 5.6-4.8 6.6L43.5 44h-6.4l-5.1-9.2h-3.2V44z'
            'm5.8-14h4.2c2.4 0 3.7-1 3.7-2.6 0-1.7-1.3-2.6-3.7-2.6h-4.2z" fill="var(--brand-ink)"/></svg>')


def page(*, title, description, body, theme, depth, path, og_image=None, body_class="", root=False, google=True, card=None):
    up = "/" if root else "../" * depth
    base = BASE
    own = "" if root else f'\n<link rel="canonical" href="{base}{path}">'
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
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ramdam Games">
<meta property="og:locale" content="en_US">
<meta name="theme-color" content="{THEME_COLORS[theme]}">
<meta property="og:url" content="{base}{path}">
{og}
<meta name="twitter:card" content="summary_large_image">{own}
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
{fonts}<link rel="stylesheet" href="{up}assets/site.css?v={asset_version("site.css")}">
</head>
<body class="t-{theme} {body_class}">
{nav(up)}
{body}
{footer(up)}
<script src="{up}assets/site.js?v={asset_version("site.js")}" defer></script>
</body>
</html>
"""


THEME_COLORS = {"studio": "#ff5a36", "fourriere": "#e0603a", "floriver": "#7abbec"}


def nav(up):
    menu = [(f"{up}index.html#games", "Games"), (f"{up}journal.html", "Journal"), (f"{up}index.html#studio", "Studio")]
    links = "".join(f'\n      <a href="{to}">{name}</a>' for to, name in menu)
    return f"""<header class="nav">
  <div class="nav-in">
    <a class="brand" href="{up}index.html">{mark_svg()}<span>Ramdam Games</span></a>
    <nav aria-label="Main menu">{links}
    </nav>
  </div>
</header>"""


SOCIALS = (("youtube", "YouTube"), ("tiktok", "TikTok"), ("instagram", "Instagram"))


def footer(up):
    s = DATA["studio"]
    games = "".join(f'<a href="{up}{address(g)}index.html">{e(g["title"])}</a>' for g in DATA["games"])
    socials = "".join(f'<a href="{e(s[k])}">{n}</a>' for k, n in SOCIALS)
    return f"""<footer class="foot">
  <div class="foot-in">
    <div class="foot-brand">{mark_svg(42)}<div><strong>Ramdam Games</strong><span>{e(s["tagline"])}</span></div></div>
    <div class="foot-cols">
      <div><h4>Games</h4>{games}</div>
      <div><h4>Follow</h4><a href="{up}journal.html">Development journal</a><a href="{e(s["discord"])}">Discord</a><a href="{e(s["github"])}">GitHub</a>{socials}</div>
    </div>
  </div>
  <p class="foot-note">© 2026 Ramdam Games</p>
</footer>"""


def pills(g):
    items = [e(p) for p in g["platforms"]] + [e(g["players"])]
    return "".join(f"<li>{i}</li>" for i in items)


def status(g):
    return f'<span class="status status-{g["status_kind"]}">{e(g["status"])}</span>'


def door(name, state, text, link=""):
    """A place where the game can be played, with its address once it is open."""
    button = f'<p><a class="btn" href="{e(link)}">Play</a></p>' if link else ""
    return f"""<div class="door"><h3>{e(name)}</h3><span class="status status-{'live' if link else 'soon'}">{e(state)}</span><p>{e(text)}</p>{button}</div>"""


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
        head = f'<a class="entry-game" href="{up}{address(g)}index.html">{e(g["title"])}</a>'
    sid = f'{g["slug"]}-{c["version"].replace(" ", "-").lower()}'
    parts = [f'<article class="entry t-{g["theme"]}" id="{e(sid)}" data-game="{g["slug"]}">',
             f'<header>{head}<h3>{e(version_name(c))}</h3><time datetime="{c["date"]}">{day(c["date"])}</time></header>']
    for key, label in (("new", "New"), ("improved", "Improved"), ("fixed", "Fixed")):
        if c.get(key):
            cls = ' class="fix"' if key == "fixed" else ""
            parts.append(f'<h4>{label}</h4><ul{cls}>' + "".join(f"<li>{e(x)}</li>" for x in c[key][:most]) + "</ul>")
            left = len(c[key]) - (most or len(c[key]))
            if left > 0:
                parts.append(f'<p class="tech"><a href="journal.html#{e(sid)}">And {left} more in the journal</a></p>')
    if c.get("tech"):
        n = c["tech"]
        parts.append(f'<p class="tech">And {n} technical change{"s" if n > 1 else ""} you cannot see in the game.</p>')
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
    """What the robot takes from the commits waits in the journal, off the home page and the page of its game, until
    someone has written it for the players."""
    return c.get("edited")


def build_home():
    panes = []
    for g in DATA["games"]:
        link = f"{address(g)}index.html"
        title = game_title(g, "pane-title").replace("{up}", "").replace("<h1", "<h2").replace("</h1>", "</h2>")
        panes.append(f"""<article class="pane t-{g['theme']}" style="background-image:url('assets/img/{g['card_image']}')">
      <a class="pane-link" href="{link}" aria-label="{e(g['title'])}"></a>
      <div class="pane-shade"></div>
      <div class="pane-body">
        <p class="pane-genre">{e(g['genre'])}</p>
        {title}
        <p class="pane-short">{e(g['short'])}</p>
        <div class="pane-meta">{status(g)}<ul class="pills">{pills(g)}</ul></div>
        <div class="pane-actions"><a class="btn" href="{link}">See the game</a><a class="btn ghost" href="{address(g)}journal.html">Journal</a></div>
      </div>
    </article>""")
    news = "".join(news_card(g, c) for _, g, c in [v for v in all_entries() if written(v[2])][:4])
    s = DATA["studio"]
    about = "".join(f"<p>{e(p)}</p>" for p in s["about"])
    n_versions = sum(len(g["changelog"]) for g in DATA["games"])
    cast = "assets/img/fourriere/cast/"
    perches = "".join(
        f'<img class="perch {cls}" src="{src}" alt="" style="--d:{d}">'
        for cls, src, d in (
            ("p-girafe back", cast + "girafe.webp", ".55"),
            ("p-autruche back", cast + "autruche.webp", ".45"),
            ("p-bernard", cast + "bernard.webp", "1"),
            ("p-lama", cast + "lama.webp", ".8"),
            ("p-mascotte", "assets/img/floriver/mascotte.webp", ".7"),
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
        f'<img src="assets/img/fourriere/{src}.webp" alt="" style="left:{left}%;height:{h}%;z-index:{z};--d:{d};--i:{i}">'
        for i, (src, left, h, z, d) in enumerate(village_items))
    games_links = " and in ".join(f'<a href="{address(g)}index.html">{e(g["title"])}</a>' for g in DATA["games"])
    socials = "".join(f'<a class="btn ghost" href="{e(s[k])}">{n}</a>' for k, n in SOCIALS)
    body = f"""<main>
<section class="ramdam" aria-label="Ramdam Games">
  <div class="ramdam-in">
    <h1 class="wordmark" aria-label="Ramdam Games">
      <span class="word" aria-hidden="true"><span>R</span><span>a</span><span>m</span><span>d</span><span>a</span><span>m</span></span>
      {perches}
      <span class="games" aria-hidden="true">games</span>
    </h1>
    <p class="ramdam-sub">An independent game studio in France. The whole zoo is loose on this page, in {games_links}.</p>
    <a class="ramdam-down" href="#games">See the games</a>
    <div class="village" aria-hidden="true">{village}</div>
  </div>
  <div class="parade" aria-hidden="true"><div class="parade-track">{parade}</div></div>
</section>

<section class="home-hero" id="games">
  <div class="home-head wrap">
    <h2>The games</h2>
    <p class="lead">Pick a game to see what it looks like, what you do in it and what has changed since the last version.</p>
  </div>
  <div class="picker">
    {''.join(panes)}
  </div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Latest news</h2><a class="more" href="journal.html">The whole journal</a></div>
  <div class="news">{news}</div>
</section>

<section class="wrap block studio" id="studio">
  <div class="studio-text">
    <h2>The studio</h2>
    {about}
    <p class="studio-links"><a class="btn" href="{e(s['discord'])}">Join the Discord</a><a class="btn ghost" href="{e(s['github'])}">GitHub</a>{socials}</p>
  </div>
  <dl class="studio-facts">
    <div><dt>{len(DATA['games'])}</dt><dd>games in the works</dd></div>
    <div><dt>{n_versions}</dt><dd>versions in the journal</dd></div>
    <div><dt>2026</dt><dd>the year it started</dd></div>
  </dl>
</section>
</main>"""
    write("index.html", page(title="Ramdam Games", description=s["share"], body=body, theme="studio", depth=0, path="",
                             og_image="og/home.jpg", body_class="home"))


def news_card(g, c):
    first = (c.get("new") or c.get("improved") or c.get("fixed"))[0]
    count = len(c.get("new", [])) + len(c.get("improved", [])) + len(c.get("fixed", []))
    sid = f'{g["slug"]}-{c["version"].replace(" ", "-").lower()}'
    return f"""<a class="news-card t-{g['theme']}" href="{address(g)}journal.html#{e(sid)}">
      <span class="news-game">{e(g['title'])}</span>
      <strong>{e(version_name(c))}</strong>
      <time datetime="{c['date']}">{day(c['date'])}</time>
      <p>{e(first)}</p>
      <span class="news-count">{count} change{'s' if count > 1 else ''}</span>
    </a>"""


def playable(g):
    """The version people play in the browser, a number that the workflow Journal writes at each tag."""
    path = os.path.join(ROOT, "content", "playable", g["slug"] + ".txt")
    if not g.get("play") or not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [["In the browser", "Version " + f.read().strip()]]


def card(g):
    """What the page of a game says, as search engines and assistants read it (schema.org)."""
    maker = {"@type": "Organization", "name": DATA["studio"]["name"], "url": BASE}
    out = {
        "@context": "https://schema.org",
        "@type": "VideoGame",
        "name": g["title"],
        "url": BASE + address(g),
        "description": " ".join([g.get("search_text", g["short"]), *g["pitch"]]),
        "image": f"{BASE}assets/og/{g['slug']}.jpg",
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
            "potentialAction": {"@type": "PlayAction", "target": urljoin(BASE + address(g), g["play"])},
        }
    return out


def build_game(g):
    here = address(g)
    up = "../" * here.count("/")
    folder = g.get("shots", g["theme"])
    img = f"{up}assets/img/"
    title = game_title(g).replace("{up}", up)
    pitch = "".join(f"<p>{e(p)}</p>" for p in g["pitch"])
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in g["facts"] + playable(g))
    features = "".join(f"""<div class="feature">
      <figure><img src="{img}{f['image']}" alt="" loading="lazy" width="1600" height="900"></figure>
      <div><h3>{e(f['title'])}</h3><p>{e(f['text'])}</p></div>
    </div>""" for f in g["features"])

    extra = ""
    if g.get("trailer"):
        extra += f"""<section class="wrap block" id="trailer">
  <div class="block-head"><h2>Trailer</h2></div>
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
        shots = "".join(f"""<figure class="phone"><img src="{img}{folder}/{k}.jpg" alt="{e(g['title'])} at {e(n)}" loading="lazy" width="640" height="1138"><figcaption>{e(n)}</figcaption></figure>""" for k, n in g["phones"])
        extra += f"""<section class="wrap block">
  <div class="block-head"><h2>{e(g['phones_title'])}</h2><p>{e(g['phones_lead'])}</p></div>
  <div class="phones">{shots}</div>
</section>"""

    n = len(g["gallery"])
    bigs = next((b for b in range(0, n // 2 + 1) if (n + 3 * b) % 4 == 0), 0)
    big_at = {round(i * n / bigs) for i in range(bigs)} if bigs else set()
    gallery = "".join(f"""<a class="shot{' big' if i in big_at else ''}" href="{img}{folder}/{k}.jpg" data-caption="{e(c)}"><img src="{img}{folder}/thumbs/{k}.jpg" alt="{e(c)}" loading="lazy" width="640" height="360"></a>""" for i, (k, c) in enumerate(g["gallery"]))
    where = "".join(door(*d) for d in g["where"])
    links = "".join(f'<a href="{e(u)}">{e(n)}</a>' for n, u in g.get("links", []))
    recent = "".join(entry_html(g, c, up, most=10) for c in [c for c in g["changelog"] if written(c) and not c.get("name")][:2])
    if g.get("play"):
        first_btn = f'<a class="btn" href="{e(g["play"])}">Play in your browser</a>'
    elif g.get("trailer"):
        first_btn = '<a class="btn" href="#trailer">Watch the trailer</a>'
    else:
        first_btn = '<a class="btn" href="#images">See the screenshots</a>'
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
    <p class="crumbs"><a href="{up}index.html">Ramdam Games</a> <span aria-hidden="true">/</span> {e(g['title'])}</p>
    {title}
    <p class="genre">{e(g['genre'])}</p>
    <p class="lead">{e(g['short'])}</p>
    <div class="hero-actions">{first_btn}<a class="btn ghost" href="journal.html">Development journal</a></div>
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
  <div class="block-head"><h2>Screenshots</h2><p>The game as it is today.</p></div>
  <div class="gallery">{gallery}</div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Where to play</h2></div>
  <div class="doors">{where}</div>
  {f'<p class="small-links">{links}</p>' if links else ''}
</section>

<section class="wrap block">
  <div class="block-head"><h2>Latest versions</h2><a class="more" href="journal.html">The whole journal</a></div>
  <div class="entries">{recent}</div>
</section>
</main>
<dialog class="lightbox" aria-label="Enlarged picture">
  <button class="lb-close" type="button" aria-label="Close">×</button>
  <button class="lb-prev" type="button" aria-label="Previous picture">‹</button>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button class="lb-next" type="button" aria-label="Next picture">›</button>
</dialog>"""
    write(f"{here}index.html", page(title=f"{g.get('search_title', g['title'])} | Ramdam Games",
                                    description=g.get("search_text", g["short"]), body=body, theme=g["theme"],
                                    depth=here.count("/"), path=here, og_image=f"og/{g['slug']}.jpg", card=card(g)))

    toc = "".join(f'<a href="#{g["slug"]}-{c["version"].replace(" ", "-").lower()}"><strong>{e(version_name(c))}</strong><span>{day(c["date"])}</span></a>' for c in g["changelog"])
    entries = "".join(entry_html(g, c, up) for c in g["changelog"])
    jbody = f"""<main class="wrap journal-page">
  <header class="journal-head">
    <p class="crumbs"><a href="{up}index.html">Ramdam Games</a> <span aria-hidden="true">/</span> <a href="index.html">{e(g['title'])}</a> <span aria-hidden="true">/</span> Journal</p>
    <h1>Development journal</h1>
    <p class="lead">Everything that changes in {e(g['title'])}, version after version.</p>
  </header>
  <div class="journal">
    <nav class="toc" aria-label="Versions">{toc}</nav>
    <div class="entries">{entries}</div>
  </div>
</main>"""
    write(f"{here}journal.html", page(title=f"{g['title']} journal | Ramdam Games",
                                      description=f"Version notes and development journal of {g['title']}.",
                                      body=jbody, theme=g["theme"], depth=here.count("/"), path=f"{here}journal.html",
                                      og_image=f"og/{g['slug']}.jpg"))


def build_journal():
    up = ""
    chips = '<button type="button" class="chip on" data-filter="all">All games</button>' + "".join(
        f'<button type="button" class="chip t-{g["theme"]}" data-filter="{g["slug"]}">{e(g["title"])}</button>' for g in DATA["games"])
    entries = "".join(entry_html(g, c, up, show_game=True) for _, g, c in all_entries())
    body = f"""<main class="wrap journal-page">
  <header class="journal-head">
    <p class="kicker">Ramdam Games</p>
    <h1>Development journal</h1>
    <p class="lead">The notes of every version of every game, newest first.</p>
    <div class="chips" role="group" aria-label="Filter by game">{chips}</div>
  </header>
  <div class="entries all">{entries}</div>
</main>"""
    names = " and ".join(g["title"] for g in DATA["games"])
    write("journal.html", page(title="Journal | Ramdam Games", description=f"Version notes of {names}.",
                               body=body, theme="studio", depth=0, path="journal.html", og_image="og/home.jpg"))


def build_404():
    body = """<main class="wrap block lost">
  <h1>Page not found</h1>
  <p>It must have escaped with the rest of the zoo.</p>
  <p><a class="btn" href="/index.html">Back to the home page</a></p>
</main>"""
    write("404.html", page(title="Page not found | Ramdam Games", description="Page not found.", body=body,
                           theme="studio", depth=0, path="404.html", root=True))


def build_policies():
    """The privacy policy of a game, and the licences of the free software it is made with. The game and
    the stores link to them: their addresses never change, and stay in jeux/ like the web version of the
    game. Nothing on them comes from outside the site, not even the letters."""
    for g in DATA["games"]:
        t = g["title"]
        policy(g, "privacy", "Privacy", f"{t} | Privacy policy", f"What {t} keeps, what it sends and how to erase it.")
        policy(g, "licences", "Licences", f"{t} | Licences", f"The free software and typefaces {t} is made with, and their licences.")


def policy(g, name, crumb, title, description):
    source = os.path.join(ROOT, "content", name, g["slug"] + ".html")
    if os.path.exists(source):
        with open(source, encoding="utf-8") as f:
            text = f.read()
        body = f"""<main class="wrap policy">
  <p class="crumbs"><a href="../../index.html">Ramdam Games</a> <span aria-hidden="true">/</span> <a href="../../{address(g)}index.html">{e(g['title'])}</a> <span aria-hidden="true">/</span> {crumb}</p>
{text}</main>"""
        write(f"jeux/{g['slug']}/{name}.html", page(
            title=title, description=description, body=body, theme=g["theme"], depth=2,
            path=f"jeux/{g['slug']}/{name}.html", og_image=f"og/{g['slug']}.jpg", google=False))


def build_moved():
    """Every address the site had before sends to the page of today: the French copy in jeux/ and the English one
    in en/, both gone in December 2026, a game under its former name, and the first site of Bloomstead, now Floriver."""
    moved("en/index.html", "")
    for g in DATA["games"]:
        here = address(g)
        moved(f"en/{here}index.html", here, g)
        for old in (g["slug"], *g.get("former_slugs", [])):
            moved(f"jeux/{old}/index.html", here, g, old)
            moved(f"jeux/{old}/journal.html", here + "journal.html", g, old)
        if g["slug"] == "floriver":
            pages = {"index.html": here, "game.html": here, "versions.html": here + "journal.html",
                     "privacy.html": "jeux/floriver/privacy.html"}
            for old in ("bloomstead", "bloomstead-privacy"):
                for name, now in pages.items():
                    moved(f"{old}/{name}", now, g, "bloomstead")


def moved(old, now, g=None, was=""):
    """A page that only sends to another one, and to the same version of a journal. Link previews read it without going
    further, so it has the name and the picture of the game."""
    s = DATA["studio"]
    title, text, picture = (f"{g['title']} | Ramdam Games", g["short"], g["slug"]) if g else ("Ramdam Games", s["share"], "home")
    anchor = f'.replace("#{was}-", "#{g["slug"]}-")' if g and was not in ("", g["slug"]) else ""
    write(old, f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{e(title)}</title>
<link rel="canonical" href="{BASE}{now}">
<meta http-equiv="refresh" content="0; url=/{now}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(text)}">
<meta property="og:url" content="{BASE}{now}">
<meta property="og:image" content="{BASE}assets/og/{picture}.jpg?v={asset_version(f'og/{picture}.jpg')}">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace("/{now}" + location.hash{anchor});</script>
</head>
<body><p>This page has moved to <a href="/{now}">ramdam-games.github.io/{now}</a></p></body>
</html>
""")


def build_sitemap():
    """The pages that somebody may look for, with the day of the last version they tell."""
    last = max(g["changelog"][0]["date"] for g in DATA["games"])
    pages = [(BASE, last), (BASE + "journal.html", last)]
    for g in DATA["games"]:
        here = BASE + address(g)
        links = [here, here + "journal.html"] + ([urljoin(here, g["play"])] if g.get("play") else [])
        pages += [(link, g["changelog"][0]["date"]) for link in links]
    urls = "".join(f"<url><loc>{link}</loc><lastmod>{date}</lastmod></url>\n" for link, date in pages)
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
    for g in DATA["games"]:
        with open(os.path.join(ROOT, "content", "journal", g["slug"] + ".json"), encoding="utf-8") as f:
            g["changelog"] = json.load(f)
    build_home()
    for g in DATA["games"]:
        build_game(g)
    build_journal()
    build_404()
    build_policies()
    build_moved()
    build_sitemap()
    with open(os.path.join(DOCS, "assets", "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(mark_svg(64).replace('class="mark" ', 'xmlns="http://www.w3.org/2000/svg" ')
                .replace("var(--brand-ink)", "#1b0f0b").replace("var(--brand)", "#ff5a36"))
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print("built")


DATA = {}

if __name__ == "__main__":
    main()
