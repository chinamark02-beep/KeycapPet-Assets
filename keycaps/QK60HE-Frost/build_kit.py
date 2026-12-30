"""Inventory the 61 mounted caps and draw their top-face prints."""
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
FONT = json.loads((HERE.parent / "Kick75-nSA/2d/glyphs.json").read_text("utf8"))
INK = "#fffaf5"
ROWS = [
    ["Escape", *("Digit" + n for n in "1234567890"), "Minus", "Equal", "Backspace"],
    ["Tab", *("Key" + c for c in "QWERTYUIOP"), "BracketLeft", "BracketRight", "Backslash"],
    ["CapsLock", *("Key" + c for c in "ASDFGHJKL"), "Semicolon", "Quote", "Enter"],
    ["ShiftLeft", *("Key" + c for c in "ZXCVBNM"), "Comma", "Period", "Slash", "ShiftRight"],
    ["ControlLeft", "MetaLeft", "AltLeft", "Space", "AltRight", "ContextMenu", "ControlRight", "Fn"],
]
WIDTHS = {"Tab": 1.5, "Backslash": 1.5, "CapsLock": 1.75, "Enter": 2.25,
          "ShiftLeft": 2.25, "ShiftRight": 2.75, "Backspace": 2, "Space": 6.25,
          **{code: 1.25 for code in ROWS[-1] if code != "Space"}}
PAIRS = dict(zip(ROWS[0][1:-1], zip("!@#$%^&*()_+", "1234567890-=")))
PAIRS.update({"BracketLeft": ("{", "["), "BracketRight": ("}", "]"),
              "Backslash": ("|", chr(92)), "Semicolon": (":", ";"), "Quote": ('"', "'"),
              "Comma": ("<", ","), "Period": (">", "."), "Slash": ("?", "/")})
WORDS = {"Escape": "Esc", "Tab": "Tab", "CapsLock": "Caps Lock", "Enter": "Enter",
         "ShiftLeft": "Shift", "ShiftRight": "Shift", "MetaLeft": "Win", "ContextMenu": "Menu",
         "ControlLeft": "Ctrl", "ControlRight": "Ctrl", "AltLeft": "Alt", "AltRight": "Alt", "Fn": "Fn"}
ICONS = {
    "back": "M0 9 21 0 18 7.4H62V10.6H18L21 18Z",
    "enter": "M0 11 20 2 17 9.4H49V1H53V12.6H17L20 20Z",
    "shift": "M0 20 23 0 46 20H34V40H12V20ZM10 17H16V36H30V17H36L23 5Z",
    "tabLeft": "M0 0H3V17H0ZM3 8.5 19 1 16 7H37V10H16L19 16Z",
    "tabRight": "M34 0H37V17H34ZM34 8.5 18 16 21 10H0V7H21L18 1Z",
    "dot": "M0 3.5A3.5 3.5 0 1 0 7 3.5A3.5 3.5 0 1 0 0 3.5Z",
    "comma": "M0 3A3.5 3.5 0 1 1 7 3Q7 8 1 12L0 11Q3 8 3 6Q0 6 0 3Z",
    "dash": "M0 0H22Q24 0 24 1.45T22 2.9H0Q-2 2.9 -2 1.45T0 0Z",
    "bar": "M0 0H41Q43 0 43 2T41 4H0Q-2 4 -2 2T0 0Z",
    "slashes": "M0 24 13 0H20L7 24ZM14 24 27 0H34L21 24ZM28 24 41 0H48L35 24Z",
}

# Centre lines for the round-ended, single-ink capitals. Coordinates are
# measured in hundredths of the usable face, after perspective correction.
STROKES = {
    "A": "M1 25 14 0 27 25M6 16H22",
    "B": "M1 0V25H17C29 25 29 12 17 12H1M1 0H16C27 0 27 12 16 12",
    "C": "M26 5C18 -5 1 0 1 12.5S18 30 26 20",
    "D": "M1 0V25H13C32 25 32 0 13 0Z",
    "E": "M24 0H1V25H24M1 12H21",
    "F": "M24 0H1V25M1 12H21",
    "G": "M26 5C18 -5 1 0 1 12.5S19 30 27 20V14H17",
    "H": "M1 0V25M26 0V25M1 12H26",
    "I": "M3 0V25",
    "J": "M22 0V16C22 28 4 29 1 18",
    "K": "M1 0V25M1 16 25 0M11 10 26 25",
    "L": "M1 0V25H23",
    "M": "M1 25V0L16 25 31 0V25",
    "N": "M1 25V0L26 25V0",
    "O": "M1 12.5C1 -5 29 -5 29 12.5S1 30 1 12.5Z",
    "P": "M1 25V0H15C29 0 29 15 15 15H1",
    "Q": "M1 12.5C1 -5 29 -5 29 12.5S1 30 1 12.5ZM19 18 29 26",
    "R": "M1 25V0H15C29 0 29 14 15 14H1M14 14 25 25",
    "S": "M25 5C21 -3 1 -2 2 6S26 10 26 19C26 27 5 28 1 20",
    "T": "M0 0H26M13 0V25",
    "U": "M1 0V14C1 29 27 29 27 14V0",
    "V": "M1 0 14 25 27 0",
    "W": "M0 0 9 25 18 0 27 25 36 0",
    "X": "M1 0 26 25M26 0 1 25",
    "Y": "M0 0 14 14 28 0M14 14V25",
    "Z": "M1 0H25L1 25H25",
}


