"""Draws the rabbit in every version. Run: python3 make.py"""
from pathlib import Path

OUT = Path(__file__).with_name("svg")
NAVY, DEEP, COBALT, LIGHT, PALE, IRIS = "#06184b", "#2851b2", "#3667da", "#79a4fe", "#ccddff", "#7a5af0"

STYLE = """<style>
.r *{transform-box:view-box}
.body{animation:breathe 3.6s ease-in-out infinite;transform-origin:60px 102px}
.el{animation:el 5.2s ease-in-out infinite;transform-origin:48px 56px}
.er{animation:er 5.2s ease-in-out infinite;transform-origin:72px 56px}
.eyes{animation:blink 5.2s linear infinite;transform-origin:60px 74px}
.nose{animation:sniff 5.2s ease-in-out infinite;transform-origin:60px 83px}
@keyframes breathe{50%{transform:scale(1.015,.975)}}
@keyframes el{0%,52%,68%,100%{transform:rotate(0)}56%,64%{transform:rotate(-9deg)}60%{transform:rotate(3deg)}}
@keyframes er{0%,22%,40%,100%{transform:rotate(0)}26%,34%{transform:rotate(8deg)}30%{transform:rotate(-3deg)}}
@keyframes blink{0%,44%,48%,90%,94%,100%{transform:scaleY(1)}46%,92%{transform:scaleY(.08)}}
@keyframes sniff{0%,70%,88%,100%{transform:translateY(0) scale(1)}73%,79%,85%{transform:translateY(-1.6px) scale(1.14)}76%,82%{transform:translateY(0) scale(1)}}
EXTRA
@media (prefers-reduced-motion:reduce){.r *{animation:none!important}}
</style>"""
THINK = """.body{animation:tilt 3s ease-in-out infinite}.eyes{animation:look 3s ease-in-out infinite}
.el{animation:perk 1.5s ease-in-out infinite}.er{animation:perk 1.5s ease-in-out -.75s infinite}
.nose{animation:sniff2 .75s ease-in-out infinite}
@keyframes tilt{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}
@keyframes look{0%,100%{transform:translate(-3px,-1px)}50%{transform:translate(3px,-1px)}}
@keyframes perk{50%{transform:rotate(6deg)}}
@keyframes sniff2{50%{transform:translateY(-1.8px) scale(1.16)}}"""
HAPPY = """.body{animation:hop 1.1s cubic-bezier(.3,0,.3,1) infinite}.el{animation:fl 1.1s ease-in-out infinite}.er{animation:fr 1.1s ease-in-out infinite}.eyes,.nose{animation:none}
@keyframes hop{0%,100%{transform:scale(1.06,.92)}45%{transform:translateY(-9px) scale(.97,1.04)}80%{transform:scale(1)}}
@keyframes fl{45%{transform:rotate(-10deg)}80%{transform:rotate(5deg)}}
@keyframes fr{45%{transform:rotate(10deg)}80%{transform:rotate(-5deg)}}"""

EAR_L = "M41 60C33 44 30 24 37 14C41 8 48 9 51 16C55 27 56 42 56 58Z"
IN_L = "M44 50C39 39 37 25 41 19C43 16 46 17 47 21C49 30 50 40 50 50Z"
# The right ear folds over: the part that makes it ours.
EAR_R = "M64 58C64 42 66 25 74 16C80 10 89 13 96 21C102 28 105 36 102 40C99 43 94 41 89 38C85 36 83 37 82 41C81 48 81 54 79 60Z"
IN_R = "M70 50C70 40 72 31 76 26C79 29 79 34 77 39C76 43 75 47 75 50Z"
HEAD = "M60 49C80 49 93 60 93 77C93 94 79 104 60 104C41 104 27 94 27 77C27 60 41 49 60 49Z"


def rabbit(body, inner, ink, nose, cheek, happy=False, shine="#fff"):
    if happy:
        eyes = f'<path d="M42 76Q47 69 52 76M68 76Q73 69 78 76" fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
    else:
        eyes = f'<ellipse cx="47" cy="74" rx="4.6" ry="5.8" fill="{ink}"/><ellipse cx="73" cy="74" rx="4.6" ry="5.8" fill="{ink}"/>'
        if shine:
            eyes += f'<circle cx="48.6" cy="71.6" r="1.7" fill="{shine}"/><circle cx="74.6" cy="71.6" r="1.7" fill="{shine}"/>'
    cheeks = f'<ellipse cx="37.5" cy="85" rx="5.2" ry="3.4" fill="{cheek}"/><ellipse cx="82.5" cy="85" rx="5.2" ry="3.4" fill="{cheek}"/>' if cheek else ""
    ears = lambda d: f'<path d="{d}" fill="{inner}"/>' if inner else ""
    return f'''<g class="body">
<g class="el"><path d="{EAR_L}" fill="{body}"/>{ears(IN_L)}</g>
<g class="er"><path d="{EAR_R}" fill="{body}"/>{ears(IN_R)}</g>
<path d="{HEAD}" fill="{body}"/>
{cheeks}<g class="eyes">{eyes}</g>
<path d="M60 87V90M60 90Q57 94.5 53 92.5M60 90Q63 94.5 67 92.5" fill="none" stroke="{ink}" stroke-width="2.4" stroke-linecap="round"/>
<circle class="nose" cx="60" cy="83" r="5" fill="{nose}"/>
</g>'''


def svg(name, inside, extra=None, defs="", view="0 0 120 120"):
    style = STYLE.replace("EXTRA", extra) if extra is not None else ""
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="Ruveqalabs rabbit">{style}<defs>{defs}</defs><g class="r">{inside}</g></svg>\n'
    )


SPHERE = f'<radialGradient id="n" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#a7c4fe"/><stop offset=".45" stop-color="{COBALT}"/><stop offset="1" stop-color="{IRIS}"/></radialGradient>'
TILE = f'<linearGradient id="t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4b81fb"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>'
tile = '<rect width="120" height="120" rx="30" fill="url(#t)"/><g transform="translate(60 61) scale(.98) translate(-63 -57)">'
white = dict(body="#fff", inner=PALE, ink=NAVY, nose="url(#n)", cheek=PALE)
blue = dict(body="#4b81fb", inner="#a7c4fe", ink=NAVY, nose="#fff", cheek=LIGHT)

for state, css, happy in (("idle", "", False), ("thinking", THINK, False), ("happy", HAPPY, True)):
    svg(f"icon-{state}", tile + rabbit(**white, happy=happy) + "</g>", css, SPHERE + TILE)
    svg(f"rabbit-{state}", rabbit(**blue, happy=happy), css, view="4 -2 120 120")
svg("icon-still", tile + rabbit(**white) + "</g>", None, SPHERE + TILE)
# One colour, for a trademark filing, a stamp or laser marking. The face is cut out.
for name, ink in (("black", "#000"), ("white", "#fff")):
    mask = f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="-4" width="124" height="124">{rabbit("#fff", None, "#000", "#000", None, shine=None)}</mask>'
    svg(f"rabbit-one-colour-{name}", f'<rect x="0" y="-4" width="124" height="124" fill="{ink}" mask="url(#m)"/>', None, mask, view="4 -2 120 120")
