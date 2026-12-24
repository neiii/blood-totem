"""Turn TOTEMui's pixel-aligned SVG assets into Blood rectangle runs.

    python -I tools/art.py PATH/TO/totemui/packages/svelte/src/lib/assets > art.blood
    python -I tools/art.py ASSETS --show NAME      # preview one asset as text

Every asset is a set of axis-aligned pixel blocks, so a sprite is stored as `[x, y, w, h]` runs,
one constant for each ink. Rings and dithers are drawn in code instead and are not listed here.
"""
import re
import sys
from pathlib import Path

PAPER, INK, PANEL, MUTED = "ECEBE6", "07070A", "101015", "8A8A92"
BLUE, GREEN, RED, PINK = "7AA8FF", "3EE0A8", "FF5C5C", "F08CCC"
NAMES = {PAPER: "PAPER", INK: "INK", PANEL: "PANEL", MUTED: "MUTED", BLUE: "BLUE",
         GREEN: "GREEN", RED: "RED", PINK: "PINK", "3C3C44": "LINE"}

# name: (asset, crop x, y, w, h or None)
SPRITES = {
    "MARK_DIAMOND": ("f1acc5be611c6a17", None),
    "MARK_CROSS": ("51eec6f6b7872b9c", None),
    "MARK_CHEVRON": ("93eb1e0af3bf65ac", None),
    "MARK_PLUS": ("1dda14de85c6edbc", None),
    "MARK_RISE": ("61644e1540fc248b", None),
    "MARK_OUTLINE": ("8f835545bba77f45", None),
    "MARK_BAR": ("fc5b1d1bdfe728f9", None),
    "MARK_PEAK": ("abc1b6a8348eaff3", None),
    "MARK_CAP": ("f46ca847cd2aeb8c", None),
    "LAMP_ON": ("4439470c6b9081d4", None),
    "LAMP_OFF": ("e6ac696c76cd7dcd", None),
    "LAMP_SELECTED": ("3b3e3ba6c4e94266", None),
    "LAMP_PENDING": ("04c342fb14e2889d", None),
    "OPEN": ("19c912f19e7a9245", None),
    "CLOSE": ("91f61b402e37f16d", None),
    "OPEN_HOVER": ("f3981a00abf5312f", None),
    "CLOSE_HOVER": ("a40105392ef6f3ef", None),
    "OPEN_PRESS": ("43d283ab1378ccdb", None),
    "CLOSE_PRESS": ("6b54431ecb64828b", None),
    "CONTACT": ("16b0b14303b51fc1", None),
    "CONTACT_HOVER": ("9a71016ac14c09c8", None),
    "CONTACT_PRESS": ("1b111d24fe5b9e87", None),
    "FACE_CROSS": ("b7081df71e62a84f", None),
    "FACE_TRIANGLE": ("13e50b63430479ad", None),
    "FACE_CIRCLE": ("52b0b5a77bfb806d", None),
    "FACE_SQUARE": ("053bec2b28402821", None),
    "KNOB": ("446ffa074288f18a", (119, 3, 15, 15)),
    "KNOB_HOVER": ("53e9f1d8eaeaaac7", (119, 3, 15, 15)),
    "KNOB_PRESS": ("70208a33320c06fe", (119, 3, 15, 15)),
    "KNOB_V": ("52afd5ad3de821e2", (3, 47, 15, 15)),
    "KNOB_V_HOVER": ("db8decfb6897bcc7", (3, 47, 15, 15)),
    "KNOB_V_PRESS": ("f66428b4ae402695", (3, 47, 15, 15)),
    "ROTOR": ("3d43cb9d16488871", None),
    "ROTOR_HOVER": ("b10374f22624d60c", None),
    "ROTOR_PRESS": ("51bee2a1b314e556", None),
    "CORNERS": ("dc92ef6592ba387a", None),
    "CORNERS_HOVER": ("fc04d50112de8c7b", None),
    "PLAY": ("b352f65ac6191462", None),
    "PLAY_HOVER": ("fe35aa30e26738eb", None),
    "PLAY_PRESS": ("cfee4092196bd676", None),
    "PAUSE": ("a605f8d3b78d93e8", None),
    "PAUSE_HOVER": ("70162af5104809ee", None),
    "PAUSE_PRESS": ("1f1c3207e521a17c", None),
    "IS_PLAYING": ("a45266028440f27a", None),
    "IS_PAUSED": ("c240768a14699449", None),
    "ADVANCE": ("4c007cb9bfca6921", None),
    "ARROW": ("b6cdd0bb104b5d99", None),
    "HOME": ("5771d6496cc6a9a9", None),
    "GRIP": ("03a654659adc956d", None),
}
# Looked at with --show, then drawn in code.
PATTERNS = {
    "MIDLINE": "58a006ef502604d4", "LIVE_DIM": "d9f20f1d837e0586", "LIVE_BRIGHT": "8429f1ab19db2c96",
    "CHECKER": "7d071b5c0ad3aff4", "OVERLAY": "10a55cdaef5353b4", "DIVISIONS": "4bb13654e5eba0a1",
    "STILL": "277ffd8bf87b4f91", "SCANNING": "f7cd47ac11d15fe4", "NORTH": "f5ec293fe4888433",
    "TICKS_TOP": "7462de4955cab428", "TICKS_UPPER": "1eacab8d6ef3fd2c",
    "TICKS_LOWER": "3d4388f042218be6", "TICKS_BOTTOM": "040bf5823211d951",
}


