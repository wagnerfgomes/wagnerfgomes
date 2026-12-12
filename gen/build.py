"""Gera todos os SVGs de assets/. Uso: python gen/build.py"""

import json
import random
from pathlib import Path

import crt
import sprites
from icons import ICONS
from pixfont import ADVANCE, Font, width

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
STATS_FILE = Path(__file__).resolve().parent / "stats.json"


def chromatic(font, value, x, y, scale, fill=crt.TEXT):
    return (
        font.text(value, x - 2, y, scale, "#ff2d75", 'opacity=".55"')
        + font.text(value, x + 2, y, scale, "#22e4ff", 'opacity=".55"')
        + font.text(value, x, y, scale, fill, 'filter="url(#glow)"')
    )


def _number(value):
    return "..." if value is None else f"{value:,}".replace(",", ".")


class Terminal:
    """Uma sessão de terminal: cada comando é digitado e a saída aparece depois, uma única vez."""

    def __init__(self):
        self.font, self.body, self.css = Font(), [], []
        self.y, self.clock, self.count = 40, 0.3, 0

    def text(self, value, x, y, color=crt.TEXT, scale=2, attrs=""):
        return self.font.text(value, x, y, scale, color, attrs)

    def command(self, command):
        prompt, index = "wagner@pe:~$ ", self.count
        self.count += 1
        x = 40 + len(prompt) * ADVANCE * 2
        travel, duration = len(command) * ADVANCE * 2, len(command) * 0.035
        self.css.append(
            f".k{index}{{animation:k{index} {duration:.2f}s steps({len(command)}) {self.clock:.2f}s both}}"
            f"@keyframes k{index}{{from{{transform:translateX(-{travel}px)}}}}"
        )
        self.body.append(
            self.show(self.text(prompt, 40, self.y, crt.DIM))
            + f'<clipPath id="type{index}"><rect class="k{index}" x="{x - 2}" y="{self.y - 8}" width="{travel}" height="32"/></clipPath>'
            f'<g clip-path="url(#type{index})">{self.text(command, x, self.y, crt.TEXT)}</g>'
        )
        self.clock += duration + 0.15
        self.y += 30

    def show(self, content):
        return f'<g class="in" style="animation-delay:{self.clock:.2f}s">{content}</g>'

    def output(self, content, height, pause=0.45):
        self.body.append(self.show(content))
        self.y += height
        self.clock += pause

    def lines(self, rows, gap=22, after=18):
        for value, color in rows:
            self.output(self.text(value, 40, self.y, color), gap, pause=0.07)
        self.y += after


def _fetch(terminal, stats):
    columns, left, top, line = 46, 300, terminal.y, 22
    rows = [terminal.text("wagner@pernambuco", left, top, crt.TEXT), terminal.text("-" * columns, left, top + line, crt.DIM)]

    def row(index, key, value, color=crt.TEXT):
        y = top + line * index
        dots = "." * max(1, columns - len(key) - len(value) - 3)
        rows.append(terminal.text(f"{key}:", left, y, crt.PHOSPHOR))
        rows.append(terminal.text(dots, left + (len(key) + 2) * 12, y, "#46356b"))
        rows.append(terminal.text(value, left + (columns - len(value)) * 12, y, color))

    row(2, "Cargo", "Desenvolvedor")
    row(3, "Formação", "ADS + Técnico em Redes")
    row(4, "OS", "Omarchy Linux (Arch)")
    row(5, "Shell / IDE", "zsh / VSCode")
    row(6, "Linguagens", "TS, JS, Java, Rust")
    row(7, "Front / Back", "Next.js / Spring Boot")

    rows.append(terminal.text("- GitHub " + "-" * (columns - 9), left, top + line * 8.5, crt.DIM))
    row(9.5, "Repos públicos", f"{_number(stats.get('public_repos'))} | stars {_number(stats.get('stars'))}")
    row(10.5, "Commits (12 meses)", _number(stats.get("commits")))
    row(11.5, "Seguidores", _number(stats.get("followers")))
    added, deleted = stats.get("additions"), stats.get("deletions")
    row(12.5, "Linhas", "..." if added is None else f"+{_number(added)} / -{_number(deleted)}", "#5dffa0")
    private = stats.get("private_repos")
    row(13.5, "Repos privados", "??? // classificado" if private is None else str(private), "#ff5c9d")

    teasers = [
        "// o que será que ele tem escondido?",
        "// um app secreto? só o git sabe",
        "// NDA assinado com ele mesmo",
    ]
    for index, teaser in enumerate(teasers):
        terminal.css.append(crt.appear(f"s{index}", index * 4, index * 4 + 3.95, 12))
        hidden = "" if index == 0 else 'opacity="0"'
        rows.append(f'<g class="s{index}" {hidden}>{terminal.text(teaser, left, top + line * 14.5, crt.DIM)}</g>')

    portrait, portrait_width, portrait_height = sprites.portrait()
    scale = 240 // portrait_width
    y = top + (340 - portrait_height * scale) // 2
    rows.append(
        f'<g class="float"><g transform="translate({40 + (240 - portrait_width * scale) // 2} {y}) scale({scale})" '
        f'shape-rendering="crispEdges">{portrait}</g></g>'
    )
    terminal.output("".join(rows), int(line * 16), pause=0.8)


