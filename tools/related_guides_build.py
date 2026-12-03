"""Add a crawlable "Guides for this calculator" block to every calculator page.

For each calculator (financial/, health/, math/, other/) it finds the guides in guides/ that link to it,
ranks them by topic match (shared words in the URL), then by how often they link to it, skips guides the page already links to, and writes up to 3 of them
as plain HTML links just before </main>, between <!-- cp-guides:start --> and <!-- cp-guides:end -->.
Idempotent: re-running replaces the block (or removes it when no guide links to the calculator).

Usage: python tools/related_guides_build.py [--check]
Re-run after publishing new guides so calculators link back to them.
"""
import glob, html, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = ("financial", "health", "math", "other")
MAX = 3
START, END = "<!-- cp-guides:start -->", "<!-- cp-guides:end -->"
BLOCK_RE = re.compile(r"\n?" + re.escape(START) + r".*?" + re.escape(END), re.S)
CALC_LINK = re.compile(r'href="(?:https://www\.calculatepilot\.com)?/((?:%s)/[^"#?]+\.html)"' % "|".join(CATS))


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8", newline="").read()


STOP = {"calculator", "calculators", "html", "guides", "financial", "health", "math", "other", "and", "vs", "the", "for",
        "how", "to", "a", "of", "your", "with", "what", "is", "in", "per"}


def toks(path):
    return {t for t in re.split(r"[^a-z0-9]+", path.lower()) if t and t not in STOP}


def guide_title(s):
    m = re.search(r"<h1\b[^>]*>(.*?)</h1>", s, re.S) or re.search(r"<title>(.*?)</title>", s, re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))).strip()


def block(items):
    lis = "".join('<li style="margin:0 0 8px"><a href="/%s">%s</a></li>' % (g, html.escape(t)) for g, t in items)
    return ('%s<section class="cp-guides" aria-labelledby="cp-guides-h" style="max-width:1120px;margin:0 auto 48px;padding:0 16px">'
            '<h2 id="cp-guides-h" style="font-size:1.25rem;margin:0 0 12px">Guides for this calculator</h2>'
            '<ul style="margin:0;padding-left:20px">%s</ul>'
            '<p style="margin:12px 0 0"><a href="/guides/">Browse all guides</a></p></section>%s' % (START, lis, END))


def main(check):
    guides = sorted(p for p in glob.glob("guides/*.html", root_dir=ROOT) if not p.endswith("index.html"))
    to = defaultdict(Counter)
    titles = {}
    for g in guides:
        s = read(g)
        titles[g] = guide_title(s)
        for c in CALC_LINK.findall(s):
            to[c][g] += 1
    changed = 0
    for c in sorted(p for cat in CATS for p in glob.glob(cat + "/*.html", root_dir=ROOT)):
        orig = read(c)
        base = BLOCK_RE.sub("", orig)
        already = set(re.findall(r'href="(?:https://www\.calculatepilot\.com)?/(guides/[^"#?]+\.html)"', base))
        ctoks = toks(c)
        rank = lambda kv: (-len(ctoks & toks(kv[0])), -kv[1], kv[0])  # topical match first, then link count
        picks = [g for g, _ in sorted(to[c].items(), key=rank) if g not in already][:MAX]
        new = base
        if picks and "</main>" in base:
            i = base.rindex("</main>")
            new = base[:i] + block([(g, titles[g]) for g in picks]) + "\n" + base[i:]
        if new != orig:
            changed += 1
            if not check:
                open(os.path.join(ROOT, c), "w", encoding="utf-8", newline="").write(new)
    print(("would change" if check else "changed"), changed, "calculator pages")


if __name__ == "__main__":
    main("--check" in sys.argv)
