"""Sprites em grid. A logo veio de assets/logo-perfil.svg rasterizada em 26x23."""

from pathlib import Path

from pixfont import path_data

# gerado por portrait.py; sem ele o terminal usa a logo
PORTRAIT_FILE = Path(__file__).with_name("portrait.txt")
PORTRAIT_RAMP = ("#1b0b40", "#2f1070", "#4a1795", "#6722c3", "#8a48e0", "#b388ff", "#d9c6ff", "#f4edff")

LOGO = """
...........####...........
..........######..........
.........########.........
........##########........
.......############.......
........##########........
.........########.........
..........######..........
...........####...........
..#....................#..
.###........##........###.
#####......####......#####
######....######....######
#######..########..#######
##########################
.########################.
..######################..
...####################...
....##################....
.....################.....
......##############......
.......#####..#####.......
........###....###........
""".split()

LOGO_WIDTH, LOGO_HEIGHT = len(LOGO[0]), len(LOGO)

OUTLINE = "#a472f5"
HIGHLIGHT = "#d9c6ff"
# luz puxa para o lilás, sombra puxa para o índigo
RAMP = ("#8a3df0", "#6722c3", "#551aab", "#3f128c", "#2a0d6b")


def _filled(x, y):
    return 0 <= y < LOGO_HEIGHT and 0 <= x < LOGO_WIDTH and LOGO[y][x] == "#"


def _color(x, y):
    if not (_filled(x - 1, y) and _filled(x, y - 1)):
        return HIGHLIGHT if not _filled(x - 1, y) and y < 10 else OUTLINE
    if not (_filled(x + 1, y) and _filled(x, y + 1)):
        return OUTLINE
    position = y / LOGO_HEIGHT * (len(RAMP) - 1)
    index = int(position)
    # dithering ordenado só na transição entre tons
    if position - index > 0.6 and (x + y) % 2 == 0:
        index += 1
    return RAMP[min(index, len(RAMP) - 1)]


def logo_pixels():
    return [(x, y, _color(x, y)) for y in range(LOGO_HEIGHT) for x in range(LOGO_WIDTH) if _filled(x, y)]


def paths(pixels):
    colors = {}
    for x, y, color in pixels:
        colors.setdefault(color, []).append((x, y))
    return "".join(f'<path fill="{c}" d="{path_data(p)}"/>' for c, p in colors.items())


def from_grid(grid, palette):
    return paths(
        (x, y, palette[char])
        for y, row in enumerate(grid.split())
        for x, char in enumerate(row)
        if char != "."
    )


def portrait():
    """Retorna (paths, largura, altura) do retrato, ou da logo enquanto não há foto."""
    if not PORTRAIT_FILE.exists():
        return paths(logo_pixels()), LOGO_WIDTH, LOGO_HEIGHT
    grid = PORTRAIT_FILE.read_text().split()
    pixels = (
        (x, y, PORTRAIT_RAMP[int(tone)])
        for y, row in enumerate(grid)
        for x, tone in enumerate(row)
        if tone != "."
    )
    return paths(pixels), len(grid[0]), len(grid)
