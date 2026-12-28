"""Fill content/journal/<game>.json from each game's git history.

Versions come from tags (mode "tags") or from commit days (mode "days").
feat -> New, fix -> Fixed, perf/style/ui/ux -> Improved, everything else is
counted as technical work, and so are the lines that speak of the workshop
(secrets, files, names in the code) or come from it (tests, films, tools).
Lines about the story are left out, so that the journal never tells the end.
A version marked "edited" was rewritten by hand and is never touched again;
history older than the newest edited version is left as it is. A game that is
played on the site has its number in content/playable: a tag above it is not
out yet, and waits.

Usage: python tools/sync_journal.py [--checkout slug=path ...]
"""
import argparse
import datetime
import fnmatch
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
SUBJECT = re.compile(r"^(?P<type>[a-z]+)(\((?P<scope>[^)]*)\))?!?:\s*(?P<text>.+)$", re.I)
INSIDE = {"bot", "ci", "director", "film", "release", "store", "test", "tests", "tools", "trailer"}
STORY = {"end", "story"}
WORKSHOP = re.compile(
    r"(?i)(password|passwd|token|secret|credential|keystore|certificat|autoplay|\b(bot|workflow|github|gradle|sdk|ci)\b"
    r"|\b[a-z]:[\\/]|\b[\w-]+\.(gd|cs|py|json|md|yml|cfg|txt|html|png|pem|exe|zip|wasm|aab|apk)\b)")
CODE_NAME = re.compile(r"\b(?:[A-Z][a-z0-9]+){2,}\b|\b_?[a-z0-9]+(?:_[a-z0-9]+)+\b")
BUCKET = {"feat": "new", "fix": "fixed", "perf": "improved", "style": "improved", "ui": "improved", "ux": "improved"}


def git(path, *args):
    out = subprocess.run(["git", "-C", path, *args], check=True, capture_output=True, text=True, encoding="utf-8")
    return out.stdout


def clean(text):
    text = text.strip().replace(" — ", ", ").replace("—", ",").replace(" – ", ", ")
    text = text.rstrip(".")
    return text[:1].upper() + text[1:] + "."


def commits(path, rev_range):
    raw = git(path, "log", "--no-merges", "--format=%H%x1f%cd%x1f%s", "--date=short", rev_range)
    out = []
    for line in raw.splitlines():
        sha, day, subject = line.split("\x1f", 2)
        out.append((sha, day, subject))
    return out


def classify(items):
    entry = {"new": [], "improved": [], "fixed": [], "tech": 0}
    seen = set()
    for _, _, subject in reversed(items):
        m = SUBJECT.match(subject)
        kind = BUCKET.get(m.group("type").lower()) if m else None
        scope = (m["scope"] or "").lower() if m else ""
        if scope in STORY:
            continue
        if not kind or scope in INSIDE or subject.lower().startswith("revert"):
            entry["tech"] += 1
            continue
        text = clean(m.group("text"))
        if WORKSHOP.search(text) or CODE_NAME.search(text):
            entry["tech"] += 1
            continue
        if text.lower() in seen:
            continue
        seen.add(text.lower())
        entry[kind].append(text)
    return entry


def by_tags(path, pattern):
    raw = git(path, "for-each-ref", "--sort=creatordate", "--format=%(refname:short)%1f%(creatordate:short)", "refs/tags")
    tags = [t.split("\x1f") for t in raw.splitlines() if fnmatch.fnmatch(t.split("\x1f")[0], pattern)]
    versions, prev = [], None
    for name, day in tags:
        rng = f"{prev}..{name}" if prev else name
        items = commits(path, rng)
        prev = name
        versions.append({"version": name.lstrip("v"), "date": day, **classify(items)})
    return versions


def by_days(path):
    days = {}
    for item in commits(path, "HEAD"):
        days.setdefault(item[1], []).append(item)
    versions = []
    for day in sorted(days):
        d = datetime.date.fromisoformat(day)
        label = f"Build of {d.day} {MONTHS[d.month - 1]}"
        versions.append({"version": label, "date": day, **classify(days[day])})
    return versions


def number(version):
    return [int(n) for n in re.findall(r"\d+", version)]


def order(v):
    return v["date"], number(v["version"])      # two may come the same day, and 2.3.10 after 2.3.9


def out(slug, versions):
    playable = os.path.join(ROOT, "content", "playable", slug + ".txt")
    if not os.path.exists(playable):
        return versions
    with open(playable, encoding="utf-8") as f:
        last = number(f.read())
    return [v for v in versions if number(v["version"]) <= last]


def merge(existing, fresh):
    edited = [v for v in existing if v.get("edited")]
    newest = max(map(order, edited), default=("", []))
    keep = {v["version"]: v for v in existing}
    for v in fresh:
        old = keep.get(v["version"])
        if old and old.get("edited"):
            continue
        if not old and order(v) <= newest:
            continue
        if not (v["new"] or v["improved"] or v["fixed"]):
            continue
        keep[v["version"]] = v
    return sorted(keep.values(), key=order, reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout", action="append", default=[], help="slug=path of a clone of the game repository")
    args = ap.parse_args()
    checkouts = dict(c.split("=", 1) for c in args.checkout)
    with open(os.path.join(ROOT, "content", "games.json"), encoding="utf-8") as f:
        games = json.load(f)["games"]
    for g in games:
        src = g["source"]
        path = checkouts.get(g["slug"]) or os.path.expanduser(src["local"])
        if not os.path.exists(path):
            print(f"{g['slug']}: no checkout at {path}, skipped")
            continue
        fresh = out(g["slug"], by_tags(path, src.get("tag_glob", "v*"))) if src["mode"] == "tags" else by_days(path)
        jpath = os.path.join(ROOT, "content", "journal", g["slug"] + ".json")
        with open(jpath, encoding="utf-8") as f:
            existing = json.load(f)
        merged = merge(existing, fresh)
        added = [v["version"] for v in merged if not v.get("edited")]
        with open(jpath, "w", encoding="utf-8", newline="\n") as f:
            json.dump(merged, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"{g['slug']}: {len(merged)} versions, automatic: {', '.join(added) or 'none'}")


if __name__ == "__main__":
    main()
