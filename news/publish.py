"""Checks new stories, then puts them in the feed. Nothing that breaks a rule gets published.

    python3 publish.py check  drafts/ID.json ...     only check
    python3 publish.py add    drafts/ID.json ...     check, make the image sizes, add to feed.json
    python3 publish.py wording drafts/ID.json        every sentence that needs proof, and the code for fact_review.text
    python3 publish.py fingerprint ID                the code for cover_review.file
    python3 publish.py today                         how many stories went out today
    python3 publish.py seen [URL "why not" ...]      pages already judged; with arguments, add some
    python3 publish.py due                           published stories to compare with their sources again
    python3 publish.py audited ID ...                compared and still right
    python3 publish.py problems                      open problems, how often fixing failed, and whether Jake knows
    python3 publish.py problem KEY "what"            note a problem you couldn't fix this run
    python3 publish.py solved KEY / told KEY         fixed / Jake has been told
    python3 publish.py remove ID "reason"            take a story down

A draft is one JSON file; its cover is covers-out/ID.jpg (1200x750). See NEWSROOM.md for how to write one.
"""
import datetime as dt, difflib, hashlib, json, re, sys
from pathlib import Path
import subprocess
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from PIL import Image, ImageChops, ImageFilter, ImageStat

ROOT = Path(__file__).resolve().parent
CATS = {"health", "research", "recalls", "laws", "medical", "product", "industry", "education"}
KINDS = {"news", "research", "recall", "guide"}
TAGS = {"pesticides", "preroll", "vape", "edible", "flower", "hemp", "stress", "driving", "dosing", "youth", "federal", "cbd", "potency", "labels",
        "mold", "metals", "sleep", "pain", "heart", "lungs", "cancer", "brain", "pregnancy", "medical", "concentrate", "drinks", "state-law", "taxes", "testing"}
PRODUCTS = {"preroll", "vape", "edible", "flower", "concentrate", "tincture", "topical"}
EVIDENCE = {1: "lab or animal", 2: "observational", 3: "small human trial", 4: "randomized trial", 5: "review of many trials"}
PER_DAY = 6         # ordinary stories a day at most, so quality stays high; recalls always go out
RELATED = 5         # suggested stories kept per story; the app shows 3, these first
BACKGROUND = 3      # background stories a day at most (section 1b), inside PER_DAY
KEEP = 150          # stories in feed.json; older ones stay readable by link
# never shipped: medical promises, selling, slang aimed at teens
BANNED = re.compile(r"\b(cures?|miracle|proven to (treat|heal|cure)|doctors hate|you won't believe|shocking|buy now|best deal|guaranteed|safe to drive)\b", re.I)
CAUSAL = re.compile(r"\b(causes?|prevents?|leads to|makes you)\b", re.I)


REVIEW = {"obvious": "would a reader get it at a glance, with nobody explaining what an object stands for?", "matches_story": "does what the reviewer saw fit this story, with nothing the story doesn't say?", "no_mistakes": "no overlaps, floating things, wrong sizes, cut-off words or misspellings at full size?",
          "looks_real": "would someone scrolling take it for a studio photo?", "square_ok": "does the small square version still make sense?"}
LOOKALIKE = .72     # how alike two covers may look (1 = the same picture) before the new one is turned down


def look(path):
    """A cover boiled down to its outlines, so the same scene in new colors still counts as the same picture."""
    im = Image.open(path).convert("RGB").resize((480, 300)).filter(ImageFilter.GaussianBlur(1.5))
    e = ImageChops.lighter(*[ImageChops.lighter(c.filter(ImageFilter.Kernel((3, 3), (-1, 0, 1, -2, 0, 2, -1, 0, 1), 4, 128)).point(lambda v: abs(v - 128) * 2),
                                                 c.filter(ImageFilter.Kernel((3, 3), (-1, -2, -1, 0, 0, 0, 1, 2, 1), 4, 128)).point(lambda v: abs(v - 128) * 2)) for c in im.split()[:2]])
    e = e.point(lambda v: 255 if v > 14 else 0).crop((4, 4, 476, 296)).filter(ImageFilter.GaussianBlur(5)).resize((48, 30), Image.BOX)
    g = list(e.tobytes()); m = sum(g) / len(g); v = [x - m for x in g]; n = sum(x * x for x in v) ** .5 or 1
    return [x / n for x in v]


