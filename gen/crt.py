"""Moldura de monitor CRT e efeitos comuns. Tudo roda dentro de <img>: só CSS e SVG."""

import random

SCREEN = "#0c0716"
ACCENT = "#6722c3"
TEXT = "#d9c6ff"
PHOSPHOR = "#b388ff"
DIM = "#7d6a9e"


def appear(name, start, end, duration):
    """Keyframes: visível entre start e end (segundos) dentro do ciclo."""
    first, last = start / duration * 100, end / duration * 100
    return (
        f"@keyframes {name}{{0%,{first:.2f}%{{opacity:0}}{first + 0.01:.2f}%,{last:.2f}%{{opacity:1}}"
        f"{last + 0.01:.2f}%,100%{{opacity:0}}}}"
        f".{name}{{animation:{name} {duration}s linear infinite}}"
    )


def _noise(seed):
    dice = random.Random(seed)
    dots = "".join(f"M{dice.randrange(0, 120, 2)} {dice.randrange(0, 120, 2)}h2v2h-2z" for _ in range(90))
    return f'<pattern id="noise" width="120" height="120" patternUnits="userSpaceOnUse"><path d="{dots}" fill="#fff"/></pattern>'


def screen(width, height, body, label, font, css="", shade=0.75):
    inner_width, inner_height = width - 24, height - 24
    screen_rect = f'x="12" y="12" width="{inner_width}" height="{inner_height}" rx="18"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">
<style>{css}
.noise{{animation:noise .6s steps(4) infinite}}@keyframes noise{{to{{transform:translate(-120px,-120px)}}}}
.flicker{{animation:flicker .24s steps(2) infinite}}@keyframes flicker{{50%{{opacity:.035}}}}
.sweep{{animation:sweep 7s steps(56) infinite}}@keyframes sweep{{from{{transform:translateY(-90px)}}to{{transform:translateY({height}px)}}}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.boot{{display:none}}}}
</style>
<defs>{font.defs()}{_noise(width)}
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".28"/></pattern>
<radialGradient id="vignette" r=".72"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="{shade}"/></radialGradient>
<radialGradient id="tube" r=".65"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".38"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PHOSPHOR}" stop-opacity="0"/><stop offset="1" stop-color="{PHOSPHOR}" stop-opacity=".09"/></linearGradient>
<filter id="glow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="3" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="glass"><rect {screen_rect}/></clipPath></defs>
<rect width="{width}" height="{height}" rx="28" fill="#1d1530"/>
<rect x="5" y="5" width="{width - 10}" height="{height - 10}" rx="24" fill="#120d1f" stroke="{ACCENT}" stroke-width="2"/>
<g clip-path="url(#glass)">
<rect {screen_rect} fill="{SCREEN}"/><rect {screen_rect} fill="url(#tube)"/>
{body}
<rect class="noise" width="{width + 120}" height="{height + 120}" fill="url(#noise)" opacity=".045"/>
<rect class="sweep" x="12" width="{inner_width}" height="90" fill="url(#beam)"/>
<rect {screen_rect} fill="url(#scan)"/><rect {screen_rect} fill="url(#vignette)"/>
<rect class="flicker" {screen_rect} fill="{PHOSPHOR}" opacity=".012"/>
<path d="M12 12h{inner_width * 0.42:.0f}L12 {height * 0.55:.0f}z" fill="#fff" opacity=".025"/>
</g>
<circle cx="{width - 26}" cy="{height - 9}" r="3" fill="#5dffa0" class="blink"/>
</svg>'''
