"""Draws the SVG cards in img/ from live GitHub numbers. Run nightly by .github/workflows/cards.yml."""
import base64
import datetime as dt
import json
import os
import pathlib
import urllib.request
from xml.sax.saxutils import escape

LOGIN = "CompleteGlory"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "img"
HERE = pathlib.Path(__file__).resolve().parent

NAVY, DARK, ORANGE, ORANGE_D = "#1f2333", "#15171f", "#ef9b4e", "#d9741c"
CREAM, SOFT, BORDER, MUTED, SOFT_TXT = "#fdfbf8", "#f6f3ee", "#eae7e1", "#767b8d", "#4a4f63"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
W = 900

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
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]["user"]


def b64(name, mime):
    return f"data:{mime};base64," + base64.b64encode((HERE / name).read_bytes()).decode()


def svg(w, h, body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">'
        f"<defs>{defs}</defs>{body}</svg>"
    )


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


def hero():
    h = 320
    defs = f"""
    <radialGradient id="glow" cx="0.85" cy="0.1" r="0.6"><stop offset="0" stop-color="{ORANGE}" stop-opacity="0.35"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>
    <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ORANGE}"/><stop offset="0.6" stop-color="{ORANGE_D}"/><stop offset="1" stop-color="#3a3f55"/></linearGradient>
    <clipPath id="face"><circle cx="735" cy="160" r="104"/></clipPath>"""
    body = f"""
    <rect width="{W}" height="{h}" rx="24" fill="{DARK}"/>
    <rect width="{W}" height="{h}" rx="24" fill="url(#glow)"/>
    <rect x="48" y="52" width="268" height="30" rx="15" fill="#ffffff" fill-opacity="0.07" stroke="#ffffff" stroke-opacity="0.12"/>
    <circle cx="66" cy="67" r="4.5" fill="#2fb36d"/>
    <text x="80" y="72" font-size="13" font-weight="600" fill="#c8cbda">Mobile engineer in Cairo · open to roles</text>
    <text x="48" y="140" font-size="46" font-weight="800" fill="#ffffff" letter-spacing="-1">Hi, I'm Magd.</text>
    <text x="48" y="192" font-size="30" font-weight="700" fill="#ffffff" letter-spacing="-0.5">I build <tspan fill="{ORANGE}">mobile apps</tspan> people use.</text>
    <text x="48" y="236" font-size="16" fill="#9398a8">Flutter and native iOS (SwiftUI, UIKit).</text>
    <text x="48" y="260" font-size="16" fill="#9398a8">Riff and Stoop are live on the App Store.</text>
    <circle cx="735" cy="160" r="116" fill="none" stroke="url(#ring)" stroke-width="7"/>
    <circle cx="735" cy="160" r="106" fill="#ffffff"/>
    <image x="631" y="56" width="208" height="208" clip-path="url(#face)" href="{b64('headshot.jpg', 'image/jpeg')}" xlink:href="{b64('headshot.jpg', 'image/jpeg')}"/>"""
    write("hero.svg", svg(W, h, body, defs))


def button(name, label, fill, fg, stroke=None, icon=""):
    h, pad = 40, 20
    tw = int(len(label) * 7.7)
    iw = 22 if icon else 0
    w = tw + 2 * pad + iw
    s = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
    body = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="19" fill="{fill}"{s}/>'
    if icon:
        body += f'<g transform="translate({pad},{h / 2 - 8})" fill="{fg}">{icon}</g>'
    body += f'<text x="{pad + iw}" y="25.5" font-size="14" font-weight="700" fill="{fg}">{escape(label)}</text>'
    write(name, svg(w, h, body))


