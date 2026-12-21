"""Extract the Mk2 ANSI PCB outlines, then sample cap tones on the pink product photo.

Coordinates in mm, +x right and +y towards the user on the key plane. The origin
is the *estimated* upper-left outer corner. Rects refer to the original native
34.png in pixels. Strings transcribe the official plate and visible legends.
The 98% PCB has 100 normal keys; none of the display-module controls are keys here.

Usage: python -B layout.py  (Python 3.9+, NumPy, Pillow, OpenCV)
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REF = HERE.parents[1] / "originals" / "official"
from datums import PITCH, CASE_W, CASE_H, MAIN_X, NUM_X, NAV_X
U_PIXELS = 130.65
# Fit to the visible case and panels in the 09.jpg straight-on reference.
# The isolated PCB graphic has a wider F-row gap and slightly different right
# block spacings. Keep centring constraints across these rows, not raster noise.
F_Y, DIGIT_Y = 15.30, 39.50
ROW_CODES = [
    "Escape F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 Home End PrintScreen",
    "Backquote Digit1 Digit2 Digit3 Digit4 Digit5 Digit6 Digit7 Digit8 Digit9 Digit0 Minus Equal Backspace Delete NumLock NumpadDivide NumpadMultiply NumpadSubtract",
    "Tab KeyQ KeyW KeyE KeyR KeyT KeyY KeyU KeyI KeyO KeyP BracketLeft BracketRight Backslash PageUp Numpad7 Numpad8 Numpad9 NumpadAdd",
    "CapsLock KeyA KeyS KeyD KeyF KeyG KeyH KeyJ KeyK KeyL Semicolon Quote Enter PageDown Numpad4 Numpad5 Numpad6",
    "ShiftLeft KeyZ KeyX KeyC KeyV KeyB KeyN KeyM Comma Period Slash ShiftRight ArrowUp Numpad1 Numpad2 Numpad3 NumpadEnter",
    "ControlLeft MetaLeft AltLeft Space AltRight MetaRight Fn ArrowLeft ArrowDown ArrowRight Numpad0 NumpadDecimal",
]
# Read in order from the exposed top faces of the rotated pink retail image.
LEGENDS = {
    "Escape": "Esc", "PrintScreen": "Print", "Backquote": "~\n\x60",
    "Minus": "_\n-", "Equal": "+\n=", "Backspace": "← Backspace",
    "NumLock": "Num", "NumpadDivide": "÷", "NumpadMultiply": "×",
    "NumpadSubtract": "−", "Tab": "⇤\nTab\n⇥", "BracketLeft": "{\n[",
    "BracketRight": "}\n]", "Backslash": "|\n\\", "PageUp": "PgUp",
    "NumpadAdd": "+", "CapsLock": "Caps Lock", "Semicolon": ":\n;",
    "Quote": "\"\n'", "Enter": "↵ Enter", "PageDown": "PgDn",
    "ShiftLeft": "⇧ Shift", "Comma": "<\n,", "Period": ">\n.",
    "Slash": "?\n/", "ShiftRight": "⇧ Shift", "ArrowUp": "↑",
    "NumpadEnter": "Enter\n↵", "ControlLeft": "Control",
    "MetaLeft": "Super", "AltLeft": "Alt", "Space": "", "AltRight": "Alt",
    "MetaRight": "Super", "ArrowLeft": "←", "ArrowDown": "↓",
    "ArrowRight": "→", "NumpadDecimal": ".",
}
LEGENDS.update({"Digit"+d: sym+"\n"+d for d, sym in zip("1234567890", "!@#$%^&*()")})
LEGENDS.update({"Key"+letter: letter for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"})
LEGENDS.update({"Numpad"+str(n): str(n) for n in range(10)})

# Pairs of centres of key tops at the left and right 1U grid anchors on 12.jpg.
# Per-row fits avoid using a single homography across the sculpted profile.
# At the last four rows, the first or last key may span multiple units, so use
# virtual column centres. These coordinates use a 1900px display of the 5000px photo.
PINK_ANCHORS = [(168, 155, 1490), (151, 234, 1476), (138, 301, 1467),
                (127, 366, 1457), (116, 431, 1445), (105, 494, 1435)]


def rectangles():
    pic = np.asarray(Image.open(REF / "34.png").convert("RGBA"))
    assert pic.shape == (1801, 3200, 4)
    # Both white and opaque. Background white has zero alpha.
    mask = (pic.min(axis=2) > 180).astype(np.uint8)
    stats = cv2.connectedComponentsWithStats(mask, connectivity=8)[2]
    rects = sorted((int(y), int(x), int(w), int(h)) for x, y, w, h, _ in stats
                   if 80 < w < 900 and 80 < h < 300)
    assert len(rects) == 100
    lines = []
    for y, x, w, h in rects:
        if not lines or y - lines[-1][0][1] > 30:
            lines.append([])
        lines[-1].append([x, y, w, h])
    for line in lines:
        line.sort()
    assert [len(row) for row in lines] == [16, 19, 19, 17, 17, 12]
    return lines


def sample_tone(photo, row, rect):
    x, _, w, h = rect
    xa, ya, xb = PINK_ANCHORS[row]
    cx = round((xa + (x + w/2 - 268) / 2664 * (xb - xa)) * 5000 / 1900)
    cy = round((ya + (34 if h > 200 else 0)) * 5000 / 1900)
    # Ignore dark ink and highlights. The thresholds are specific to this exposure.
    r, g, _ = np.percentile(photo[cy-22:cy+22, cx-26:cx+26], 60, axis=(0, 1))
    return "dark" if r < 200 else ("mid" if r-g > 20 else "light")


def extract():
    with Image.open(REF / "12.jpg") as original:
        assert original.size == (5000, 5000)
        photo = np.asarray(original.transpose(Image.Transpose.ROTATE_90))
    lines = rectangles()
    keys = []
    # All contiguous groups are constrained to the same physical pitch. Each
    # group's start is solved from measured rect centres minus cumulative widths.
    # This leaves the LCD column, touch bar and left control panel free.
    offsets = {}
    block_samples = {}
    for row, line in enumerate(lines):
        ends = ([1, 5, 9, 13, 15, 16] if row == 0 else
                ([7, 10, 12] if row == 5 else [len(line)-(3 if row == 3 else 4), len(line)]))
        if row == 0:
            groups = ["main", "F1", "F5", "F9", "Home", "Print"]
        elif row == 5:
            groups = ["main", "arrows", "num"]
        else:
            groups = ["main", "num"]
        block = 0
        start = 0.
        for i, (code, rect) in enumerate(zip(ROW_CODES[row].split(), line)):
            x, y, w, h = rect
            u = round((w+6) * 4 / U_PIXELS) / 4
            v = round((h+6) / U_PIXELS)
            if i == ends[block]:
                block += 1
                start = 0.
            group = groups[block]
            local = start + u/2
            start += u
            offsets[code] = group, local
            block_samples.setdefault(group, []).append(x+w/2-local*U_PIXELS)
            keys.append(dict(code=code, row=row, legend=LEGENDS.get(code, code),
                             tone=sample_tone(photo, row, rect), u=u, v=v,
                             x=0., y=0., rect=rect))
    origin = {group: float(np.median(centres)) for group, centres in block_samples.items()}
    # Tie the bottom arrows to the vertical Delete / PgUp / PgDn / Up stack.
    origin["arrows"] = origin["main"] + 14 * U_PIXELS
    origin["Print"] = origin["num"] + 3 * U_PIXELS
    first = origin["main"] + .5 * U_PIXELS
    nav = {"Home": 0, "End": 1, "Delete": 0, "PageUp": 0, "PageDown": 0,
           "ArrowLeft": -1, "ArrowDown": 0, "ArrowRight": 1, "ArrowUp": 0}
    for k in keys:
        group, local = offsets[k["code"]]
        px = origin[group] + local*U_PIXELS
        x, _, w, _ = k["rect"]
        assert abs(px - (x+w/2)) < 6, (k["code"], px, x+w/2)
        centre = MAIN_X + (px - first)*PITCH/U_PIXELS
        if k["code"] in nav:
            centre = NAV_X + PITCH*nav[k["code"]]
        elif group == "num":
            centre = NUM_X + PITCH*(local-.5)
        elif group == "Print":
            centre = NUM_X + PITCH*3
        k["x"] = round(centre, 4)
        y = F_Y if k["row"] == 0 else DIGIT_Y + (k["row"]-1)*PITCH
        k["y"] = round(y + (k["v"]-1)*PITCH/2, 4)
    return keys


def check(keys):
    assert len({k["code"] for k in keys}) == len(keys) == 100
    assert {k["code"] for k in keys if k["tone"] == "dark"} == {
        "Escape", "ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Enter", "NumpadEnter"}
    assert {k["code"] for k in keys if k["v"] == 2} == {"NumpadAdd", "NumpadEnter"}
    assert next(k for k in keys if k["code"] == "Space")["u"] == 6.25
    by = {k["code"]: k for k in keys}
    for a, b in (("Backspace","Delete"), ("Backslash","PageUp"),
                 ("Enter","PageDown"), ("ShiftRight","ArrowUp")):
        l, r = by[a], by[b]
        assert abs(r["x"]-l["x"]-PITCH*(l["u"]+r["u"])/2) < .0001, (a,b)
    assert all(by[c]["x"] == NAV_X for c in ("Home","Delete","PageUp","PageDown","ArrowUp","ArrowDown"))
    assert abs(by["ArrowLeft"]["x"]-by["Fn"]["x"]-PITCH*1.5) < .0001
    for i, k in enumerate(keys):
        assert PITCH*k["u"]/2 < k["x"] < CASE_W - PITCH*k["u"]/2
        assert PITCH*k["v"]/2 < k["y"] < CASE_H - PITCH*k["v"]/2
        for b in keys[:i]:
            assert (abs(k["x"]-b["x"]) >= PITCH*(k["u"]+b["u"])/2-.001 or
                    abs(k["y"]-b["y"]) >= PITCH*(k["v"]+b["v"])/2-.001), (k, b)


if __name__ == "__main__":
    result = extract()
    check(result)
    (HERE / "layout.json").write_text(
        json.dumps({"keys": result}, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    for k in result:
        if k["code"] in ("Escape", "F1", "F5", "F9", "Home", "End", "PrintScreen",
                          "Backquote", "Delete", "NumLock", "ArrowRight", "Numpad0", "Space"):
            print(k["code"], k["x"], k["y"])