def alike(a, b): return max(0, sum(x * y for x, y in zip(a, b)))


def fingerprint(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


# ---- facts: every sentence has to point at what the source says. Nothing is guessed, filled in or "probably".
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
GUESS = re.compile(r"\b(probably|likely|presumably|possibly|perhaps|maybe|reportedly|allegedly|rumou?red|it seems|seems to|appears to|we think|we believe|experts say|sources say|could mean|suggests?)\b", re.I)


def numbers(t):
    """Every number in a text, written as digits or words, so 'Thirty-six' and '36' count as the same."""
    t = t.lower().replace(",", ""); out = {x.rstrip(".").rstrip("0").rstrip(".") if "." in x else x.lstrip("0") or "0" for x in re.findall(r"\d+(?:\.\d+)?", t)}
    for a, b in re.findall(r"\b(" + "|".join(TENS) + r")(?:[- ](" + "|".join(ONES[1:10]) + r"))?\b", t): out.add(str(TENS[a] + (ONES.index(b) if b else 0)))
    rest = re.sub(r"\b(" + "|".join(TENS) + r")[- ]\w+", " ", t)
    return out | {str(i) for i, w in enumerate(ONES) if i > 1 and re.search(rf"\b{w}\b", rest)}


def sentences(s):
    """Everything in a story a reader could take as a fact, one sentence at a time."""
    cut = lambda t: [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\u201c])", t) if x.strip()]
    out = [s["headline"], *cut(s["dek"]), *s["short"], *cut(s["callout"])]
    for b in s["body"]: out += cut(b[1]) if b[0] == "p" else [f"{b[1]}: {b[2]}"] if b[0] == "stat" else []
    return out + [s[k] for k in ("who", "journal", "design") if s.get(k)]


def text_print(s): return hashlib.sha256("\n".join(sentences(s) + [b[1] for b in s["body"] if b[0] == "h"]).encode()).hexdigest()[:16]


def check_facts(s):
    e = []; have = {f.get("text", ""): f for f in s.get("facts", [])}; pages = {s.get("url"), *s.get("checked_against", [])}; advice = 0
    for t in sentences(s):
        f = have.get(t)
        if not f: e.append(f"no proof given for: {t[:70]}"); continue
        said = f.get("source_says", "")
        if f.get("kind") == "advice":                  # "Check your batch number": tells people what to do, claims nothing
            advice += 1
            if numbers(t): e.append(f"has a number, so it is a fact, not advice: {t[:70]}")
            continue
        if f.get("url") not in pages: e.append(f"proof must point at a page in url or checked_against: {t[:60]}")
        if words(said) < 4: e.append(f"source_says is empty or too thin for: {t[:60]}")
        miss = numbers(t) - numbers(said) - (numbers(f["math"]) if f.get("math") else set())
        if miss: e.append(f"number {', '.join(sorted(miss))} isn't in what the source says: {t[:60]}")
        g = GUESS.search(t)
        if g and g.group(0).lower() not in said.lower(): e.append(f"sounds like a guess ('{g.group(0)}') that the source doesn't make: {t[:60]}")
    if advice > 6: e.append(f"{advice} sentences marked as advice (6 at most)")
    r = s.get("fact_review", {})
    if r.get("text") != text_print(s): e.append("fact_review.text doesn't match this wording: have it fact-checked, then use `publish.py wording drafts/ID.json`")
    if r.get("all_supported") is not True or r.get("problems"): e.append(f"the fact checker found problems: {r.get('problems') or 'all_supported is not true'}")
    if len(r.get("pages_opened", [])) < 1 or not set(r.get("pages_opened", [])) <= pages: e.append("fact_review.pages_opened: the source pages the checker opened itself")
    return e


def words(t): return len(t.split())
def feed():
    p = ROOT / "feed.json"
    return json.loads(p.read_text()) if p.exists() else {"updated_at": None, "stories": []}


