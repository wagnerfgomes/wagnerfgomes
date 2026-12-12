"""Converte uma foto em retrato pixel art. Uso: python gen/portrait.py foto.jpg [recorte LxA+X+Y] ["x,y x,y ..."]

O terceiro argumento é o contorno da pessoa, para foto com fundo que não é liso."""

import subprocess
import sys

from sprites import PORTRAIT_FILE, PORTRAIT_RAMP

WIDTH, HEIGHT = 120, 140
# tolerância para o fundo e força do dithering (rosto suja fácil)
FUZZ, DITHER = "11%", 0.6
# abaixo de 1 abre as sombras: a foto é iluminada de um lado só
GAMMA = 0.75
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def drop_specks(lumas):
    """O flood fill deixa sobras de fundo soltas; fica só a maior mancha."""
    solid = {(i % WIDTH, i // WIDTH) for i, value in enumerate(lumas) if value is not None}
    largest = set()
    while solid:
        region, frontier = set(), [solid.pop()]
        while frontier:
            x, y = frontier.pop()
            region.add((x, y))
            for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if neighbor in solid:
                    solid.remove(neighbor)
                    frontier.append(neighbor)
        largest = max(largest, region, key=len)
    return [value if (i % WIDTH, i // WIDTH) in largest else None for i, value in enumerate(lumas)]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    photo, crop, outline = sys.argv[1], sys.argv[2:3], sys.argv[3:4]
    size = subprocess.run(
        ["magick", photo, "-auto-orient", "-format", "%w %h", "info:"], check=True, capture_output=True, text=True
    ).stdout.split()
    right, bottom = int(size[0]) - 1, int(size[1]) - 1
    command = ["magick", photo, "-auto-orient", "-alpha", "set"]
    if outline:
        command += [
            "(", "-size", f"{size[0]}x{size[1]}", "xc:black", "-fill", "white", "-draw", f"polygon {outline[0]}", ")",
            "-alpha", "off", "-compose", "CopyOpacity", "-composite", "-compose", "over",
        ]
    else:
        # fundo liso sai por flood fill a partir das bordas de cima
        command += ["-fuzz", FUZZ, "-fill", "none"]
        for point in ("0,0", f"{right},0", f"0,{bottom // 2}", f"{right},{bottom // 2}"):
            command += ["-draw", f"alpha {point} floodfill"]
    if crop:
        command += ["-crop", crop[0], "+repage"]
    command += [
        "-resize", f"{WIDTH}x{HEIGHT}^", "-gravity", "center", "-background", "none",
        "-extent", f"{WIDTH}x{HEIGHT}", "-unsharp", "0x1.2", "-depth", "8", "rgba:-",
    ]
    raw = subprocess.run(command, check=True, capture_output=True).stdout
    pixels = [raw[i : i + 4] for i in range(0, len(raw), 4)]
    lumas = [0.299 * r + 0.587 * g + 0.114 * b if a > 127 else None for r, g, b, a in pixels]
    lumas = drop_specks(lumas)
    solid = sorted(value for value in lumas if value is not None)
    # corta 2% de cada ponta para um brilho isolado não achatar o contraste
    low, high = solid[len(solid) // 50], solid[-len(solid) // 50]
    top = len(PORTRAIT_RAMP) - 1
    rows = []
    for y in range(HEIGHT):
        row = ""
        for x in range(WIDTH):
            luma = lumas[y * WIDTH + x]
            if luma is None:
                row += "."
                continue
            level = min(1, max(0, (luma - low) / (high - low))) ** GAMMA * top + ((BAYER[y % 4][x % 4] + 0.5) / 16 - 0.5) * DITHER
            row += str(min(top, max(0, round(level))))
        rows.append(row)
    PORTRAIT_FILE.write_text("\n".join(rows) + "\n")
    print(f"wrote {PORTRAIT_FILE}; run python gen/build.py")


if __name__ == "__main__":
    main()
