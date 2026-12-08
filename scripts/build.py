"""Draws the SVG cards in img/ from live GitHub numbers. Run nightly by .github/workflows/cards.yml.

Fonts are embedded (subset Inter and JetBrains Mono in scripts/fonts), and every line of text is
measured with the same fonts' glyph widths, so cards render identically on every OS and the build
fails instead of shipping text that overflows its box.
"""
import base64
import hashlib
import datetime as dt
import json
import os
import pathlib
import re
import urllib.request
from xml.sax.saxutils import escape

LOGIN = "CompleteGlory"
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "img"
README = HERE.parent / "README.md"
# GitHub's image redirect drops query strings and its CDN caches by path,
# so each card is named after a hash of its content: a changed card gets a new URL.
NAMES = {}
METRICS = json.loads((HERE / "fonts" / "metrics.json").read_text())

BG, SURFACE, BORDER = "#ffffff", "#f4f4f5", "#e4e4e7"
TEXT, MUTED, FAINT = "#09090b", "#52525b", "#71717a"
ACCENT = "#2563eb"
HEAT = ["#f0f1f3", "#c7d7fb", "#8fb0f6", "#5585ef", ACCENT]
W = 900

FAMILY = {"400": "I4", "500": "I5", "600": "I6", "700": "I7", "mono": "M4"}
FILES = {"400": "Inter-400", "500": "Inter-500", "600": "Inter-600", "700": "Inter-700", "mono": "JetBrainsMono-400"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    pullRequests { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) { totalCount }
  }
}
"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]["user"]


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode((HERE / path).read_bytes()).decode()


def width(text, weight, size, spacing=0.0):
    m = METRICS[FILES[weight]]
    return sum(m.get(c, 0.62) for c in text) * size + spacing * max(len(text) - 1, 0)


def wrap(text, weight, size, max_w, spacing=0.0):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if width(trial, weight, size, spacing) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


class Card:
    def __init__(self, name, w, h, title):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.weights, self.body, self.defs = set(), [], []

    def text(self, x, y, s, weight, size, fill, max_x, anchor="start", spacing=0.0):
        tw = width(s, weight, size, spacing)
        left = x - tw if anchor == "end" else x - tw / 2 if anchor == "middle" else x
        if left + tw > max_x + 0.5 or left < -0.5:
            raise SystemExit(f"{self.name}: text overflows its box: {s!r} ({left:.0f}..{left + tw:.0f} > {max_x})")
        self.weights.add(weight)
        ls = f' letter-spacing="{spacing}"' if spacing else ""
        self.body.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAMILY[weight]},Inter,sans-serif" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{escape(s)}</text>'
        )
        return tw

    def raw(self, s):
        self.body.append(s)

    def save(self):
        faces = "".join(
            f"@font-face{{font-family:{FAMILY[w]};src:url({b64('fonts/' + FILES[w] + '.woff2', 'font/woff2')}) format('woff2')}}"
            for w in sorted(self.weights)
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{self.w}" '
            f'height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title)}">'
            f"<title>{escape(self.title)}</title><defs><style>{faces}</style>{''.join(self.defs)}</defs>"
            + "".join(self.body)
            + "</svg>"
        )
        stem = self.name.removesuffix(".svg")
        name = f"{stem}-{hashlib.sha1(svg.encode()).hexdigest()[:8]}.svg"
        (OUT / name).write_text(svg, encoding="utf-8")
        NAMES[stem] = name


def frame(c, fill=BG, radius=16):
    c.raw(f'<rect x="0.5" y="0.5" width="{c.w - 1}" height="{c.h - 1}" rx="{radius}" fill="{fill}" stroke="{BORDER}"/>')