def check(s, cover, existing, today):
    e = []
    def need(ok, msg):
        if not ok: e.append(msg)
    for k in ("id", "cat", "kind", "date", "source", "headline", "dek", "short", "body", "callout", "tags", "products", "image_alt"):
        need(k in s, f"missing {k}")
    if e: return e
    need(re.fullmatch(r"[a-z0-9][a-z0-9-]{4,60}", s["id"]), "id: lower case words joined by -")
    need(s["cat"] in CATS, f"cat not one of {sorted(CATS)}"); need(s["kind"] in KINDS, f"kind not one of {sorted(KINDS)}")
    need(set(s["tags"]) <= TAGS and s["tags"], f"unknown or no tags: {set(s['tags']) - TAGS}"); need(set(s["products"]) <= PRODUCTS, "unknown products")
    try:
        age = (today - dt.date.fromisoformat(s["date"])).days
        need(age >= 0, "date is in the future"); need(age <= s.get("max_age_days", 45 if s["kind"] == "research" else 21), f"too old ({age} days)")
    except ValueError: e.append("date must be YYYY-MM-DD")
    if s["kind"] == "guide": need(len(s.get("checked_against", [])) >= 2, "a guide needs at least two official or expert pages in checked_against")
    else:
        u = urlsplit(s.get("url", "")); need(u.scheme == "https" and "." in u.netloc, "url: the https page the story is based on")
        need(len(s.get("checked_against", [])) >= 1, "checked_against: at least one page you opened to confirm the facts")
        if s["kind"] == "news": need(len({urlsplit(x).netloc for x in s.get("checked_against", []) + [s.get("url", "")]}) >= 2 or u.netloc.endswith((".gov", "who.int")), "news needs two different sites, or one official one")
        if s["kind"] == "recall": need(re.fullmatch(r"[A-Z]{2}", s.get("state", "")), "state: the two-letter state the recall is in (the app puts it first for people there)")
        if s["kind"] == "recall": need(".gov" in u.netloc or "state." in u.netloc or u.netloc.endswith("oklahoma.gov"), "a recall must come from the state's own page")
    need(20 <= len(s["headline"]) <= 80, f"headline is {len(s['headline'])} characters (20-80)"); need(len(s["dek"]) <= 140, f"dek is {len(s['dek'])} characters (max 140)")
    need(len(s["short"]) == 3 and all(words(x) <= 18 for x in s["short"]), "short: exactly 3 lines, 18 words each at most")
    n = 0
    for b in s["body"]:
        need(b[0] in ("p", "h", "stat") and len(b) == (3 if b[0] == "stat" else 2), f"bad block {b[0]}")
        n += words(b[-1])
        if b[0] == "p":
            need(words(b[1]) <= 55, f"paragraph too long ({words(b[1])} words): {b[1][:50]}")
            for x in re.split(r"(?<=[.!?])\s+", b[1]): need(words(x) <= 30, f"sentence too long ({words(x)} words): {x[:50]}")
        if b[0] == "stat": need(len(b[1]) <= 13, f"stat too long: {b[1]}")
    need(90 <= n <= 330, f"body is {n} words (90-330)"); need(sum(b[0] == "h" for b in s["body"]) >= 2, "needs at least two subheadings"); need(words(s["callout"]) <= 45, "callout over 45 words")
    everything = " ".join([s["headline"], s["dek"], s["callout"], *s["short"], *[b[-1] for b in s["body"]]])
    m = BANNED.search(everything); need(not m, f"not allowed: {m and m.group(0)}"); need("\u2014" not in everything, "no em dashes")
    for q in re.findall(r"\u201c([^\u201d]+)\u201d", everything): need(words(q) <= 14, "a quote is over 14 words: use your own words")
    if s["kind"] == "research":
        need(s.get("ev") in EVIDENCE and all(s.get(k) for k in ("who", "journal", "design")), f"research needs who, journal, design and ev {EVIDENCE}")
        if s.get("ev") in (1, 2): need(not CAUSAL.search(s["headline"]), "weak evidence can't have a cause-and-effect headline")
    for x in existing:
        if x["id"] == s["id"] or x["id"] in s.get("replaces", []): continue
        need(not s.get("url") or x.get("url") != s["url"], f"same page as {x['id']}")
        need(difflib.SequenceMatcher(None, x["headline"].lower(), s["headline"].lower()).ratio() < .72, f"headline too close to {x['id']}")
    e += check_facts(s)
    if s.get("correction"): need(any(x["id"] == s["id"] for x in existing), "correction is only for a story that is already out"); need(words(s["correction"]) <= 30, "correction: one short sentence")
    elif not cover.exists(): e.append(f"no cover at {cover}")
    else:
        im = Image.open(cover).convert("RGB"); need(im.size == (1200, 750), f"cover is {im.size}, not 1200x750")
        need(max(ImageStat.Stat(im).stddev) > 18, "cover looks blank"); need(sum(ImageStat.Stat(im).mean) / 3 > 35, "cover is too dark")
        me = look(cover); twin = s.get("similar_to")
        for x in existing:
            old = ROOT / x.get("image", "none")
            if x["id"] == s["id"] or not old.exists(): continue
            v = alike(me, look(old))
            if v > LOOKALIKE:
                related = x["id"] == twin and x["cat"] == s["cat"] and set(x["tags"]) & set(s["tags"])
                need(related and v < .97, f"cover looks too much like {x['id']} ({v:.2f}): make a different picture" + (", or set similar_to if the stories are nearly the same" if not twin else ""))
        for x in existing:
            need(x["id"] in (twin, s["id"]) or x.get("image_alt", "").lower() != s["image_alt"].lower(), f"same picture description as {x['id']}")
        # the slip render() writes: proof the scene passed the mistake check, at full quality, and that nobody touched the picture since
        slip = cover.with_name(cover.stem + ".check.json"); c = json.loads(slip.read_text()) if slip.exists() else {}
        need(c.get("scene") == "passed", "no passed scene check for this picture: make it with render()")
        need(c.get("file") == fingerprint(cover), "the picture isn't the one that passed the scene check")
        need(c.get("samples", 0) >= 48 and c.get("scale") == 1, "this is a test-quality picture: render it at full size, without TB_SCALE, TB_SAMPLES 56")
        g = im.convert("L").histogram(); need(sum(g[250:]) / sum(g) < .2, "cover is washed out"); need(sum(g[:8]) / sum(g) < .35, "cover has too much solid black")
        # the picture review (NEWSROOM.md, step 5): tied to this exact file, so changing the picture means reviewing it again
        r = s.get("cover_review", {}); sq = cover.with_name(cover.stem + "-sq.jpg")
        need(sq.exists() and Image.open(sq).size == (480, 480), "no square version of the cover (render() makes it)")
        need(sq.exists() and c.get("square") == fingerprint(sq), "the square version isn't the one render() made")
        need(r.get("file") == fingerprint(cover), "cover_review.file doesn't match this picture: review it, then use `publish.py fingerprint ID`")
        need(len(r.get("seen", "")) >= 40, "cover_review.seen: what the reviewer, who hadn't read the story, said the picture shows")
        for q in REVIEW: need(r.get(q) is True, f"cover_review.{q} is not a yes: {REVIEW[q]}")
    # Suggested, at the bottom of the story: picked by hand, so it is really about the same thing
    need(isinstance(s.get("importance"), int) and 1 <= s["importance"] <= 10, "importance: 1 to 10 (section 3 of NEWSROOM.md); it picks the weekly digest")
    rel = s.get("related"); need(isinstance(rel, list), "related: the ids of published stories about the same subject, closest first ([] if there are none)")
    if isinstance(rel, list): need(len(rel) <= RELATED and s["id"] not in rel and set(rel) <= {x["id"] for x in existing}, f"related: at most {RELATED} ids, all of them in feed.json")
    need(20 <= len(s["image_alt"]) <= 160, "image_alt: say what the picture shows")
    return e