ICON_GLOBE = '<path d="M8 0a8 8 0 1 0 0 16A8 8 0 0 0 8 0Zm5.9 7h-2.6a12 12 0 0 0-1-4.9A6 6 0 0 1 13.9 7ZM8 2c.7.9 1.4 2.7 1.5 5h-3C6.6 4.7 7.3 2.9 8 2ZM5.7 2.1a12 12 0 0 0-1 4.9H2.1a6 6 0 0 1 3.6-4.9ZM2.1 9h2.6a12 12 0 0 0 1 4.9A6 6 0 0 1 2.1 9ZM8 14c-.7-.9-1.4-2.7-1.5-5h3c-.1 2.3-.8 4.1-1.5 5Zm2.3-.1a12 12 0 0 0 1-4.9h2.6a6 6 0 0 1-3.6 4.9Z"/>'
ICON_DOC = '<path d="M3 1.5A1.5 1.5 0 0 1 4.5 0h5L14 4.5v10A1.5 1.5 0 0 1 12.5 16h-8A1.5 1.5 0 0 1 3 14.5Zm6 .5v3.5h3.5ZM5 8.5h7V10H5Zm0 3h7V13H5Z"/>'
ICON_IN = '<path d="M14.8 0H1.2C.5 0 0 .5 0 1.2v13.6c0 .7.5 1.2 1.2 1.2h13.6c.7 0 1.2-.5 1.2-1.2V1.2C16 .5 15.5 0 14.8 0ZM4.7 13.6H2.4V6h2.3ZM3.6 5a1.3 1.3 0 1 1 0-2.7 1.3 1.3 0 0 1 0 2.7Zm10 8.6h-2.4V9.9c0-.9 0-2-1.2-2s-1.4.9-1.4 1.9v3.8H6.2V6h2.3v1c.3-.6 1.1-1.2 2.3-1.2 2.4 0 2.9 1.6 2.9 3.7Z"/>'
ICON_MAIL = '<path d="M1.5 2h13A1.5 1.5 0 0 1 16 3.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 0 12.5v-9A1.5 1.5 0 0 1 1.5 2Zm.6 1.8v.3L8 8l5.9-3.9v-.3Zm11.8 2.5L8 10.1 2.1 6.3V12h11.8Z"/>'


def buttons():
    button("btn-site.svg", "completeglory.github.io", ORANGE, "#241a0d", icon=ICON_GLOBE)
    button("btn-resume.svg", "Resume", NAVY, "#ffffff", icon=ICON_DOC)
    button("btn-linkedin.svg", "LinkedIn", "#0A66C2", "#ffffff", icon=ICON_IN)
    button("btn-email.svg", "Email", CREAM, NAVY, stroke=BORDER, icon=ICON_MAIL)


def stats(u):
    h = 150
    items = [
        (f"{u['contributionsCollection']['contributionCalendar']['totalContributions']:,}", "contributions in the last year"),
        (f"{u['pullRequests']['totalCount']:,}", "pull requests opened"),
        (f"{u['repositories']['totalCount']}", "public repositories"),
        ("2", "apps live on the App Store"),
    ]
    col = W / len(items)
    body = f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="22" fill="{CREAM}" stroke="{BORDER}" stroke-width="1.5"/>'
    for i, (num, lbl) in enumerate(items):
        x = col * i + 40
        if i:
            body += f'<line x1="{col * i}" y1="34" x2="{col * i}" y2="{h - 34}" stroke="{BORDER}" stroke-width="1.5"/>'
        color = ORANGE_D if i == 3 else NAVY
        body += f'<text x="{x}" y="78" font-size="38" font-weight="800" fill="{color}" letter-spacing="-1">{num}</text>'
        body += f'<text x="{x}" y="106" font-size="13" fill="{MUTED}">{escape(lbl)}</text>'
    write("stats.svg", svg(W, h, body))


def app_card(name, title, tagline, cta, dark, icon_svg):
    w, h = 440, 150
    bg, fg, sub, stroke = (DARK, "#ffffff", "#9398a8", DARK) if dark else (CREAM, NAVY, SOFT_TXT, BORDER)
    body = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{bg}" stroke="{stroke}" stroke-width="1.5"/>'
    body += f'<g transform="translate(30,30)">{icon_svg}</g>'
    body += f'<text x="108" y="56" font-size="22" font-weight="800" fill="{fg}">{title}</text>'
    body += f'<text x="108" y="80" font-size="13" fill="{sub}">{escape(tagline)}</text>'
    body += f'<text x="30" y="124" font-size="13.5" font-weight="700" fill="{ORANGE}">{escape(cta)} →</text>'
    write(name, svg(w, h, body))


