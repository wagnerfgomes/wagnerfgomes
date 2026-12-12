"""Importa um retrato já desenhado em pixel art, sobre fundo verde.

Uso: python gen/portrait.py arte.png
"""

import subprocess
import sys

from sprites import PORTRAIT_FILE

WIDTH = 120
COLORS = 10


def is_background(red, green, blue, alpha):
    return alpha < 128 or (green > red and green > blue)


def magick(*arguments):
    return subprocess.run(["magick", *arguments], check=True, capture_output=True).stdout


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    # -sample não mistura cores vizinhas, então o contorno continua duro
    shape = [sys.argv[1], "-alpha", "set", "-fuzz", "35%", "-transparent", "#0cf90c", "-trim", "+repage", "-sample", f"{WIDTH}x"]
    height = int(magick(*shape, "-format", "%h", "info:"))
    raw = magick(*shape, "-dither", "None", "-colors", str(COLORS), "-depth", "8", "rgba:-")

    palette, rows = [], []
    for y in range(height):
        row = ""
        for x in range(WIDTH):
            offset = (y * WIDTH + x) * 4
            red, green, blue, alpha = raw[offset : offset + 4]
            if is_background(red, green, blue, alpha):
                row += "."
                continue
            color = f"#{red:02x}{green:02x}{blue:02x}"
            if color not in palette:
                palette.append(color)
            row += format(palette.index(color), "x")
        rows.append(row)
    if len(palette) > 16:
        sys.exit(f"too many colors for one hex digit: {len(palette)}")
    PORTRAIT_FILE.write_text("\n".join([" ".join(palette), *rows]) + "\n")
    print(f"wrote {PORTRAIT_FILE} ({WIDTH}x{height}, {len(palette)} colors); run python gen/build.py")


if __name__ == "__main__":
    main()