def eastern(): return dt.datetime.now(ZoneInfo("America/New_York")).date()
def published_today(f): return [x for x in f["stories"] if x["kind"] != "recall" and not x.get("first_edition") and dt.datetime.fromisoformat(x["published_at"]).astimezone(ZoneInfo("America/New_York")).date() == eastern()]


def load(name): q = ROOT / f"{name}.json"; return json.loads(q.read_text()) if q.exists() else []
def save(name, d): (ROOT / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))


def op_seen(f, today, *a):
    d = [x for x in load("seen") if (today - dt.date.fromisoformat(x["on"])).days <= 21]
    for u, why in zip(a[::2], a[1::2]): d = [x for x in d if x["url"] != u] + [{"url": u, "why": why[:120], "on": str(today)}]
    save("seen", d)


def op_problem(f, today, key, what):                   # the same key again counts as another failed try
    d = load("problems"); old = next((x for x in d if x["key"] == key), {"key": key, "since": str(today), "tries": 0, "told_jake": False}); old.update(what=what[:300], tries=old["tries"] + 1)
    save("problems", [x for x in d if x["key"] != key] + [old]); print(f"{key}: try {old['tries']}." + (" Ask Jake now (last resort)." if old["tries"] >= 2 and not old["told_jake"] else ""))