def apps():
    riff_icon = (
        f'<rect width="62" height="62" rx="15" fill="{NAVY}" stroke="#ffffff" stroke-opacity="0.12"/>'
        f'<text x="31" y="42" text-anchor="middle" font-size="30" font-weight="800" fill="{ORANGE}">R</text>'
    )
    stoop = b64("stoop-icon.png", "image/png")
    stoop_icon = (
        '<defs><clipPath id="ic"><rect width="62" height="62" rx="15"/></clipPath></defs>'
        f'<image width="62" height="62" clip-path="url(#ic)" href="{stoop}" xlink:href="{stoop}"/>'
    )
    app_card("app-riff.svg", "Riff", "Social music app · Flutter", "App Store & Google Play", True, riff_icon)
    app_card("app-stoop.svg", "Stoop", "Friends and places on a map · SwiftUI", "Download on the App Store", False, stoop_icon)


def days(u):
    out = []
    for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            out.append((dt.date.fromisoformat(d["date"]), d["contributionCount"]))
    return out


def heatmap(u):
    all_days = days(u)
    cutoff = all_days[-1][0] - dt.timedelta(weeks=26)
    ds = [d for d in all_days if d[0] > cutoff]
    while ds and ds[0][0].weekday() != 6:
        ds.pop(0)
    cell, gap, x0, y0 = 22, 5, 56, 78
    h = y0 + 7 * (cell + gap) + 40
    total = sum(c for _, c in ds)
    peak = max([c for _, c in ds] + [1])
    shades = [SOFT, "#f8dcbf", "#f4bf87", ORANGE, ORANGE_D]

    def shade(c):
        if c == 0:
            return shades[0]
        return shades[min(4, 1 + int(3 * c / peak + 0.0001))] if peak > 1 else shades[3]

    body = f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="22" fill="{CREAM}" stroke="{BORDER}" stroke-width="1.5"/>'
    body += f'<text x="40" y="46" font-size="17" font-weight="800" fill="{NAVY}">Contributions per day</text>'
    body += f'<text x="{W - 40}" y="46" text-anchor="end" font-size="13" fill="{MUTED}">{total:,} in the last 6 months</text>'
    for i, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        body += f'<text x="40" y="{y0 + i * (cell + gap) + 15}" font-size="11" fill="{MUTED}">{lbl}</text>'
    last_month = None
    for idx, (d, c) in enumerate(ds):
        wk, wd = idx // 7, (d.weekday() + 1) % 7
        x, y = x0 + 24 + wk * (cell + gap), y0 + wd * (cell + gap)
        body += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="5" fill="{shade(c)}"><title>{d.isoformat()}: {c}</title></rect>'
        if wd == 0 and d.month != last_month:
            last_month = d.month
            body += f'<text x="{x}" y="{y0 - 10}" font-size="11" fill="{MUTED}">{d.strftime("%b")}</text>'
    lx = W - 40 - 5 * 18 - 70
    body += f'<text x="{lx}" y="{h - 18}" font-size="11" fill="{MUTED}">Less</text>'
    for i, s in enumerate(shades):
        body += f'<rect x="{lx + 32 + i * 18}" y="{h - 30}" width="14" height="14" rx="3.5" fill="{s}"/>'
    body += f'<text x="{lx + 32 + 5 * 18 + 4}" y="{h - 18}" font-size="11" fill="{MUTED}">More</text>'
    write("heatmap.svg", svg(W, h, body))


