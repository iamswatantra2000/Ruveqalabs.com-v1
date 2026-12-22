"""Rlabs Studio logo (Fan out, chosen by Swatantra on 22 Dec 2026), built from the Ruveqalabs logo's parts in Studio's teal.
Run from the repo root: uv run --no-project --python 3.12 --with fonttools --with brotli python design-system/rlabs-studio/logos/generate.py
Writes every version as SVG. Names are outlined, so no font is needed to show them."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = Path(__file__).parent
FONT = "design-system/signal/fonts/FunnelDisplay-Variable.woff2"
SIZE, BASE = 96, 88  # same size and baseline as the Ruveqalabs horizontal logo
THEME = {
    "light": dict(n="#62DBD4", ns="#269C96", s="#1F807B", ss="#1D4D4A", dot=("#CCF7F3", "#269C96", "#1D4D4A"), ink="#191F23", shadow=("#191F23", .16), hi=.6),
    "dark": dict(n="#269C96", ns="#1D4D4A", s="#3DBCB5", ss="#1E6662", dot=("#EBFBF9", "#3DBCB5", "#1D4D4A"), ink="#EFF8FE", shadow=("#000000", .7), hi=.5),
    # on Studio's teal (accent #1F807B)
    "teal": dict(n="#91F0EA", ns="#1E6662", s="#FFFFFF", ss="#1D4D4A", dot=("#FFFFFF", "#CCF7F3", "#269C96"), ink="#FFFFFF", shadow=("#122120", .3), hi=.7),
}
FLAT = {"black": "#191F23", "white": "#FFFFFF"}  # one ink: stamps, laser marking, fax

def font(w):
    f = TTFont(FONT); return instantiateVariableFont(f, {"wght": w})
BOLD, LIGHT = font(700), font(300)

def text(s, f, x, base=BASE):
    k = SIZE / f["head"].unitsPerEm; gs, cmap, out = f.getGlyphSet(), f.getBestCmap(), []
    for ch in s:
        g = cmap[ord(ch)]; p = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        gs[g].draw(TransformPen(p, (k, 0, 0, -k, x, base))); out.append(p.getCommands()); x += gs[g].width * k
    return "".join(out), x

def name(x, base=BASE):  # +3 between a and b, whose feet touch in Bold
    a, x = text("Rla", BOLD, x); m, x = text("bs", BOLD, x + 3); b, x = text("Studio", LIGHT, x + 12); return a + m + b, x

def art(strands, dots, t, depth, blur, floor):
    """strands: (path, role n|s, width, fade (x0, x1, from) or None); dots: (cx, cy, r)."""
    c, defs, back, face = dict(THEME[t]), [], [], []
    def paint(col, fade, i, tag, start):
        if not fade: return col
        x0, x1 = fade; k = f"{tag}{i}"
        defs.append(f'<linearGradient id="{k}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0"><stop offset="0" stop-color="{col}" stop-opacity="{start}"/><stop offset="1" stop-color="{col}"/></linearGradient>')
        return f"url(#{k})"
    line = lambda d, st, w, extra="": f'<path d="{d}" stroke="{st}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'
    side = [line(d, paint(c["ns" if r == "n" else "ss"], f, i, "b", 0), w) for i, (d, r, w, f) in enumerate(strands)]
    side += [f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c["ss"]}"/>' for x, y, r in dots]
    for j in (4, 3, 2, 1): back.append(f'<g transform="translate({j*depth*.8:.2f} {j*depth:.2f})">{"".join(side)}</g>')
    for i, (d, r, w, f) in enumerate(strands): face.append(line(d, paint(c[r], f, i, "f", .08 if r == "n" else .2), w))
    for i, (d, r, w, f) in enumerate(strands):
        face.append(f'<g transform="translate(0 {-w*.23:.2f})">{line(d, paint("#FFFFFF", f, i, "h", 0), round(w*.23, 2), f" stroke-opacity=\"{c["hi"]}\"")}</g>')
    defs.append('<radialGradient id="dot" cx=".42" cy=".4" r=".68" fx=".3" fy=".28">' + "".join(f'<stop offset="{o}" stop-color="{k}"/>' for o, k in zip((0, .5, 1), c["dot"])) + "</radialGradient>")
    for x, y, r in dots:
        face.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#dot)"/><ellipse cx="{x-r*.32:.2f}" cy="{y-r*.36:.2f}" rx="{r*.28:.2f}" ry="{r*.19:.2f}" fill="#FFFFFF" fill-opacity=".78"/>')
    cx, cy, rx, ry = floor
    defs.append(f'<filter id="bl" x="-20%" y="-300%" width="140%" height="700%"><feGaussianBlur stdDeviation="{blur}"/></filter>')
    return f'<defs>{"".join(defs)}</defs><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c["shadow"][0]}" fill-opacity="{c["shadow"][1]}" filter="url(#bl)"/>' + "".join(back) + "".join(face)

def svg(w, h, body, title): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" fill="none"><title>{title}</title>{body}</svg>\n'

def horizontal():
    p, e = name(12); L = e - 4
    s = [(f"M{L:.0f} 124C{L+40:.0f} 124 {L+34:.0f} 18 {L+82:.0f} 18", "n", 7, None),
         (f"M{L:.0f} 124C{L+34:.0f} 124 {L+44:.0f} 70 {L+82:.0f} 70", "n", 7, None), (f"M38 124H{L+82:.0f}", "s", 10, None)]
    W = round(L + 96)
    return s, [(19, 124, 13.5)], p, W, 150, (.9, 3, (W / 2, 142, W / 2 - 12, 3))

def stacked():
    a, x = text("Rla", BOLD, 12, 96); m, e1 = text("bs", BOLD, x + 3, 96); b, e = text("Studio", LIGHT, 12, 190); L = max(e, e1) - 2
    s = [(f"M{L:.0f} 232C{L+44:.0f} 232 {L+34:.0f} 30 {L+88:.0f} 30", "n", 7, None),
         (f"M{L:.0f} 232C{L+36:.0f} 232 {L+44:.0f} 131 {L+88:.0f} 131", "n", 7, None), (f"M38 232H{L+88:.0f}", "s", 10, None)]
    W = round(L + 102)
    return s, [(19, 232, 13.5)], a + m + b, W, 262, (.9, 3, (W / 2, 250, W / 2 - 12, 3))

def mark():
    return ([("M17 24C27 24 30 11 42 11", "n", 3.4, None), ("M17 24C27 24 30 37 42 37", "n", 3.4, None), ("M18 24H42", "s", 4.2, None)],
            [(9.5, 24, 5.6)], "", 48, 48, (.4, 1.3, (25, 45, 16, 1.5)))

def flat(s, d, p, ink):
    return "".join(f'<path d="{a}" stroke="{ink}" stroke-width="{w}" stroke-linecap="round"/>' for a, _, w, _ in s) + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ink}"/>' for x, y, r in d) + (f'<path d="{p}" fill="{ink}"/>' if p else "")

for layout, (s, d, p, w, h, a) in {"horizontal": horizontal(), "stacked": stacked(), "mark": mark()}.items():
    for t in THEME:
        (OUT / f"rlabs-studio-{layout}-{t}.svg").write_text(svg(w, h, art(s, d, t, *a) + (f'<path d="{p}" fill="{THEME[t]["ink"]}"/>' if p else ""), "Rlabs Studio"))
    for k, ink in FLAT.items():
        (OUT / f"rlabs-studio-{layout}-{k}.svg").write_text(svg(w, h, flat(s, d, p, ink), "Rlabs Studio"))
p, e = text("Rla", BOLD, 0, 72); m, e = text("bs", BOLD, e + 3, 72); b, e = text("Studio", LIGHT, e + 12, 72)
for k, ink in {"light": "#191F23", "dark": "#EFF8FE"}.items():
    (OUT / f"rlabs-studio-wordmark-{k}.svg").write_text(svg(round(e + 2), 76, f'<path d="{p + m + b}" fill="{ink}"/>', "Rlabs Studio"))
# 24 px and below: flat, wider gaps, on the full 48 grid
SMALL = '<path class="n" d="M17 24C29 24 28 8 43 8M17 24C29 24 28 40 43 40" stroke-width="6" stroke-linecap="round"/><path class="s" d="M17 24H43" stroke-width="6" stroke-linecap="round"/><circle class="d" cx="10" cy="24" r="8"/>'
CSS = {"light": ".n{stroke:#3DBCB5}.s{stroke:#1F807B}.d{fill:#1D4D4A}", "dark": ".n{stroke:#269C96}.s{stroke:#3DBCB5}.d{fill:#91F0EA}"}
(OUT / "favicon.svg").write_text(svg(48, 48, f"<style>{CSS['light']}@media (prefers-color-scheme:dark){{{CSS['dark']}}}</style>{SMALL}", "Rlabs Studio"))
import re
for t, css in CSS.items():  # same art without a style block, for tools that ignore CSS
    c = dict(re.findall(r"\.(\w)\{\w+:(#\w+)\}", css)); x = SMALL
    for k, attr in (("n", "stroke"), ("s", "stroke"), ("d", "fill")): x = x.replace(f'class="{k}"', f'{attr}="{c[k]}"')
    (OUT / f"rlabs-studio-small-{t}.svg").write_text(svg(48, 48, x, "Rlabs Studio"))
