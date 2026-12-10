#!/usr/bin/env python3
"""Render the SVG assets of the Pixelzunder org profile README.

Writes assets/<name>-light.svg, assets/<name>-dark.svg and profile/README.md,
plus reduced-motion copies under preview/ for scripts/preview.py.
Everything is self-contained SVG: GitHub serves README images through its
camo proxy inside <img>, so no web fonts, no external images, no scripts.

Brand: Zunder-Rot #e6312f (never recoloured), Anthrazit #2a2a2a, Hell #f5f5f5,
warm background #FAF4EC, Inter. The four red pixels above the i are the
"Zunder" element (spark/ember); most of the motion here is built from them.

Usage: python3 -I scripts/build.py
"""
import html
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PREVIEW = ROOT / "preview"     # gallery + reduced-motion copies, not committed
FONT = "Inter,'Inter Variable',-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
RED = "#e6312f"
RED_SOFT = "#f0716f"
MOTION = True                  # False renders the reduced-motion state (for the gallery)

THEMES = {
    "light": dict(bg="#FAF4EC", card="#fdfaf6", border="#e8ddcf", text="#2a2a2a", muted="#6e6862",
                  chip="#f3ebe0", grid="#e0d3c2", red_text="#d42b28", glow=".22"),
    "dark": dict(bg="#121212", card="#171717", border="#2c2c2c", text="#f5f5f5", muted="#a3a3a3",
                 chip="#232323", grid="#2a2a2a", red_text=RED_SOFT, glow=".38"),
}

# ------------------------------------------------------------------ logo

_LOGO = (ROOT / "brand" / "logo.svg").read_text()
WORD_D = re.search(r'<path fill="#000" d="([^"]+)"', _LOGO).group(1)
# the four Zunder pixels in logo units (viewBox 0 0 129 33), biggest first
PIXELS = [(14.17, 9.02, 4.75, 4.98), (17.27, 4.38, 3.3, 3.46), (13.5, 3.11, 2.44, 2.55), (17.4, 0, 1.88, 1.98)]


def esc(s):
    return html.escape(str(s), quote=True)


def svg_open(w, h, label, style=""):
    motion = REDUCED if MOTION else "*{animation:none!important}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}"><style>text{{font-family:{FONT}}}.mono{{font-family:{MONO}}}'
            f'.in{{animation:in .9s cubic-bezier(.2,.7,.3,1) both}}'
            f'@keyframes in{{from{{opacity:0;transform:translateY(6px)}}}}{style}{motion}</style>')


def wordmark(x, y, s, fill):
    return f'<path transform="translate({x} {y}) scale({s})" d="{WORD_D}" fill="{fill}"/>'


def pixel(x, y, s, i):
    px, py, w, h = PIXELS[i]
    return x + px * s, y + py * s, w * s, h * s