def arrow(x, y, color):
    return (
        f'<path d="M{x} {y}h10M{x + 6} {y - 4}l4 4-4 4" fill="none" stroke="{color}" '
        f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def hero():
    h = 196
    c = Card("hero.svg", W, h, "Magd Kamal, mobile engineer in Cairo. I build mobile apps people actually use.")
    frame(c)
    right = W - 44
    c.text(44, 58, "MAGD KAMAL / MOBILE ENGINEER / CAIRO", "mono", 12, MUTED, right - 200, spacing=1.2)
    status = "Open to mobile roles"
    sw = width(status, "500", 14)
    c.text(right, 59, status, "500", 14, TEXT, right, anchor="end")
    c.raw(f'<circle cx="{right - sw - 12:.1f}" cy="54" r="4" fill="#16a34a"/>')
    first = "I build mobile apps "
    fw = c.text(44, 116, first, "700", 44, TEXT, right, spacing=-1.2)
    c.text(44 + fw, 116, "people actually use.", "700", 44, MUTED, right, spacing=-1.2)
    c.text(44, 156, "Flutter and native iOS (SwiftUI, UIKit). Riff and Stoop are live on the App Store.", "400", 16, MUTED, right)
    c.save()


ICONS = {
    "globe": '<circle cx="8" cy="8" r="6.5"/><path d="M1.5 8h13M8 1.5c2 2 2.8 4.2 2.8 6.5S10 12.5 8 14.5C6 12.5 5.2 10.3 5.2 8S6 3.5 8 1.5Z"/>',
    "doc": '<path d="M4 1.5h5.5L13 5v9.5H4Z"/><path d="M9.5 1.5V5H13M6.5 8.5h4M6.5 11h4"/>',
    "in": '<rect x="1.5" y="1.5" width="13" height="13" rx="2.5"/><path d="M5 7v4.5M5 4.6v.1M8 11.5V7m0 2.2c0-1.4.9-2.2 2-2.2s1.8.8 1.8 2.2v2.3"/>',
    "mail": '<rect x="1.5" y="3" width="13" height="10" rx="2"/><path d="m2 4 6 5 6-5"/>',
}


def button(name, label, icon, primary=False):
    h, pad, gap = 40, 16, 8
    tw = width(label, "500", 14)
    w = round(pad + 16 + gap + tw + pad)
    c = Card(name, w, h, label)
    fill, fg, stroke = (ACCENT, "#ffffff", ACCENT) if primary else (SURFACE, TEXT, BORDER)
    c.raw(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{fill}" stroke="{stroke}"/>')
    c.raw(
        f'<g transform="translate({pad},12)" fill="none" stroke="{fg}" stroke-width="1.4" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>'
    )
    c.text(pad + 16 + gap, 25, label, "500", 14, fg, w - pad + 1)
    c.save()


def stats(u):
    items = [
        (f"{u['contributionsCollection']['contributionCalendar']['totalContributions']:,}", "Contributions this year"),
        (f"{u['pullRequests']['totalCount']:,}", "Pull requests opened"),
        (f"{u['repositories']['totalCount']}", "Public repositories"),
        ("2", "Apps on the App Store"),
    ]
    c = Card("stats.svg", W, 140, "GitHub numbers: " + ", ".join(f"{n} {l.lower()}" for n, l in items))
    frame(c)
    col = W / len(items)
    for i, (num, label) in enumerate(items):
        x0 = col * i
        if i:
            c.raw(f'<line x1="{x0}" y1="28" x2="{x0}" y2="112" stroke="{BORDER}"/>')
        c.text(x0 + 28, 68, num, "600", 36, ACCENT if i == 3 else TEXT, x0 + col - 20, spacing=-1)
        y = 94
        for line in wrap(label.upper(), "mono", 10.5, col - 52, 0.6):
            c.text(x0 + 28, y, line, "mono", 10.5, MUTED, x0 + col - 20, spacing=0.6)
            y += 15
    c.save()


def app_card(name, title, label, tagline, cta, shot):
    w, h = 440, 220
    c = Card(name, w, h, f"{title}: {tagline} {cta}.")
    c.defs.append(f'<clipPath id="card"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16"/></clipPath>')
    c.defs.append('<clipPath id="scr"><rect x="290" y="34" width="122" height="265" rx="14"/></clipPath>')
    c.raw(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{BG}"/>')
    img = b64(f"shots/{shot}", "image/jpeg")
    c.raw(
        '<g clip-path="url(#card)">'
        f'<rect x="284" y="28" width="134" height="280" rx="20" fill="#000" stroke="{BORDER}"/>'
        f'<image x="290" y="34" width="122" height="265" preserveAspectRatio="xMidYMin slice" clip-path="url(#scr)" href="{img}" xlink:href="{img}"/>'
        "</g>"
    )
    c.raw(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{BORDER}"/>')
    text_max = 262
    c.text(28, 48, label, "mono", 10.5, ACCENT, text_max, spacing=0.6)
    c.text(28, 88, title, "700", 28, TEXT, text_max, spacing=-0.6)
    y = 116
    for line in wrap(tagline, "400", 14, text_max - 28):
        c.text(28, y, line, "400", 14, MUTED, text_max)
        y += 21
    tw = c.text(28, 188, cta, "500", 14, TEXT, text_max - 18)
    c.raw(arrow(28 + tw + 8, 183.5, TEXT))
    c.save()


def apps():
    app_card("app-riff.svg", "Riff", "LIVE / iOS + ANDROID", "Social app for musicians. Flutter, BLoC, real-time chat.", "App Store and Google Play", "riff.jpg")
    app_card("app-stoop.svg", "Stoop", "LIVE / iOS", "Friends and favourite places on one map. SwiftUI and MapKit.", "Download on the App Store", "stoop.jpg")


def days(u):
    return [
        (dt.date.fromisoformat(d["date"]), d["contributionCount"])
        for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]


def heatmap(u):
    all_days = days(u)
    cutoff = all_days[-1][0] - dt.timedelta(weeks=26)
    ds = [d for d in all_days if d[0] > cutoff]
    while ds and ds[0][0].weekday() != 6:
        ds.pop(0)
    weeks = (len(ds) + 6) // 7
    x0, y0, gap = 76, 84, 5
    cell = (W - 32 - x0 - gap * (weeks - 1)) / weeks
    h = round(y0 + 7 * (cell + gap) + 44)
    total = sum(n for _, n in ds)
    peak = max([n for _, n in ds] + [1])
    c = Card("heatmap.svg", W, h, f"{total} contributions in the last 6 months, per day")
    frame(c)
    c.text(32, 46, "Contributions per day", "600", 16, TEXT, 500)
    c.text(W - 32, 46, f"{total:,} IN THE LAST 6 MONTHS", "mono", 10.5, MUTED, W - 32, anchor="end", spacing=0.6)

    def level(n):
        return 0 if n == 0 else min(4, 1 + int(3 * n / peak))

    for i, lbl in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        c.text(32, y0 + i * (cell + gap) + cell / 2 + 4, lbl, "mono", 10, FAINT, x0 - 8, spacing=0.6)
    last_month = None
    for idx, (d, n) in enumerate(ds):
        wk, wd = idx // 7, (d.weekday() + 1) % 7
        x, y = x0 + wk * (cell + gap), y0 + wd * (cell + gap)
        c.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="4" fill="{HEAT[level(n)]}"><title>{d.isoformat()}: {n}</title></rect>')
        if n:
            lv = level(n)
            c.text(x + cell / 2, y + cell / 2 + 3.5, str(n), "mono", 9.5, "#ffffff" if lv >= 3 else TEXT, x + cell, anchor="middle")
        if wd == 0 and d.month != last_month:
            last_month = d.month
            c.text(x, y0 - 12, d.strftime("%b").upper(), "mono", 10, FAINT, W - 32, spacing=0.6)
    lx = W - 32 - (5 * 16 - 4) - width("LESS", "mono", 10, 0.6) - width("MORE", "mono", 10, 0.6) - 20
    c.text(lx, h - 22, "LESS", "mono", 10, FAINT, W, spacing=0.6)
    sx = lx + width("LESS", "mono", 10, 0.6) + 10
    for i, col in enumerate(HEAT):
        c.raw(f'<rect x="{sx + i * 16:.1f}" y="{h - 32}" width="12" height="12" rx="3" fill="{col}"/>')
    c.text(sx + 5 * 16 + 6, h - 22, "MORE", "mono", 10, FAINT, W - 31, spacing=0.6)
    c.save()


def months(u):
    ds = days(u)
    end = ds[-1][0]
    keys, y, m = [], end.year, end.month
    for _ in range(12):
        keys.append((y, m))
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    keys.reverse()
    totals = dict.fromkeys(keys, 0)
    for d, n in ds:
        if (d.year, d.month) in totals:
            totals[(d.year, d.month)] += n
    h, top, base = 250, 84, 198
    peak = max(list(totals.values()) + [1])
    c = Card("months.svg", W, h, "Contributions per month, last 12 months")
    frame(c)
    c.text(32, 46, "Contributions per month", "600", 16, TEXT, 500)
    c.text(W - 32, 46, "LAST 12 MONTHS", "mono", 10.5, MUTED, W - 32, anchor="end", spacing=0.6)
    slot = (W - 64) / 12
    bw = slot - 22
    for i, k in enumerate(keys):
        v = totals[k]
        bh = max(3, (base - top) * v / peak)
        x = 32 + i * slot + 11
        c.raw(f'<rect x="{x:.1f}" y="{base - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{ACCENT if v == peak else "#d4d4d8"}"/>')
        cx = x + bw / 2
        c.text(cx, base - bh - 8, str(v), "mono", 10.5, TEXT if v == peak else MUTED, W, anchor="middle")
        c.text(cx, base + 24, dt.date(k[0], k[1], 1).strftime("%b").upper(), "mono", 10, FAINT, W, anchor="middle", spacing=0.6)
    c.save()


def terminal():
    lines = [
        ("$ ", "whoami", TEXT),
        ("", "Magd Kamal, mobile engineer in Cairo", MUTED),
        ("$ ", "cat now.txt", TEXT),
        ("- ", "Building Madar's point-of-sale and kitchen apps in Flutter", MUTED),
        ("- ", "Shipping Stoop updates in SwiftUI and MapKit", MUTED),
        ("- ", "Learning programmatic UIKit with Matchday Oracle", MUTED),
        ("$ ", "ls ~/stack", TEXT),
        ("", "flutter  dart  swift  swiftui  uikit  mapkit  firebase  fastlane", ACCENT),
    ]
    lh, y0 = 26, 84
    h = y0 + len(lines) * lh + 18
    c = Card("terminal.svg", W, h, "whoami: Magd Kamal, mobile engineer in Cairo. Now building Madar's Flutter apps and shipping Stoop.")
    frame(c)
    c.raw(f'<line x1="0" y1="44" x2="{W}" y2="44" stroke="{BORDER}"/>')
    for i in range(3):
        c.raw(f'<circle cx="{28 + i * 18}" cy="22" r="5" fill="#d4d4d8"/>')
    c.text(W / 2, 27, "magd@cairo: ~", "mono", 12, FAINT, W, anchor="middle")
    for i, (pre, txt, color) in enumerate(lines):
        y = y0 + i * lh
        x = 32
        if pre:
            x += c.text(x, y, pre, "mono", 14, ACCENT if pre.strip() == "$" else FAINT, W - 32)
        c.text(x, y, txt, "mono", 14, color, W - 32)
    c.save()


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    u = fetch()
    hero()
    button("btn-site.svg", "completeglory.github.io", "globe", primary=True)
    button("btn-resume.svg", "Resume", "doc")
    button("btn-linkedin.svg", "LinkedIn", "in")
    button("btn-email.svg", "Email", "mail")
    stats(u)
    apps()
    heatmap(u)
    months(u)
    terminal()
    readme = README.read_text(encoding="utf-8")
    for stem, name in NAMES.items():
        readme, n = re.subn(rf'img/{stem}(?:-[0-9a-f]{{8}})?\.svg(?:\?[^"]*)?', f"img/{name}", readme)
        if not n:
            raise SystemExit(f"README.md has no reference to {stem}.svg")
    README.write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    main()