def op_solved(f, today, key): save("problems", [x for x in load("problems") if x["key"] != key])
def op_told(f, today, key): save("problems", [{**x, "told_jake": True} if x["key"] == key else x for x in load("problems")])


def link(f, i, rel, first=False):
    """Suggested goes both ways: a story that names another is suggested there too."""
    for x in f["stories"]:
        if x["id"] in rel and i not in x.get("related", []): x["related"] = ([i] + x.get("related", []) if first else x.get("related", []) + [i])[:RELATED]


def op_rate(f, today, i, n):                              # change a published story's importance: rate ID 1-10
    next(x for x in f["stories"] if x["id"] == i)["importance"] = max(1, min(10, int(n)))
    f["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"); save("feed", f)


def op_relate(f, today, i, *ids):                       # set a published story's suggested list: relate ID CLOSEST NEXT ...
    known = {x["id"] for x in f["stories"]}; bad = [x for x in (i, *ids) if x not in known]
    if bad: print("not in the feed:", *bad); return
    next(x for x in f["stories"] if x["id"] == i)["related"] = [x for x in ids if x != i][:RELATED]; link(f, i, ids)
    f["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"); save("feed", f)


def page(u): return u.split("#")[0].rstrip("/").lower()


def new_recalls(f, today):
    """The recall page's list (the server checks every state once a day; status/recalls.json is its copy), minus what's been dealt with."""
    r = subprocess.run(["git", "show", "origin/main:status/recalls.json"], capture_output=True, text=True, cwd=ROOT)
    if r.returncode: return None, []
    d = json.loads(r.stdout); done = {page(x["url"]) for x in load("seen")}; out = {}
    for x in f["stories"]: done |= {page(u) for u in [x.get("url", ""), *x.get("notices", [])]}
    for x in d["recalls"]:
        if (today - dt.date.fromisoformat(x["date"])).days <= 14 and page(x["url"]) not in done: out.setdefault(page(x["url"]), x)
    return d["generated_at"], list(out.values())


def op_audited(f, today, *ids):
    for i in ids:
        q = ROOT / "stories" / f"{i}.json"
        if q.exists(): q.write_text(json.dumps({**json.loads(q.read_text()), "last_checked": str(today)}, ensure_ascii=False, indent=1))


def op_remove(f, today, i, why):
    f["stories"] = [{**x, "related": [y for y in x.get("related", []) if y != i]} for x in f["stories"] if x["id"] != i]; (ROOT / "stories" / f"{i}.json").unlink(missing_ok=True); f["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"); save("feed", f); print("took down", i, "-", why)


OPS = {"seen": op_seen, "problem": op_problem, "solved": op_solved, "told": op_told, "audited": op_audited, "remove": op_remove, "relate": op_relate, "rate": op_rate}