def logo(x, y, s, t, glow=True, ghosts=True, prefix="lg"):
    """Wordmark plus the four Zunder pixels, every one of them alive: each hovers on its
    own rhythm, glows, and in turn lifts off, burns out and re-ignites in place.
    With motion off they rest in their logo positions. (`ghosts` is kept for callers.)"""
    css = [f"@keyframes {prefix}hv{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(0,{-s * .55:.1f}px)}}}}"]
    o = [wordmark(x, y, s, t["text"])]
    if glow:
        o.insert(0, f'<defs><filter id="{prefix}blur" x="-200%" y="-200%" width="500%" height="500%">'
                    f'<feGaussianBlur stdDeviation="{s * 1.4:.1f}"/></filter></defs>')
        g0 = float(t["glow"])
        css.append(f"@keyframes {prefix}g{{0%,100%{{opacity:{g0}}}50%{{opacity:{min(g0 * 2.4, 1):.2f}}}}}"
                   f".{prefix}glow{{opacity:{g0};animation:{prefix}g 2.6s ease-in-out infinite}}")
    drift = [(9, -30), (13, -36), (4, -40), (11, -46)]
    cycle = 6.4
    for i in range(4):
        gx, gy, gw, gh = pixel(x, y, s, i)
        dx, dy = drift[i][0] * s / 3, drift[i][1] * s / 3
        n = f"{prefix}p{i}"
        css.append(f"@keyframes {n}{{0%,52%{{transform:none;opacity:1}}"
                   f"70%{{transform:translate({dx:.0f}px,{dy:.0f}px) rotate(40deg) scale(.4);opacity:0}}"
                   f"71%{{transform:scale(0);opacity:0}}82%{{transform:scale(1.3);opacity:1}}90%,100%{{transform:none;opacity:1}}}}"
                   f".{n}{{animation:{n} {cycle}s cubic-bezier(.3,.6,.4,1) {i * cycle / 4 + .8:.1f}s infinite;"
                   f"transform-box:fill-box;transform-origin:center}}"
                   f".{n}h{{animation:{prefix}hv {2.1 + i * .37:.2f}s ease-in-out {-i * .6:.1f}s infinite}}")
        rect = f'x="{gx:.1f}" y="{gy:.1f}" width="{gw:.1f}" height="{gh:.1f}" fill="{RED}"'
        inner = (f'<rect class="{prefix}glow" filter="url(#{prefix}blur)" {rect}/>' if glow else "") + f'<rect {rect}/>'
        o.append(f'<g class="{n}h"><g class="{n}">{inner}</g></g>')
    return "".join(css), "".join(o)


def sparks(rnd, cx, cy, n, spread, rise, prefix, end_scale=.3, colors=(RED, RED, RED_SOFT)):
    """Small square sparks that rise from (cx, cy), drift, spin and burn out.
    Base opacity 0, so with motion off nothing is left lying around."""
    css, o = [], []
    for i in range(n):
        size = rnd.uniform(2.2, 5.5)
        dx = rnd.uniform(-spread * .6, spread)
        dy = -rnd.uniform(rise * .55, rise)
        dur = rnd.uniform(2.8, 5.6)
        name = f"{prefix}{i}"
        css.append(f"@keyframes {name}{{0%{{opacity:0;transform:translate(0,0) rotate(0)}}12%{{opacity:1}}"
                   f"100%{{opacity:0;transform:translate({dx:.0f}px,{dy:.0f}px) rotate({rnd.uniform(-200, 200):.0f}deg) scale({end_scale})}}}}"
                   f".{name}{{animation:{name} {dur:.1f}s cubic-bezier(.25,.6,.45,1) {-rnd.uniform(0, dur):.1f}s infinite;"
                   f"transform-box:fill-box;transform-origin:center}}")
        o.append(f'<rect class="{name}" opacity="0" x="{cx - size / 2 + rnd.uniform(-5, 5):.1f}" '
                 f'y="{cy - size / 2 + rnd.uniform(-3, 3):.1f}" width="{size:.1f}" height="{size:.1f}" '
                 f'fill="{rnd.choice(colors)}"/>')
    return "".join(css), "".join(o)


# ------------------------------------------------------------------ pixel icons

GLYPHS = {   # 9x7 pixel icons for the tiles; "live" is drawn from the logo pixels instead
    "talk": [".#######.", "#.......#", "#.#.#.#.#", "#.......#", ".#######.", "..##.....", "..#......"],
    "spec": [".######..", ".#....##.", ".#.###.#.", ".#.....#.", ".#.###.#.", ".#.....#.", ".#######."],
    "infra": ["#########", "#.#.....#", "#########", ".........", "#########", "#.#.....#", "#########"],
    "code": [".....#...", "..#..##..", ".#..#..#.", "#...#...#", ".#.#...#.", "..##..#..", "...#....."],
}
def glyph(name, cx, cy, size, fill):
    """Pixel icon centred on (cx, cy), about `size` wide."""
    if name == "live":
        k = size / 15
        return "".join(f'<rect x="{cx + (px - 17) * k:.1f}" y="{cy + (py - 7) * k:.1f}" width="{w * k:.1f}" '
                       f'height="{h * k:.1f}" fill="{fill}"/>' for px, py, w, h in PIXELS)
    rows = GLYPHS[name]
    cell = size / 9
    x0, y0 = cx - len(rows[0]) * cell / 2, cy - len(rows) * cell / 2
    return "".join(f'<rect x="{x0 + c * cell:.1f}" y="{y0 + r * cell:.1f}" width="{cell - .5:.1f}" '
                   f'height="{cell - .5:.1f}" fill="{fill}"/>'
                   for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "#")