def _stack(terminal):
    cards = []
    for index, (name, art) in enumerate(ICONS):
        column, row = index % 7, index // 7
        x, y = 40 + column * 116, terminal.y + row * 100
        cards.append(
            f'<rect x="{x}" y="{y}" width="104" height="88" rx="6" fill="#160e28" stroke="{crt.ACCENT}" stroke-width="2"/>'
            f'<rect class="lit" style="animation-delay:{(column + row) * 0.25}s" x="{x}" y="{y}" width="104" height="88" rx="6" fill="{crt.ACCENT}" opacity="0"/>'
            f'<g transform="translate({x + 28} {y + 8}) scale(3)" shape-rendering="crispEdges">{art(terminal.font)}</g>'
            f"{terminal.text(name, x + (104 - width(name)) // 2, y + 66)}"
        )
    terminal.output("".join(cards), 212)


def terminal(stats):
    t = Terminal()

    logo = f'<g transform="translate(40 {t.y}) scale(5)" shape-rendering="crispEdges">{sprites.paths(sprites.logo_pixels())}</g>'
    name = f'<g class="glitch">{chromatic(t.font, "WAGNER FELIPE", 262, t.y + 18, 7)}</g>'
    tagline = t.text("desenvolvedor // TypeScript, Java e Rust", 262, t.y + 86, crt.PHOSPHOR)
    t.output(logo + name + tagline, 146, pause=0.5)

    t.command("neofetch")
    _fetch(t, stats)

    t.command("ls ~/stack")
    _stack(t)

    t.command("ls -l ~/projetos")
    projects = [
        ("controle-de-veiculos", "Tauri, React, SQLite"),
        ("programacao-de-veiculos", "Next.js, Prisma"),
        ("my-finance", "Next.js, Tauri, SQLite"),
        ("sinandi", "Next.js, Express, Prisma"),
        ("simple-twitter", "Java 21, Spring Boot, JWT"),
    ]
    t.lines([(f"drwx  {project:<26}{stack}", crt.TEXT) for project, stack in projects])

    t.command("cargo build")
    t.lines([
        ("error[E0382]: use of moved value: 'wagner'", "#ff5c5c"),
        ("  = help: não dá pra clonar o dev", crt.PHOSPHOR),
    ])

    t.output(
        t.text("wagner@pe:~$", 40, t.y, crt.DIM)
        + f'<rect class="blink" x="196" y="{t.y - 2}" width="11" height="18" fill="{crt.PHOSPHOR}"/>',
        40,
    )

    t.css.append(
        ".in{animation:in .12s steps(2) both}@keyframes in{from{opacity:0}}"
        ".float{animation:float 4s steps(8) infinite}@keyframes float{50%{transform:translateY(-6px)}}"
        ".lit{animation:lit 5s steps(2) infinite}@keyframes lit{0%,100%{opacity:0}8%{opacity:.55}24%{opacity:0}}"
        ".glitch{animation:glitch 6s steps(1) infinite}"
        "@keyframes glitch{0%,100%{transform:none}91%{transform:translateX(9px) skewX(-8deg)}"
        "93%{transform:translateX(-7px)}95%{transform:translateX(3px)}97%{transform:none}}"
    )
    label = (
        "Terminal de Wagner Felipe, desenvolvedor: TypeScript, JavaScript, Java e Rust. "
        "Projetos com Next.js, Tauri, React, Spring Boot e Prisma."
    )
    return crt.screen(880, int(t.y) + 16, "".join(t.body), label, t.font, "".join(t.css), shade=0.4)


def panel(panel_width, height, content, label, font, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{panel_width}" height="{height}" viewBox="0 0 {panel_width} {height}" role="img" aria-label="{label}">'
        f"<style>{css}.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<defs>{font.defs()}<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="2" fill="#000" opacity=".25"/></pattern></defs>{content}'
        f'<rect width="{panel_width}" height="{height}" rx="8" fill="url(#scan)"/></svg>'
    )


def button(text):
    font = Font()
    button_width = width(text) + 44
    content = (
        f'<rect x="4" y="6" width="{button_width - 4}" height="34" rx="4" fill="#2a0d6b"/>'
        f'<rect x="1" y="1" width="{button_width - 6}" height="34" rx="4" fill="{crt.ACCENT}" stroke="{crt.PHOSPHOR}" stroke-width="2"/>'
        f'{font.text(text, 20, 11, 2, "#fff")}'
    )
    return panel(button_width, 40, content, text, font)


def write(name, svg):
    if "—" in svg:
        raise ValueError(f"em dash in {name}")
    path = ASSETS / name
    path.write_text(svg + "\n", encoding="utf-8")
    print(f"{path.stat().st_size / 1024:6.1f} KB  {name}")


def load_stats():
    return json.loads(STATS_FILE.read_text()) if STATS_FILE.exists() else {}


def main():
    write("terminal.svg", terminal(load_stats()))
    write("btn-linkedin.svg", button("[ LINKEDIN ]"))
    write("btn-stackoverflow.svg", button("[ STACK OVERFLOW ]"))
    write("btn-email.svg", button("[ EMAIL ]"))


if __name__ == "__main__":
    main()