def months(u):
    ds = days(u)
    end = ds[-1][0]
    keys = []
    y, m = end.year, end.month
    for _ in range(12):
        keys.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    keys.reverse()
    totals = {k: 0 for k in keys}
    for d, c in ds:
        if (d.year, d.month) in totals:
            totals[(d.year, d.month)] += c
    h, top, base = 250, 78, 200
    peak = max(list(totals.values()) + [1])
    slot = (W - 80) / 12
    bw = slot - 18
    body = f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="22" fill="{CREAM}" stroke="{BORDER}" stroke-width="1.5"/>'
    body += f'<text x="40" y="46" font-size="17" font-weight="800" fill="{NAVY}">Contributions per month</text>'
    body += f'<text x="{W - 40}" y="46" text-anchor="end" font-size="13" fill="{MUTED}">last 12 months</text>'
    for i, k in enumerate(keys):
        v = totals[k]
        bh = max(4, (base - top) * v / peak)
        x = 40 + i * slot + 9
        color = ORANGE if v == peak else NAVY
        body += f'<rect x="{x:.1f}" y="{base - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="6" fill="{color}"/>'
        body += f'<text x="{x + bw / 2:.1f}" y="{base - bh - 7:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{SOFT_TXT}">{v}</text>'
        body += f'<text x="{x + bw / 2:.1f}" y="{base + 22}" text-anchor="middle" font-size="11.5" fill="{MUTED}">{dt.date(k[0], k[1], 1).strftime("%b")}</text>'
    write("months.svg", svg(W, h, body))


def terminal():
    lines = [
        ("$ ", "whoami", None),
        ("", "Magd Kamal, mobile engineer in Cairo", "out"),
        ("$ ", "cat now.txt", None),
        ("→ ", "Building Madar's point-of-sale and kitchen apps in Flutter", "out"),
        ("→ ", "Shipping Stoop updates in SwiftUI and MapKit", "out"),
        ("→ ", "Learning programmatic UIKit with Matchday Oracle", "out"),
        ("$ ", "ls ~/stack", None),
        ("", "flutter  dart  swift  swiftui  uikit  mapkit  firebase  fastlane", "stack"),
    ]
    lh, y0 = 27, 82
    h = y0 + len(lines) * lh + 30
    body = f'<rect width="{W}" height="{h}" rx="22" fill="{DARK}"/>'
    body += f'<rect width="{W}" height="44" rx="22" fill="#1c1f2b"/><rect y="22" width="{W}" height="22" fill="#1c1f2b"/>'
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        body += f'<circle cx="{30 + i * 20}" cy="22" r="6" fill="{c}"/>'
    body += f'<text x="{W / 2}" y="27" text-anchor="middle" font-size="12.5" fill="#6b7086" font-family="{MONO}">magd@cairo: ~</text>'
    for i, (pre, txt, kind) in enumerate(lines):
        y = y0 + i * lh
        color = {"out": "#c8cbda", "stack": ORANGE, None: "#ffffff"}[kind]
        pcolor = ORANGE if pre.strip() in ("$", "→") else color
        body += (
            f'<text x="40" y="{y}" font-size="15" font-family="{MONO}" xml:space="preserve">'
            f'<tspan fill="{pcolor}">{escape(pre)}</tspan><tspan fill="{color}">{escape(txt)}</tspan></text>'
        )
    write("terminal.svg", svg(W, h, body))


def now():
    h = 116
    body = f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="22" fill="{CREAM}" stroke="{BORDER}" stroke-width="1.5"/>'
    body += f'<rect x="32" y="30" width="56" height="56" rx="14" fill="{NAVY}"/>'
    body += f'<text x="60" y="68" text-anchor="middle" font-size="26" font-weight="800" fill="{ORANGE}">M</text>'
    body += f'<text x="110" y="52" font-size="12" font-weight="700" fill="{ORANGE_D}" letter-spacing="1">NOW AT MADAR</text>'
    body += f'<text x="110" y="76" font-size="18" font-weight="800" fill="{NAVY}">Mobile engineer · point-of-sale and kitchen apps in Flutter</text>'
    body += f'<text x="{W - 40}" y="64" text-anchor="end" font-size="22" font-weight="700" fill="{NAVY}">→</text>'
    write("now.svg", svg(W, h, body))


def main():
    OUT.mkdir(exist_ok=True)
    u = fetch()
    hero()
    buttons()
    stats(u)
    apps()
    heatmap(u)
    months(u)
    terminal()
    now()


if __name__ == "__main__":
    main()