# ------------------------------------------------------------------ hero: OWL & Osnabrücker Land

OWL_COL = {
    "light": dict(sky1="#f3d9c4", sky2="#FAF4EC", far="#e3d5c5", mid="#cbbba9", forest="#a89887",
                  near="#8a7f75", front="#2a2a2a", monument="#5b524b", arch="#cbbba9", star="#ffffff"),
    "dark": dict(sky1="#0a0d18", sky2="#2e2023", far="#221c20", mid="#161317", forest="#121014",
                 near="#0f0d10", front="#080808", monument="#0b0a0c", arch="#6b2a26", star="#f5f5f5"),
}


def ridge(fn, x0, x1, bottom, step=6):
    pts = " ".join(f"L{x} {fn(x):.1f}" for x in range(x0, x1 + 1, step))
    return f"M{x0} {bottom} {pts} L{x1} {bottom} Z"


def forest(fn, rnd, x0, x1, fill, density=1.0):
    """A clump of trees on a ridge: conifers and round crowns of varied height, not a fence."""
    o, x = [], x0
    while x < x1:
        edge = min(x - x0, x1 - x) / max((x1 - x0) / 2, 1)          # smaller towards the clump's edges
        k = .55 + .45 * min(edge * 1.6, 1)
        base = fn(x) + 2.5
        if rnd.random() < .62:
            hw, hh = rnd.uniform(3.2, 4.8) * k, rnd.uniform(11, 19) * k
            o.append(f'<path d="M{x - hw:.1f} {base:.1f} L{x - hw * .55:.1f} {base - hh * .45:.1f} L{x - hw * .8:.1f} {base - hh * .45:.1f} '
                     f'L{x:.1f} {base - hh:.1f} L{x + hw * .8:.1f} {base - hh * .45:.1f} L{x + hw * .55:.1f} {base - hh * .45:.1f} '
                     f'L{x + hw:.1f} {base:.1f} Z"/>')
        else:
            r = rnd.uniform(4.5, 7) * k
            o.append(f'<rect x="{x - .7:.1f}" y="{base - r - 3:.1f}" width="1.4" height="{r + 3:.1f}"/>'
                     f'<ellipse cx="{x:.1f}" cy="{base - r - 3:.1f}" rx="{r:.1f}" ry="{r * 1.1:.1f}"/>')
        x += rnd.uniform(4, 8) / density
    return f'<g fill="{fill}">{"".join(o)}</g>'