def print_recipe(code):
    # The stock legends are wider than Vera. Correct for the extra depth
    # of the Cherry crown UV and preserve the inset from its rear fillet.
    if code.startswith("Key"):
        marks = [["stroke", code[-1], 12, 12, 1, INK]]
        if code in ("KeyW", "KeyA", "KeyS", "KeyD"):
            marks.append(["icon", "bar", 25, 83, 1.18, "#40b9c2"])
        return marks
    if code == "Minus":
        return [["icon", "dash", 11, 33, 1, INK], ["icon", "dash", 11, 62, .65, INK]]
    if code == "Semicolon":
        return [["icon", glyph, 12, y, 1, INK] for y, glyph in
                [(12, "dot"), (30, "dot"), (52, "dot"), (66, "comma")]]
    if code in PAIRS:
        upper, lower = PAIRS[code]
        pair = [["text", upper, 9, 37, 35, INK, 28], ["text", lower, 9, 77, 35, INK, 28]]
        if code in ("Period", "Comma"):
            pair[1] = ["icon", "dot" if code == "Period" else "comma", 13, 65, 1, INK]
        return pair
    if code == "Space":
        return [["icon", "slashes", 26, 32, 1.42, "#e88e9b"]]
    if code == "Backspace":
        return [["icon", "back", 12, 40, 1, INK]]
    if code == "Enter":
        return [["icon", "enter", 13, 39, 1, INK], ["text", "Enter", 77, 55, 25, INK, 21]]
    if code.startswith("Shift"):
        return [["icon", "shift", 8, 26, 1.05, INK], ["text", "Shift", 66, 51, 25, INK, 21]]
    if code == "Tab":
        return [["icon", "tabLeft", 9, 13, 1, INK], ["text", "Tab", 9, 53, 25, INK, 21],
                ["icon", "tabRight", 9, 61, 1, INK]]
    return [["text", WORDS[code], 12 if code == "Escape" else 9, 55, 28 if code == "Escape" else 25, INK, 21]]


def artwork(width, marks):
    body = []
    for kind, value, x, y, scale, colour, *height in marks:
        sy = height[0] if height else scale
        if kind == "stroke":
            paths = (f'<path fill="none" d="{STROKES[value]}" stroke="{colour}" '
                     'stroke-width="5.1" stroke-linejoin="round" stroke-linecap="round"/>')
        elif kind == "icon":
            paths = f'<path fill-rule="evenodd" d="{ICONS[value]}"/>'
        else:
            parts = []
            advance = 0
            for char in value:
                step, path = FONT[char]
                if path:
                    parts.append(f'<path transform="translate({advance:g} 0)" d="{path}" '
                                 f'stroke="{colour}" stroke-width="2.7" stroke-linejoin="round"/>')
                advance += step
            paths = "".join(parts)
            scale /= 100
            sy /= 100
        body.append(f'<g fill="{colour}" transform="translate({x} {y}) scale({scale:g} {sy:g})">{paths}</g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} 100">\n' + "\n".join(body) + "\n</svg>\n"


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


def main():
    art = HERE / "2d/art"
    art.mkdir(exist_ok=True, parents=True)
    write_json(HERE / "2d/icons.json", {**ICONS, **STROKES})
    keys = []
    for row, codes in enumerate(ROWS):
        x = 0
        for code in codes:
            width = WIDTHS.get(code, 1)
            color = "clear" if width == 1 else "blush"
            if code in ("Fn", "Escape"):
                color = "mint"
            if code == "Enter":
                color = "peach"
            marks = print_recipe(code)
            # A long cap adds a full pitch at the centre, retaining the end bevels.
            art_width = round(100 + (width - 1) * 19.05 / 12.6 * 100, 3)
            (art / f"{code}.svg").write_text(artwork(art_width, marks), encoding="utf8")
            key = {"id": code, "section": "base", "row": (4, 3, 2, 1, 1)[row],
                   "x": x, "y": row, "w": width, "h": 1,
                   "shape": "space" if code == "Space" else ("homing" if code in ("KeyF", "KeyJ") else "standard"),
                   "color": color, "art": f"art/{code}.svg", "printWidth": art_width, "marks": marks}
            keys.append(key)
            x += width
        assert x == 15
    write_json(HERE / "kit.json", {
        "id": "qk60he-frost", "name": "QK60 HE · 超淡粉原配", "artRoot": "2d",
        "paintRecipe": "3d/model/frosted-pc.json",
        "artworkCredit": "QWERTYKEYS stock legends redrawn from the owner's photographs; Bitstream Vera Sans outlines.",
        "palette": {"clear": "#c5bdae", "blush": "#c5aba6", "mint": "#80bbb6", "peach": "#edb09e"},
        "keys": keys})


if __name__ == "__main__":
    main()