def number(text):
    value = float(text)
    if value != int(value):
        raise ValueError(f"{text} is not on the pixel grid")
    return int(value)


def blocks(path):
    """Yield (x0, y0, x1, y1) for each `M x y H x V y H x Z` block, joining the L-shaped ones."""
    for sub in re.findall(r"M[^M]*", path):
        x = y = 0
        points = []
        for op, args in re.findall(r"([MHVLZ])([^MHVLZ]*)", sub):
            n = re.findall(r"-?[\d.]+", args)
            if op in "ML":
                x, y = map(number, n)
            elif op == "H":
                x = number(n[0])
            elif op == "V":
                y = number(n[0])
            points.append((x, y))
        yield points


def fill(points):
    """Pixels inside a rectilinear polygon (even-odd over pixel centres)."""
    ys = [p[1] for p in points]
    edges = [(a, b) for a, b in zip(points, points[1:] + points[:1]) if a[0] == b[0] and a[1] != b[1]]
    for y in range(min(ys), max(ys)):
        xs = sorted(a[0] for a, b in edges if min(a[1], b[1]) <= y < max(a[1], b[1]))
        for left, right in zip(xs[::2], xs[1::2]):
            for x in range(left, right):
                yield x, y


def raster(svg):
    """Paint shapes in order into {(x, y): ink}."""
    width, height = (int(re.search(rf'<svg[^>]* {k}="(\d+)"', svg)[1]) for k in ("width", "height"))
    body = re.sub(r"<mask.*?</mask>", "", svg, flags=re.S)
    pixels = {}
    for tag, attrs in re.findall(r"<(rect|path)\b([^>]*)>", body):
        get = dict(re.findall(r'(\w+)="([^"]*)"', attrs)).get
        ink = get("fill", "#000000").lstrip("#").upper()
        if ink == "WHITE":
            ink = "FFFFFF"
        if tag == "rect":
            x, y, w, h = (number(get(k, "0")) for k in ("x", "y", "width", "height"))
            cells = ((i, j) for j in range(y, y + h) for i in range(x, x + w))
        else:
            cells = (cell for shape in blocks(get("d")) for cell in fill(shape))
        for cell in cells:
            pixels[cell] = ink
    return width, height, pixels


def runs(cells):
    """Cover a set of cells with few rectangles: the widest run first, then as tall as it goes."""
    left = set(cells)
    out = []
    while left:
        x, y = min(left, key=lambda c: (c[1], c[0]))
        w = 1
        while (x + w, y) in left:
            w += 1
        h = 1
        while all((i, y + h) in left for i in range(x, x + w)):
            h += 1
        left -= {(i, j) for j in range(y, y + h) for i in range(x, x + w)}
        out.append((x, y, w, h))
    return out


def load(assets, name):
    return raster((assets / f"{name}.svg").read_text(encoding="utf-8"))


def show(assets, name):
    asset = PATTERNS.get(name) or SPRITES[name][0]
    width, height, pixels = load(assets, asset)
    inks = sorted(set(pixels.values()))
    print(name, f"{width}x{height}", {".#o+*"[i + 1]: ink for i, ink in enumerate(inks)})
    for y in range(height):
        print("".join(".#o+*"[inks.index(pixels[x, y]) + 1] if (x, y) in pixels else "." for x in range(width)))


def emit(assets):
    print("// Generated by tools/art.py from TOTEMui's SVG assets (MIT, Iltimas Doha). Do not edit.")
    print("namespace totem.art\n")
    for name, (asset, crop) in SPRITES.items():
        _, _, pixels = load(assets, asset)
        if crop:
            cx, cy, cw, ch = crop
            pixels = {(x - cx, y - cy): ink for (x, y), ink in pixels.items()
                      if 0 <= x - cx < cw and 0 <= y - cy < ch}
        if name == "ROTOR":
            needle = runs(c for c, i in pixels.items() if i == PINK)
            body = ", ".join(f"[{x}, {y}, {w}, {h}]" for x, y, w, h in needle)
            print(f"/// The needle as `{asset}.svg` has it drawn, at 72%. Elsewhere code draws it.")
            print(f"pub const ROTOR_NEEDLE: [[u8; 4]; {len(needle)}] = [{body}]")
            # The needle turns, so code draws it. Its pixels here belong to the face.
            pixels = {c: PANEL if i == PINK else i for c, i in pixels.items()}
        inks = list(dict.fromkeys(pixels.values()))
        for ink in inks:
            cover = runs(c for c, i in pixels.items() if i == ink)
            const = name if len(inks) == 1 else f"{name}_{NAMES[ink]}"
            body = ", ".join(f"[{x}, {y}, {w}, {h}]" for x, y, w, h in cover)
            print(f"/// {NAMES.get(ink, ink).lower()} ink of `{asset}.svg`.")
            print(f"pub const {const}: [[u8; 4]; {len(cover)}] = [{body}]")


def main():
    sys.stdout.reconfigure(newline="\n")
    assets = Path(sys.argv[1])
    if "--show" in sys.argv:
        for name in sys.argv[sys.argv.index("--show") + 1:]:
            show(assets, name)
    else:
        emit(assets)


if __name__ == "__main__":
    main()