def hermann(x, y, c, s=1.0):
    """Hermannsdenkmal after the photo on Wikipedia: a tall round arcaded base on steps,
    a cornice, the dome narrowing to a platform, and Arminius on top with the winged
    helmet, the long shield at his side and the sword held straight up.
    Units: 100 = steps to sword tip. The sword tip carries a spark."""
    m, a = c["monument"], c["arch"]
    o = [f'<g transform="translate({x} {y}) scale({s})">', f'<g fill="{m}">',
         '<rect x="-20" y="-3" width="40" height="3"/><rect x="-18.5" y="-5" width="37" height="2.2"/>',   # steps
         '<rect x="-16.3" y="-36" width="32.6" height="31.5"/>',                                          # arcaded drum
         '<rect x="-17.4" y="-38.6" width="34.8" height="3"/>',                                           # cornice
         '<path d="M-15.2 -38.6 L-15.2 -42 C-15.2 -50 -10.5 -54 -7 -54.8 L7 -54.8 C10.5 -54 15.2 -50 15.2 -42 L15.2 -38.6 Z"/>',
         '<rect x="-7.6" y="-56" width="15.2" height="1.6" rx=".5"/>',                                    # platform
         # long shield on his left, standing on the platform
         '<path d="M3 -56 C2.2 -62 2.6 -70 4.2 -74.5 C5.8 -70 6.2 -62 5.6 -56 Z"/>',
         # legs, tunic, cloak, head
         '<path d="M-3.4 -56 L-2.4 -67 L-.4 -67 L-.6 -61 L-1.4 -56 Z"/>',
         '<path d="M3.2 -56 L2.4 -67 L.4 -67 L.8 -61 L1.6 -56 Z"/>',
         '<path d="M-4.4 -66 L-3.3 -76.5 L3.6 -76.5 L4.6 -66 Z"/>',
         '<path d="M2 -76.5 L4.8 -75 L5 -62 L3.6 -60 Z"/>',
         '<rect x="-1.3" y="-78.4" width="2.6" height="2.2"/>',
         '<circle cx="0" cy="-80.2" r="2.1"/>',
         '<path d="M-1.6 -81.4 L-2.6 -85.4 L-.6 -82 Z M1.6 -81.4 L2.8 -85.4 L.6 -82 Z"/>',                 # wings
         '</g>',
         f'<path d="M-2.6 -75.6 L-5 -86" stroke="{m}" stroke-width="2" stroke-linecap="round"/>',          # raised arm
         f'<path d="M-5.1 -86 L-5.9 -100" stroke="{m}" stroke-width="1.1" stroke-linecap="round"/>',       # sword
         f'<path d="M-7 -86.6 L-3.2 -86.2" stroke="{m}" stroke-width=".9"/>']
    for cxa in (-11.7, -3.9, 3.9, 11.7):                                                              # four tall arches
        o.append(f'<path d="M{cxa - 2.8:.1f} -7 V-26 Q{cxa:.1f} -31.5 {cxa + 2.8:.1f} -26 V-7 Z" fill="{a}"/>')
    o.append(f'<g class="tip"><rect x="-7.3" y="-102.2" width="2.8" height="2.8" fill="{RED}" filter="url(#tipb)"/>'
             f'<rect x="-7.1" y="-102" width="2.4" height="2.4" fill="{RED}"/></g></g>')
    return "".join(o)


def turbine(x, y, hgt, fill, delay):
    return (f'<g fill="{fill}"><path d="M{x - 1} {y} L{x - .4} {y - hgt} L{x + .4} {y - hgt} L{x + 1} {y} Z"/>'
            f'<g class="rot" style="animation-delay:{delay}s;transform-origin:{x}px {y - hgt}px">'
            + "".join(f'<path d="M{x - .3} {y - hgt} L{x - 1} {y - hgt - 4} L{x} {y - hgt - 13} L{x + .7} {y - hgt - 4} Z" '
                      f'transform="rotate({a} {x} {y - hgt})"/>' for a in (0, 120, 240))
            + f'</g><circle cx="{x}" cy="{y - hgt}" r="1.2"/></g>')


def sun(cx, cy):
    """Light theme: the sun high in the sky in Zunder-Rot, wrapped in a soft breathing glow."""
    return (f'<circle class="halo" cx="{cx}" cy="{cy}" r="105" fill="url(#halo)"/>'
            f'<circle class="halo2" cx="{cx}" cy="{cy}" r="52" fill="url(#halo)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="25" fill="{RED}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="25" fill="url(#sunshade)"/>')


def moon(cx, cy):
    """Dark theme: a crescent moon with a soft glow and a few craters."""
    return (f'<circle class="halo" cx="{cx}" cy="{cy}" r="90" fill="url(#halo)"/>'
            f'<defs><mask id="cres"><rect x="{cx - 40}" y="{cy - 40}" width="80" height="80" fill="#fff"/>'
            f'<circle cx="{cx + 11}" cy="{cy - 7}" r="21" fill="#000"/></mask></defs>'
            f'<g mask="url(#cres)"><circle cx="{cx}" cy="{cy}" r="22" fill="#efe9e1"/>'
            f'<circle cx="{cx - 9}" cy="{cy + 6}" r="3.2" fill="#d9d0c5"/><circle cx="{cx - 3}" cy="{cy + 14}" r="2" fill="#d9d0c5"/>'
            f'<circle cx="{cx - 14}" cy="{cy - 4}" r="1.6" fill="#d9d0c5"/></g>')


