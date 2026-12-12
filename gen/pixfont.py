"""Fonte bitmap 5x7 própria. Cada linha do glifo é um número de 5 bits em base 32."""

# 7 linhas; a 8ª, quando existe, é o descendente
_ROWS = {
    "A": "EHHVHHH", "B": "UHHUHHU", "C": "EHGGGHE", "D": "UHHHHHU", "E": "VGGUGGV",
    "F": "VGGUGGG", "G": "EHGNHHF", "H": "HHHVHHH", "I": "E44444E", "J": "72222IC",
    "K": "HIKOKIH", "L": "GGGGGGV", "M": "HRLLHHH", "N": "HHPLJHH", "O": "EHHHHHE",
    "P": "UHHUGGG", "Q": "EHHHLID", "R": "UHHUKIH", "S": "FGGE11U", "T": "V444444",
    "U": "HHHHHHE", "V": "HHHHHA4", "W": "HHHLLLA", "X": "HHA4AHH", "Y": "HHHA444",
    "Z": "V1248GV",
    "a": "00E1FHF", "b": "GGMPHHU", "c": "00EGGHE", "d": "11DJHHF", "e": "00EHVGE",
    "f": "698S888", "g": "00FHHF1E", "h": "GGMPHHH", "i": "40C444E", "j": "20622 2IC",
    "k": "GGIKOKI", "l": "C44444E", "m": "00QLLHH", "n": "00MPHHH", "o": "00EHHHE",
    "p": "00UHHUGG", "q": "00FHHF11", "r": "00MPGGG", "s": "00FGE1U", "t": "88S8896",
    "u": "00HHHJD", "v": "00HHHA4", "w": "00HHLLA", "x": "00HA4AH", "y": "00HHHF1E",
    "z": "00V248V",
    "0": "EHJLPHE", "1": "4C4444E", "2": "EH1248V", "3": "V2421HE", "4": "26AIV22",
    "5": "VGU11HE", "6": "68GUHHE", "7": "V124888", "8": "EHHEHHE", "9": "EHHF12C",
    " ": "0000000", ".": "00000CC", ",": "00000C48", ":": "0CC0CC0", ";": "0CC0C48",
    "!": "4444404", "?": "EH12404", "-": "000V000", "_": "000000V", "'": "4480000",
    '"': "AAA0000", "(": "2488842", ")": "8422248", "[": "E88888E", "]": "E22222E",
    "{": "6448446", "}": "C44244C", "<": "248G842", ">": "8421248", "/": "0012 48G0",
    "\\": "00G8421", "|": "4444444", "+": "044V440", "=": "00V0V00", "*": "04LELA0",
    "#": "AAVAVAA", "@": "EH1DLLE", "$": "4FKE5U4", "%": "OP248J3", "&": "CIK8LID",
    "^": "4AH0000", "~": "008L200", "█": "VVVVVVV", "·": "000CC00", "▮": "EEEEEEE",
}
_ROWS = {char: rows.replace(" ", "") for char, rows in _ROWS.items()}

_ACCENTS = {"´": (2, 4), "`": (8, 4), "^": (4, 10), "~": (13, 22)}
_ACCENTED = {
    "á": "a´", "à": "a`", "â": "a^", "ã": "a~", "é": "e´", "ê": "e^", "í": "i´",
    "ó": "o´", "ô": "o^", "õ": "o~", "ú": "u´",
    "Á": "A´", "Ã": "A~", "Ç": "C,", "É": "E´", "Í": "I´", "Ó": "O´", "Ú": "U´",
    "ç": "c,",
}

ADVANCE = 6


def _pixels(char):
    if char in _ACCENTED:
        base, accent = _ACCENTED[char]
        pixels = _pixels(base)
        if accent == ",":
            return pixels + [(2, 7), (1, 8)]
        if base == "i":
            pixels = [(x, y) for x, y in pixels if y > 1]
        top = 0 if base.islower() else -3
        return pixels + [
            (x, top + dy)
            for dy, bits in enumerate(_ACCENTS[accent])
            for x in range(5)
            if bits & (16 >> x)
        ]
    if char not in _ROWS:
        raise KeyError(f"missing glyph: {char!r}")
    return [
        (x, y)
        for y, row in enumerate(_ROWS[char])
        for x in range(5)
        if int(row, 32) & (16 >> x)
    ]


def path_data(pixels):
    """Funde runs horizontais para o SVG não explodir de tamanho."""
    remaining = sorted(set(pixels), key=lambda p: (p[1], p[0]))
    data, index = [], 0
    while index < len(remaining):
        x, y = remaining[index]
        width = 1
        while index + width < len(remaining) and remaining[index + width] == (x + width, y):
            width += 1
        data.append(f"M{x} {y}h{width}v1h-{width}z")
        index += width
    return "".join(data)


class Font:
    """Acumula os glifos usados para emitir cada um só uma vez em <defs>."""

    def __init__(self):
        self.used = set()

    def text(self, value, x, y, scale=2, fill="#d9c6ff", attrs=""):
        uses = []
        for column, char in enumerate(value):
            if char == " ":
                continue
            self.used.add(char)
            uses.append(f'<use href="#g{ord(char):x}" x="{column * ADVANCE}"/>')
        return (
            f'<g transform="translate({x} {y}) scale({scale})" fill="{fill}" {attrs}>'
            f'{"".join(uses)}</g>'
        )

    def defs(self):
        return "".join(
            f'<path id="g{ord(c):x}" d="{path_data(_pixels(c))}"/>' for c in sorted(self.used)
        )


def width(value, scale=2):
    return len(value) * ADVANCE * scale - scale