def main(cmd, args):
    f = feed(); today = eastern()
    if cmd == "today":
        n = len(published_today(f)); print(n, "published today,", max(0, PER_DAY - n), "left (recalls don't count)"); return 0
    if cmd == "wording":
        for a in args: s = json.loads(Path(a).read_text()); print(s["id"], text_print(s)); [print("  ", x) for x in sentences(s)]
        return 0
    if cmd == "thin":                                  # recent stories with too little to suggest: the next background stories (section 1b)
        done = sum(bool(x.get("background")) for x in published_today(f)); print(max(0, min(BACKGROUND - done, PER_DAY - len(published_today(f)))), "background stories left today")
        for x in f["stories"]:
            if len(x.get("related", [])) < 3 and (today - dt.date.fromisoformat(x["date"])).days <= 14 and not x.get("background"): print(x["id"], len(x.get("related", [])), "-", x["headline"])
        return 0
    if cmd == "recalls":
        if dt.datetime.now(ZoneInfo("America/New_York")).hour >= 10: print("recalls are done once a day, in the morning run: skip them"); return 0
        when, new = new_recalls(f, today)
        if not when: print("no recall list yet: see section 1a"); return 1
        print("recall page copied", dt.datetime.fromisoformat(when).astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %I:%M %p"), "-", len(new), "not dealt with yet")
        for x in new: print(json.dumps({k: x[k] for k in ("state", "date", "undated", "title", "company", "reason", "url")}, ensure_ascii=False))
        return 0
    if cmd == "due":                                   # stories to compare with their sources again, once a week (the server rereads open recalls every day)
        for x in f["stories"]:
            s = json.loads((ROOT / "stories" / f"{x['id']}.json").read_text()); n = (today - dt.date.fromisoformat(s.get("last_checked", "2020-01-01"))).days
            if (today - dt.date.fromisoformat(s["date"])).days <= 60 and n >= 7: print(s["id"], "-", s.get("url") or s.get("checked_against"))
        return 0
    if cmd in OPS and args or cmd == "replay":         # small changes are written down, so ship.sh can redo them on top of another run's version
        q = ROOT / "drafts" / "ops.jsonl"
        if cmd == "replay": ops = [json.loads(l) for l in q.read_text().splitlines()] if q.exists() else []
        else: ops = [[cmd, *args]]; q.parent.mkdir(exist_ok=True); q.open("a").write(json.dumps(ops[0]) + "\n")
        for c, *a in ops: OPS[c](f, today, *a)
        return 0
    if cmd in ("seen", "problems"): [print(json.dumps(x, ensure_ascii=False)) for x in load(cmd)]; return 0
    if cmd == "fingerprint":
        for a in args: print(a, fingerprint(ROOT / "covers-out" / f"{a}.jpg"))
        return 0
    if cmd not in ("check", "add"): sys.exit(__doc__)
    if True:
        bad = 0; good = []
        for a in args:
            s = json.loads(Path(a).read_text()); cover = ROOT / "covers-out" / f"{s.get('id')}.jpg"
            e = check(s, cover, f["stories"] + [g for g, _ in good], today); print(("FAIL " if e else "ok   ") + str(s.get("id"))); [print("   -", x) for x in e]
            bad += bool(e); good += [] if e else [(s, cover)]
        (ROOT / "stories").mkdir(exist_ok=True); known = {x["id"] for x in f["stories"]}; fresh = [s for s, _ in good if s["kind"] != "recall" and s["id"] not in known and not s.get("first_edition")]   # first_edition: older stories added at once, not today's news
        if len(published_today(f)) + len(fresh) > PER_DAY: print(f"FAIL over the limit of {PER_DAY} stories a day: keep the rest for tomorrow"); bad += 1
        if cmd == "check" or bad: return 1 if bad else 0
        now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        for s, cover in good:
            if s.get("correction"):
                old = json.loads((ROOT / "stories" / f"{s['id']}.json").read_text()); s["corrected_at"] = now
                for k in ("published_at", "first_edition", "cover_review", "image_alt"):
                    if k in old: s[k] = old[k]
            else:
              im = Image.open(cover).convert("RGB"); (ROOT / "img").mkdir(exist_ok=True); (ROOT / "stories").mkdir(exist_ok=True)
              im.save(ROOT / "img" / f"{s['id']}.jpg", quality=84, optimize=True, progressive=True); Image.open(cover.with_name(cover.stem + "-sq.jpg")).convert("RGB").resize((360, 360), Image.LANCZOS).save(ROOT / "img" / f"{s['id']}-sq.jpg", quality=84)
            for k in ("max_age_days", "facts"): s.pop(k, None)
            s["last_checked"] = str(eastern()); s["image"], s["thumb"] = f"img/{s['id']}.jpg", f"img/{s['id']}-sq.jpg"; s.setdefault("published_at", now)
            s["minutes"] = max(2, round((sum(words(b[-1]) for b in s["body"]) + words(" ".join(s["short"])) + words(s["callout"])) / 180))
            (ROOT / "stories" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False, indent=1))
            gone = {s["id"], *s.get("replaces", [])}
            for x in f["stories"]: x["related"] = list(dict.fromkeys(s["id"] if y in gone else y for y in x.get("related", [])))
            f["stories"] = [x for x in f["stories"] if x["id"] not in gone] + [{k: v for k, v in s.items() if k not in ("body", "callout", "short", "checked_against", "cover_review", "fact_review")}]
            link(f, s["id"], s["related"], first=bool(s.get("background")))
        f["stories"].sort(key=lambda x: (x["date"], x["published_at"]), reverse=True); f["stories"] = f["stories"][:KEEP]
    f["updated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    (ROOT / "feed.json").write_text(json.dumps(f, ensure_ascii=False, indent=1)); print(len(f["stories"]), "stories in the feed"); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:]))