def hero_owl(theme):
    t, c = THEMES[theme], OWL_COL[theme]
    rnd = random.Random(21)
    w, h = 880, 250
    lx, ly, s = 40, 36, 2.3
    ix, iy, _, _ = pixel(lx, ly, s, 3)
    logo_css, lg = logo(lx, ly, s, t)
    sp_css, sp = sparks(rnd, ix + 3, iy + 4, 14, 90, 70, "sp", end_scale=.5)
    hx = 560                                     # Hermannsdenkmal on the Teutoburger Wald

    def far(x):   # Wiehengebirge, behind
        return 182 - 26 * math.exp(-((x - 790) / 140) ** 2) - 4 * math.sin(x / 23) - 10 * math.exp(-((x - 640) / 80) ** 2)

    def mid(x):   # Teutoburger Wald, Grotenburg with the monument
        return 204 - 44 * math.exp(-((x - hx) / 150) ** 2) - 12 * math.exp(-((x - 860) / 80) ** 2) - 2.5 * math.sin(x / 13)

    def near(x):
        return 222 - 5 * abs(math.sin(x / 9)) - 4 * math.sin(x / 31) - 7 * math.exp(-((x - 260) / 110) ** 2)

    cx, cy = (770, 64) if theme == "light" else (748, 70)
    css = (logo_css + sp_css +
           "@keyframes tw{0%,100%{opacity:.9}50%{opacity:.2}}.tw{animation:tw 5s ease-in-out infinite}"
           "@keyframes rot{to{transform:rotate(360deg)}}.rot{animation:rot 7s linear infinite}"
           "@keyframes halo{0%,100%{opacity:.75}50%{opacity:1}}.halo{animation:halo 6s ease-in-out infinite}"
           ".halo2{animation:halo 3.8s ease-in-out -1s infinite}"
           "@keyframes tip{0%,100%{opacity:1}50%{opacity:.25}}.tip{animation:tip 2.4s ease-in-out infinite}"
           "@keyframes shoot{0%,88%{opacity:0;transform:translate(0,0)}90%{opacity:1}97%,100%{opacity:0;transform:translate(-170px,70px)}}"
           ".shoot{opacity:0;animation:shoot 11s ease-in 3s infinite}"
           "@keyframes cloud{from{transform:translateX(0)}to{transform:translateX(-50px)}}.cloud{animation:cloud 40s ease-in-out infinite alternate}")
    halo_col = RED if theme == "light" else "#f5efe6"
    o = [svg_open(w, h, "Pixelzunder aus OWL und dem Osnabrücker Land: Teutoburger Wald mit Hermannsdenkmal und "
                        "Wiehengebirge. Software und KI für den Mittelstand.", css),
         f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["sky1"]}"/>'
         f'<stop offset="1" stop-color="{c["sky2"]}"/></linearGradient>'
         f'<radialGradient id="halo"><stop offset="0" stop-color="{halo_col}" stop-opacity="{.3 if theme == "light" else .18}"/>'
         f'<stop offset="1" stop-color="{halo_col}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="sunshade" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#fff" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="#7a1210" stop-opacity=".35"/></linearGradient>'
         f'<filter id="tipb" x="-300%" y="-300%" width="700%" height="700%"><feGaussianBlur stdDeviation="2.2"/></filter>'
         f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>',
         f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#sky)"/>']
    if theme == "dark":
        for _ in range(52):
            sx, sy = rnd.uniform(330, 870), rnd.uniform(8, 135)
            if math.hypot(sx - cx, sy - cy) < 34:
                continue
            o.append(f'<rect class="tw" style="animation-delay:{rnd.uniform(0, 5):.1f}s" x="{sx:.0f}" y="{sy:.0f}" '
                     f'width="{rnd.choice((1.5, 1.5, 2, 2.5))}" height="{rnd.choice((1.5, 2))}" fill="{c["star"]}" opacity=".8"/>')
        for sx, sy in ((520, 30), (612, 62), (842, 40), (676, 110)):   # sparks that made it into the sky
            o.append(f'<rect class="tw" style="animation-delay:{rnd.uniform(0, 5):.1f}s" x="{sx}" y="{sy}" width="3" height="3" fill="{RED}"/>')
        o.append(f'<g class="shoot"><rect x="690" y="26" width="3" height="3" fill="{RED}"/>'
                 f'<path d="M693 27.5 L730 13" stroke="{RED}" stroke-width="1.2" opacity=".55"/></g>')
        o.append(moon(cx, cy))
    else:
        o.append(sun(cx, cy))
        o.append('<g class="cloud">' + "".join(
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="6" rx="3" fill="#fff" opacity=".6"/>'
            for sx, sy, sw in ((600, 58, 74), (790, 84, 56), (430, 96, 48), (840, 40, 30))) + '</g>')
    o += [f'<path d="{ridge(far, 0, w, h)}" fill="{c["far"]}"/>',
          turbine(640, far(640) + 2, 24, c["mid"], 0), turbine(676, far(676) + 2, 20, c["mid"], 1.3),
          turbine(830, far(830) + 2, 22, c["mid"], .6),
          forest(mid, random.Random(4), 392, 468, c["forest"]),
          forest(mid, random.Random(5), 598, 662, c["forest"]),
          forest(mid, random.Random(6), 790, 872, c["forest"], density=.8),
          f'<path d="{ridge(mid, 0, w, h)}" fill="{c["mid"]}"/>',
          hermann(hx, mid(hx) + 1, c, .95),
          f'<path d="{ridge(near, 0, w, h)}" fill="{c["near"]}"/>',
          f'<path d="M0 236 Q440 228 880 238 V{h} H0 Z" fill="{c["front"]}"/>',
          sp, lg,
          f'<text class="in" style="animation-delay:.3s" x="{lx}" y="146" font-size="24" font-weight="800" '
          f'letter-spacing="-.6" fill="{t["text"]}">Software und KI für den Mittelstand<tspan fill="{RED}">.</tspan></text>',
          f'<text class="in" style="animation-delay:.5s" x="{lx}" y="170" font-size="13.5" fill="{t["muted"]}">'
          f'Aus OWL &amp; dem Osnabrücker Land.</text>',
          f'<text x="{w - 18}" y="{h - 4}" font-size="9" text-anchor="end" fill="{t["muted"]}" opacity=".7">'
          f'Teutoburger Wald · Hermannsdenkmal · Wiehengebirge</text>',
          "</g>",
          f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{t["border"]}"/></svg>']
    return "".join(o)


# ------------------------------------------------------------------ tiles, cards, contact

PRINCIPLES = [
    dict(slug="teams-befaehigen", noun="Teams", verb="befähigen", icon="talk",
         lines=["KI als Werkzeug, nicht als Schlagwort.", "Wir machen dein Team sicher", "im Umgang damit."]),
    dict(slug="software-bauen", noun="Software", verb="bauen", icon="code",
         lines=["Individuell und schnell sichtbar.", "Jedes Projekt macht unsere", "Bausteine besser."]),
    dict(slug="systeme-betreiben", noun="Systeme", verb="betreiben", icon="infra",
         lines=["Gebaut und betrieben, nicht", "übergeben und vergessen.", "Verarbeitung in der EU."]),
]


def tile(theme, p, k):
    t = THEMES[theme]
    w, h = 290, 182
    css = (f"@keyframes pk{{0%,100%{{opacity:0}}20%,45%{{opacity:1}}60%{{opacity:0}}}}"
           f".pk{{opacity:0;animation:pk 5s ease-in-out {k * 1.6:.1f}s infinite}}")
    return (svg_open(w, h, f'{p["noun"]} {p["verb"]}: {" ".join(p["lines"])}', css)
            + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>'
            + glyph(p["icon"], 44, 42, 40, t["muted"])
            + f'<g class="pk">{glyph(p["icon"], 44, 42, 40, RED)}</g>'
            + f'<text xml:space="preserve" x="22" y="90" font-size="19" letter-spacing="-.3"><tspan fill="{t["muted"]}" font-weight="500">'
              f'{p["noun"]} </tspan><tspan fill="{t["text"]}" font-weight="800">{p["verb"]}</tspan></text>'
            + "".join(f'<text x="22" y="{118 + i * 19}" font-size="13" fill="{t["muted"]}">{esc(l)}</text>'
                      for i, l in enumerate(p["lines"]))
            + "</svg>")


REFERENCES = [
    dict(slug="ref-karl", title="Karl", url="moinkarl.de", href="https://moinkarl.de", live=True,
         lines=["KI-Assistent für Telefon und Chat.", "Im Einsatz bei der KFH Hausverwaltung."],
         chips=["KFH", "Voice AI", "Chat"]),
    dict(slug="ref-offerise", title="Offerise", url="offerise.de", href="https://offerise.de", live=False,
         lines=["Angebote direkt aus Leistungsverzeichnissen.", "Entstanden mit Richard Brink, heute SaaS."],
         chips=["Richard Brink", "KI", "Multi-Tenant"]),
    dict(slug="ref-fanwall", title="MHP Riesen Fan Wall", url="Basketball Bundesliga", href="https://pixelzunder.de",
         live=False, lines=["Interaktive Fan-Plattform für die Arena.", "Vom Erstgespräch bis live in unter 14 Tagen."],
         chips=["MHP Riesen", "ca. 4.000 Zuschauer", "Live-Event"]),
    dict(slug="ref-rooms", title="Rooms", url="rooms-app.de", href="https://rooms-app.de", live=False,
         lines=["Raumbuchung als White-Label-App.", "Für den Pioneers Club."],
         chips=["Pioneers Club", "White Label", "Web-App"]),
]


def chip(x, y, label, t, dot=None):
    w = len(label) * 6.6 + (34 if dot else 22)
    out = f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{t["chip"]}"/>'
    tx = x + 11
    if dot:
        out += f'<circle class="pulse" cx="{x + 15}" cy="{y + 12}" r="4" fill="{dot}"/>'
        tx = x + 25
    return out + f'<text x="{tx}" y="{y + 16.5}" font-size="12" fill="{t["muted"]}">{esc(label)}</text>', w


def ref_card(theme, r):
    t = THEMES[theme]
    w, h = 430, 156
    css = ("@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}.pulse{animation:pulse 1.8s ease-in-out infinite}")
    o = [svg_open(w, h, f'{r["title"]}: {" ".join(r["lines"])}', css),
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>',
         f'<rect x="22" y="24" width="7" height="7" fill="{RED}"/>',
         f'<text x="38" y="34" font-size="19" font-weight="750" letter-spacing="-.3" fill="{t["text"]}">{esc(r["title"])}</text>',
         f'<text x="{w - 22}" y="33" font-size="12.5" text-anchor="end" fill="{t["muted"]}">{esc(r["url"])}</text>']
    for i, line in enumerate(r["lines"]):
        o.append(f'<text x="22" y="{66 + i * 20}" font-size="13.5" fill="{t["muted"]}">{esc(line)}</text>')
    x = 22
    if r["live"]:
        s, cw = chip(x, 112, "live", t, dot=RED)
        o.append(s)
        x += cw + 8
    for label in r["chips"]:
        s, cw = chip(x, 112, label, t)
        o.append(s)
        x += cw + 8
    o.append("</svg>")
    return "".join(o)


def contact_banner(theme):
    t = THEMES[theme]
    w, h = 880, 72
    lg_css, lg = logo(w - 140, 19, 1.0, t, glow=False, ghosts=True, prefix="cl")
    o = [svg_open(w, h, "Lass uns reden: info@pixelzunder.de, pixelzunder.de", lg_css),
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>',
         f'<text x="26" y="43" font-size="18" font-weight="800" letter-spacing="-.3" fill="{t["text"]}">'
         f'Lass uns reden<tspan fill="{RED}">.</tspan></text>',
         f'<text x="170" y="43" font-size="14" fill="{t["muted"]}">info@pixelzunder.de  ·  pixelzunder.de</text>',
         f'<text x="{w - 158}" y="44" font-size="20" text-anchor="end" fill="{t["muted"]}">→</text>',
         lg, "</svg>"]
    return "".join(o)


# ------------------------------------------------------------------ README


def pic(name, alt, width=None, href=None):
    wa = f' width="{width}"' if width else ""
    img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{{A}}/{name}-dark.svg">'
           f'<img alt="{esc(alt)}" src="{{A}}/{name}-light.svg"{wa}></picture>')
    return f'<a href="{href}">{img}</a>' if href else img


