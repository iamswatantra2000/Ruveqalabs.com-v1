"""Draws round 2 of the rabbit icon: four directions. Run: python3 make.py"""
import base64
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "v2"
NAVY, COBALT, LIGHT, IRIS = "#06184b", "#3667da", "#a7c4fe", "#7a5af0"


def trace(line, ball):
    """One line, like the evidence line of the logo: down the rabbit hole to the root cause."""
    d = "M41 50C34 34 33 10 45 10C56 10 55 33 56 44C57 49 63 49 64 44C65 33 64 10 75 10C87 10 86 34 79 50C90 57 96 66 96 77C95 95 79 105 60 105C40 105 25 94 25 79C25 67 36 62 46 64C55 66 61 71 60 80"
    return f'<path class="line" pathLength="100" d="{d}" fill="none" stroke="{line}" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/><circle class="ball" cx="60" cy="82" r="9" fill="{ball}"/>', """
.line{stroke-dasharray:100 101;animation:draw 5s cubic-bezier(.5,0,.2,1) infinite}
.ball{transform-origin:60px 82px;animation:pop 5s ease-out infinite}
@keyframes draw{0%{stroke-dashoffset:100}34%,94%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}
@keyframes pop{0%,28%{transform:scale(0)}36%{transform:scale(1.3)}42%,94%{transform:scale(1);opacity:1}100%{opacity:0}}"""


def hare(line, ball, back=None):
    """A hare from the side, ears swept back by speed."""
    back = back or line
    op = ' opacity=".55"' if back == line else ""
    return f'''<path class="e1" d="M60 58C42 52 22 36 12 12C36 14 60 30 70 52Z" fill="{back}"{op}/>
<path class="e2" d="M66 54C54 40 48 22 52 3C70 14 83 33 84 55Z" fill="{line}"/>
<path fill-rule="evenodd" d="M38 80C36 60 54 48 72 49C90 50 108 66 110 77C111 85 104 90 94 91C88 92 86 95 82 99C76 105 64 108 54 104C44 100 39 91 38 80Z" fill="{line}"/>
<circle class="eye" cx="83" cy="69" r="6.2" fill="{ball}"/>''', """
.e1{transform-origin:64px 56px;animation:s1 2.8s ease-in-out infinite}.e2{transform-origin:75px 54px;animation:s1 2.8s ease-in-out -.3s infinite}
.eye{transform-origin:83px 69px;animation:bl 4.2s linear infinite}
@keyframes s1{0%,60%,100%{transform:rotate(0)}30%{transform:rotate(-8deg)}42%{transform:rotate(3deg)}}
@keyframes bl{0%,70%,76%,100%{transform:scaleY(1)}73%{transform:scaleY(.1)}}"""


def lookout(line, ball):
    """Peeking over the evidence line of the logo, which ends in the root-cause sphere."""
    return f'''<defs><clipPath id="c"><rect x="0" y="-10" width="120" height="96"/></clipPath>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="-10" width="120" height="140"><rect y="-10" width="120" height="140" fill="#fff"/><g class="eye"><circle cx="43" cy="72" r="4.8"/><circle cx="67" cy="72" r="4.8"/></g></mask></defs>
<g clip-path="url(#c)"><g class="up"><g mask="url(#m)" fill="{line}">
<path class="a" d="M36 58C24 40 24 14 34 6C46 12 51 34 50 54Z"/><path class="b" d="M60 54C59 34 64 12 76 6C86 14 86 40 74 58Z"/>
<path d="M20 100V84C20 62 36 50 55 50C74 50 90 62 90 84V100Z"/></g></g></g>
<path d="M6 92H100" stroke="{line}" stroke-width="7" stroke-linecap="round"/><circle class="ball" cx="107" cy="92" r="8" fill="{ball}"/>''', """
.up{animation:up 6s cubic-bezier(.3,1.3,.5,1) infinite}.eye{transform-origin:55px 72px;animation:bk 6s linear infinite}
.a{transform-origin:43px 56px;animation:ta 6s ease-in-out infinite}.b{transform-origin:67px 56px;animation:tb 6s ease-in-out infinite}
.ball{transform-origin:107px 92px;animation:pu 6s ease-in-out infinite}
@keyframes up{0%,78%,100%{transform:translateY(0)}84%,90%{transform:translateY(40px)}}
@keyframes bk{0%,28%,32%,60%,64%,100%{transform:scaleY(1)}30%,62%{transform:scaleY(.08)}}
@keyframes ta{0%,38%,54%,100%{transform:rotate(0)}43%{transform:rotate(-10deg)}49%{transform:rotate(3deg)}}
@keyframes tb{0%,42%,58%,100%{transform:rotate(0)}47%{transform:rotate(10deg)}53%{transform:rotate(-3deg)}}
@keyframes pu{0%,82%,100%{transform:scale(1)}90%{transform:scale(1.3)}}"""


WAYS = {"lookout": lookout, "hare": hare, "trace": trace}
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
TITLES = {"lookout": "A. The look-out", "hare": "B. The hare", "trace": "C. One line"}


def svg(inside, css=""):
    """Always on a see-through background."""
    style = f"<style>{css}{STILL}</style>" if css else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img" aria-label="Ruveqalabs rabbit">{style}{inside}</svg>\n'


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    page = []
    for theme, ink, ball in (("light", NAVY, COBALT), ("dark", "#fff", "#79a4fe")):
        cells = []
        for name, draw in WAYS.items():
            inside, css = draw(ink, ball)
            moving, still = svg(inside, css), svg(inside)
            (OUT / f"{name}-{theme}.svg").write_text(moving)
            (OUT / f"{name}-{theme}-still.svg").write_text(still)
            img = lambda data, w: f'<img alt="" width="{w}" height="{w}" src="data:image/svg+xml;base64,{base64.b64encode(data.encode()).decode()}">'
            cells.append(f'<figure>{img(moving, 200)}<figcaption>{TITLES[name]}</figcaption><div>{img(still, 48)}{img(still, 32)}{img(still, 16)}</div></figure>')
        page.append(f'<main class="{theme}">{"".join(cells)}</main>')
    (HERE / "rabbit.html").write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Rabbit icon, round 2</title>
<style>body{margin:0;font:600 18px/26px Inter,system-ui,sans-serif}main{display:flex;flex-wrap:wrap;justify-content:space-evenly;gap:40px;padding:48px 32px}figure{margin:0;display:grid;gap:18px;justify-items:center}figure div{display:flex;gap:22px;align-items:center}.light{background:#fff;color:#191512}.dark{background:#0a0806;color:#fdfaf6}</style>''' + "".join(page) + "</html>\n")