HERO = "hero-owl"
HERO_ALT = "Pixelzunder aus OWL und dem Osnabrücker Land. Software und KI für den Mittelstand."


def readme(assets="../assets"):
    hero = pic(HERO, HERO_ALT)
    tiles = "&nbsp;".join(pic(p["slug"], f'{p["noun"]} {p["verb"]}: {" ".join(p["lines"])}', "32%") for p in PRINCIPLES)
    cards = []
    for i in range(0, 4, 2):
        cards.append("&nbsp;".join(pic(r["slug"], f'{r["title"]}: {" ".join(r["lines"])}', "49%", r["href"])
                                   for r in REFERENCES[i:i + 2]))
    body = f"""{hero}

### Schön, dass du hier bist.

Wir sind Pixelzunder aus OWL und dem Osnabrücker Land. Wir bauen Software und KI für den Mittelstand, von der ersten Idee bis zum laufenden Betrieb. Du hast einen festen Ansprechpartner pro Vorhaben. Auf Wunsch betreiben wir dein System auch und übernehmen die Verantwortung dafür. Verarbeitet wird in der EU.

{tiles}

### Woran wir gerade bauen

{cards[0]}

{cards[1]}

Unsere Repositories sind privat, weil sie unseren Kunden gehören. Hier zeigen wir, was öffentlich sein darf.

{pic("contact", "Lass uns reden: info@pixelzunder.de, pixelzunder.de", href="https://pixelzunder.de")}

<sub>Pixelzunder GmbH · Schloß Holte-Stukenbrock · gegründet von [Carsten Hensiek](https://github.com/carhensi) und [Philipp Renerig](https://github.com/renphi) · [LinkedIn](https://www.linkedin.com/company/pixelzunder/) · [pixelzunder.de](https://pixelzunder.de)</sub>
"""
    return body.replace("{A}", assets)


# ------------------------------------------------------------------ build

def render_all():
    out = {}
    for theme in THEMES:
        out[f"hero-owl-{theme}"] = hero_owl(theme)
        for k, p in enumerate(PRINCIPLES):
            out[f'{p["slug"]}-{theme}'] = tile(theme, p, k)
        for r in REFERENCES:
            out[f'{r["slug"]}-{theme}'] = ref_card(theme, r)
        out[f"contact-{theme}"] = contact_banner(theme)
    return out


def main():
    global MOTION
    ASSETS.mkdir(exist_ok=True)
    for name, svg in render_all().items():
        (ASSETS / f"{name}.svg").write_text(svg)
    MOTION = False
    static = PREVIEW / "assets-static"
    static.mkdir(parents=True, exist_ok=True)
    for name, svg in render_all().items():
        (static / f"{name}.svg").write_text(svg)
    MOTION = True
    (ROOT / "profile" / "README.md").write_text(readme())
    print("assets and profile/README.md written")


if __name__ == "__main__":
    main()
