"""Hand-drawn NUT65CU cap motifs, in face coordinates (100 px per key unit)."""

import json
from pathlib import Path
from xml.etree import ElementTree


def path(d, fill, stroke=None, width=None, extra=""):
    attrs = f'd="{d}" fill="{fill}"'
    if stroke:
        attrs += f' stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"'
    return f'<path {attrs} {extra}/>'


def line(d, color, width=1.5, extra=""):
    return path(d, "none", color, width, extra)


def rect(x, y, w, h, color, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def ellipse(x, y, rx, ry, color):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{color}"/>'


motifs = {}


def put(code, *marks):
    motifs[code] = "".join(marks)


red = "#c8364b"
white = "#fffafa"
blue = "#d5e4f2"

put(
    "Escape",
    rect(55, 18, 38, 65, white),
    path("M55 18 L93 49 H55 Z",blue),
    line("M55 50 H16 V82 H55", "#ffa5aa",1.5),
    path("M32 46 C18 40 8 35 8 25 C8 14 25 12 31 22 L30 28 L32 32 L30 35 Z M33 46 L33 35 L35 32 L33 28 L33 22 C39 12 55 14 55 25 C55 35 45 40 33 46Z",white),
)

put(
    "Backspace",
    path("M10 15 Q44 10 80 11 L133 12 L138 18 L115 24 L73 23 L28 27 L8 24 Z", "#bfd7eb", extra='opacity=".60"'),
    path("M21 34 Q72 28 99 27 L128 26 L123 30 L109 34 L49 38 L28 39 Z", "#cbdfef", extra='opacity=".45"'),
    path("M48 46 Q66 43 88 44 L104 42 L114 45 L108 48 L61 51 Z", "#cbdfef", extra='opacity=".48"'),
    line("M105 55 L121 84 M121 54 L104 85 M124 55 L142 85 M142 54 L124 85", "#9c6a76", 1.8),
    line("M146 55 L163 84 M163 55 L145 85", "#ab5f70", 2.2),
    path("M158 54 L163 52 L168 54 L165 62 L161 64 L157 61 Z", "#9e4057"),
    line("M166 55 Q169 65 182 84 M180 55 Q176 65 162 86", "#bb354b", 3.1),
    path("M177 56 L182 52 L184 54 L181 59 Z M179 82 L184 83 L187 87 L180 86 Z", "#bb354b"),
)

put(
    "Tab",
    line("M99 57 L98 82 M141 54 L142 82 M104 65 L136 65 M104 76 L136 76", "#96767b", 1.4),
    path("M107 61 L101 65 L108 69 Z M133 72 L139 76 L133 80 Z", "#8c6270"),
)

# R4 winged envelope, R2 ice cream and R1 lollipop. Outlines are measured
# in the print's local 100 x 100 coordinates, independent of the key wells.
put(
    "Insert",
    line("M16 49 L63 26 L80 52 L33 75 Z M16 49 Q31 52 46 51 Q56 42 63 26 M33 75 Q38 61 46 51 Q65 49 80 52", white, 1.85),
    path("M43 48 Q47 45 51 48 Q53 51 49 54 Q44 57 42 53 Q41 51 43 48 Z", white),
    line("M18 62 C12 62 15 56 10 60 C2 64 3 71 9 67 Q9 71 14 68 Q14 71 21 66 M74 36 C79 33 72 29 79 27 C89 22 92 27 86 30 Q89 32 83 34 Q83 38 76 39", white, 1.8),
    line("M11 23 Q14 28 18 29 Q15 32 14 36 Q11 32 8 31 Q11 27 11 23Z M81 69 Q83 74 87 76 Q82 78 80 82 Q79 78 75 75 Q79 73 81 69Z M67 76 Q68 78 70 79 L67 82 L64 79 Z", white, 1.55),
)

put(
    "PageUp",
    line("M30 51 L21 25 Q22 21 25 23 L37 48 M36 37 L37 19 C37 16 42 16 42 19 L41 35", red, 1.9),
    line("M23 27 L28 28 M25 33 L31 33 M27 39 L33 39 M29 45 L35 45 M37 23 L42 25 M37 29 L41 31", red, 1.45),
    line("M38 49 C32 42 37 33 47 33 C54 33 63 33 65 40 M38 44 C39 37 46 35 47 40 Q47 48 50 46 C52 45 49 37 53 38 C56 37 55 43 59 41 C64 39 66 43 60 50 M53 33 C59 28 71 29 74 37 M63 44 Q64 38 72 40 Q81 41 80 49",red,1.9),
    path("M62 39 Q66 34 72 36 Q81 33 81 39 Q88 39 86 44 Q78 43 74 40 Q69 40 62 39 Z",red),
    line("M30 50 Q54 55 81 49 C83 67 77 70 64 72 Q63 79 66 82 C77 85 78 90 57 90 C36 90 37 85 48 82 Q50 76 48 72 C36 71 29 67 30 50 Z",red,2.05),
    line("M35 57 Q37 65 41 66 M44 67 L45 67 M77 57 Q76 61 72 64 M48 86 Q55 87 64 86",red,1.35),
    ellipse(70,45,1.1,1.2,red), ellipse(75,46,1.2,1.15,red),
)

put(
    "PageDown",
    line("M52 54 L66 87 M55 53 L69 86", white, 2.5),
    line("M44 35 C49 37 52 31 49 28 C44 22 36 27 36 34 C36 45 51 48 57 38 C65 26 53 15 42 17 C25 19 23 39 33 47 C45 57 65 51 69 35 C72 19 58 9 44 9 C28 9 17 20 19 35 C20 47 35 59 51 55", white, 3.9),
    line("M54 58 C66 39 84 50 77 59 Q72 66 55 62 C48 76 28 80 30 66 C31 56 42 57 53 59 M52 62 Q50 70 45 79 M55 61 Q68 67 81 69",white,3.8),
    ellipse(54,60,5,4.4,white),
)

def fuzzy_star(x, y, color):
    star = path("M0 -12 L3.2 -4.2 L12 -4.1 L5.1 1.5 L7.4 10 L.1 5.3 L-7.6 10 L-5.4 1.5 L-12 -3.8 L-3.8 -4.5 Z", color)
    return f'<g transform="translate({x} {y}) rotate(-5)">{star}</g>'

for name, x, y, c in (
    ("KeyW", 71, 71, "#c8d9ef"), ("KeyA", 73, 73, "#fafafa"),
    ("KeyS", 77, 70, "#fafafa"), ("KeyD", 74, 73, "#fafafa"),
):
    put(name, fuzzy_star(x, y, c))

def cross(x, y):
    return f'<g transform="translate({x} {y})">' + path("M0 1 L3 0 L7 3.6 L10.5 0 L14 1 L10.1 6 L13.3 9.6 L10.7 11 L6.8 7.8 L3.2 10.8 L0 9.4 L3.8 5.8 Z", "#883744") + "</g>"

put("KeyU", cross(40, 77), cross(58, 77), cross(76, 77))

put(
    "CapsLock",
    line("M138 59 C137 52 138 46 144 44 Q149 43 155 44 Q157 46 156 54", "#70555c", 1.9),
    path("M145 44 Q151 40 155 41 L157 43 L150 44 Z", "#aebbb5"),
    path("M147 83 C143 79 130 75 130 65 C129 58 133 54 138 54 C142 53 145 56 146 60 C148 55 151 53 156 54 C163 55 165 61 163 67 C161 75 153 79 147 83 Z", "#ca334b"),
    path("M146 60 Q143 68 148 79 Q154 76 160 67 Q159 73 153 79 L147 83 Q140 79 135 76 Z", "#a83449"),
    path("M133 62 Q134 57 138 56 L139 58 Q136 59 135 63 Z", "#cc5a6b"),
    ellipse(150, 60.3, 1.4, 2, "#d36a78"),
)

put(
    "Backslash",
    path("M119 55 Q125 54 128 58 Q128 66 133 71 C143 79 141 89 132 93 C125 96 115 95 110 91 C104 87 105 80 109 73 Q115 67 114 62 Q115 57 119 55 Z", "none", "#b33751", 1.6),
    line("M131.5 87 Q136 84 133 80", "#b33751", 1.1),
    line("M124 56 Q119 48 113 44", "#b33751", 1.5),
    path("M104 47 Q111 41 120 46 L125 54 Q111 57 103 52 Z", "#b14660"),
    path("M106 50 Q114 47 121 51", "none", "#cb7180", 1),
)

# The text in this roughly 20 px physical sticker is illegible in the source.
# Three narrow clusters retain its ink rhythm without asserting an inscription.
put(
    "KeyB",
    path("M10 77 Q16 70 33 71 L73 70 Q85 71 87 75 Q87 81 79 83 L22 84 Q13 84 10 81 Z", "#e0d6c9"),
    path("M15 77 Q25 71 39 73 L79 72 L83 75 L78 78 L31 79 Z", "#e9dece"),
    path("M17 79 L18 76 L20 76 L20.5 73 L22.5 73 L23 75 L25 74 L26 75 L27 74 L28 77 L30 75 L31 75 L33 78 L33 79 Z M36 74 L38 74 L38 78 L40 75 L42 75 L43 77 L44 74 L46 74 L46 78 L47 76 L48 75 L50 77 L50 80 L36 80 Z M54 76 L55 74 L60 74 L61 76 L63 75 L65 76 L67 75 L69 76 L70 74 L72 75 L74 74 L77 75 L78 73 L79 74 L79 78 L76 80 L74 78 L66 79 L58 80 L54 79 Z", "#aa7277"),
)

put(
    "Enter",
    path("M164 64 C163 59 167 54 172 54 C173 49 178 46 183 48 C185 43 192 42 196 46 Q200 48 199 54 C205 54 208 59 207 64 Q207 69 202 70 L170 70 Q165 70 164 66 Z", "#fffafa"),
    path("M165 64 Q165 68 171 69 L202 69 L200 71 L170 71 Z", "#fffafa"),
    path("M174 74 L172 80 L174 82 L176 75 Z M185 73 L183 79 L185 80 L187 74 Z M198 73 L196 79 L198 81 L200 74 Z M179 82 L177 87 L179 88 L180 83 Z M192 81 L190 87 L192 88 L193 82 Z", "#fffafa"),
)

put(
    "ShiftLeft",
    path("M68 75 Q69 69 77 70 L91 70 Q94 68 96 66 L99 68 L100 63 L103 66 L108 65 L112 71 L117 71 L120 67 L124 69 L127 64 L130 63 L132 65 L132 70 C142 71 148 76 143 84 Q139 92 127 93 L88 93 Q77 93 78 86 L78 82 Q68 82 68 78 Z", "#ca334b"),
    path("M78 88 Q85 91 98 91 L122 91 Q137 91 144 83 Q141 93 129 94 L88 94 Q79 93 78 91 Z", "#a63c4e"),
    path("M91 66 L96 62 L98 65 L94 67 Z M117 65 L121 62 L124 64 L124 66 Z", "#d6a5a3"),
    path("M160 48 Q170 44 176 48 L214 67 L161 90 Q151 90 152 69 Q153 53 160 48 Z", "#e4d8ca", "#885b66", 1.9),
    path("M161 49 Q168 48 168 65 Q168 81 161 88 Q155 86 154.6 74 Q154.2 59 160 50 Z", "#d9d9d0", "#986676", 1.3),
    line("M169 53 L207 66 M169 63 L189 59 M166 79 L201 68 M173 51 L181 78 M190 58 L193 73", "#956571", 1.5),
)

put(
    "ShiftRight",
    path("M8 23 Q37 31 64 26 L145 23 L156 26 L149 33 L132 36 L98 35 L75 40 L34 33 L10 31 Z", "#c0d7ed", extra='opacity=".70"'),
    path("M10 42 L27 45 L45 44 L83 49 L123 43 L144 45 L140 49 L123 50 L134 52 L107 53 L82 57 L43 55 L14 51 Z", "#c0d7ed", extra='opacity=".72"'),
    path("M50 56 L91 59 L129 55 L124 61 L101 64 L70 65 L57 61 Z", "#c0d7ed", extra='opacity=".62"'),
    path("M13 10 L20 12 L24 18 L15 16 Z M30 17 L37 15 L36 23 L32 25 Z M143 49 L149 43 L147 53 Z M153 49 L157 50 L155 55 L152 54 Z M134 60 L138 59 L140 66 L137 67 Z", "#ac9398"),
    path("M151 68 L156 83 L142 76 Z", "#dec7c0", "#ac8995", 1.35),
    line("M147 72 L153 78 M144 75 L150 76 M149 70 Q151 65 150 63 M153 68 L157 62", "#ab8790", 1.15),
    ellipse(142, 54, 1.1, 1.5, "#b59197"),
)

put(
    "MetaLeft",
    path("M33 29 L47 15 L62 29 L47 43 Z", "#c4d1ca", extra='opacity=".85"'),
    path("M44 27 L50 25 L54 29 L48 32 Z", "#d5dcd5"),
    rect(66.5, 25, 24.5, 22, "#bac6c7"), rect(38, 49, 25, 20, "#c3c9c8"),
    rect(66, 49, 25, 20, "#c1cfd0"),
    path("M39 50 L63 50 L60 56 L39 57 Z M66 26 L89 26 L88 30 L66 31 Z", "#cbd1cf", extra='opacity=".65"'),
    line("M31 63 C22 62 12 65 12 69 C13 74 23 75 31 75 Q43 75 48 78 Q53 82 60 79 Q64 78 68 80 C73 86 80 83 76 79 Q71 72 77 72 Q81 73 85 75 Q90 77 95 73 Q99 70 107 71 C116 70 121 66 116 64 Q112 62 95 64", "#9c6e75", 1.65),
    ellipse(26, 70, 1.65, 1.0, "#9c6e75"), ellipse(37, 80.4, 2.2, 1.2, "#a4777b"),
    line("M100 68 L107 67", "#a4777b", 1),
)

put(
    "Space",
    line("M51 58.5 L380 58.5", "#91676f", 1.25),
    line("M61 45 L76 73 M61 72 L76 45 M109 44 L121 72 M109 73 L122 45", "#7f5264", 1.15),
    path("M66 59 L71 45 L76 59 L71 72 Z M74 59 L81 42 L87 59 L81 74 Z M85 59 L91 46 L97 59 L91 71 Z M95 59 L102 43 L108 59 L102 74 Z M105 59 L111 45 L116 59 L111 72 Z", "#a6324d"),
    path("M76 60 L81 48 L81 67 Z M97 61 L102 46 L102 68 Z", "#b13c53"),
    path("M443 42 C443 30 448 24 455 24 C463 24 468 31 469 41 C470 51 464 58 457 59 C448 59 443 52 443 42 Z", "none", "#82606b", 1.8),
    ellipse(450, 37.5, 1.05, 2.5, "#86626d"), ellipse(460.8, 36.8, 1.05, 2.35, "#86626d"),
    line("M449 44 Q456 58 464 43", "#86626d", 1.65),
    path("M442 55 C437 53 433 49 434 44 C435 39 439 40 440 43 C442 38 447 40 447 44 C448 48 445 53 442 55 Z M467 37 C462 33 458 30 459 26 C459 22 464 22 466 25 C469 21 473 22 473 27 Q473 31 467 37 Z", "#ab3750"),
)

put(
    "Fn",
    path("M58 65 L64 54 L69 44 L75 51 L96 54 L104 47 L109 61 L113 73 L95 82 L85 85 L70 78 Z", "#d94056", "#fffafa", 2.2),
    path("M65 57 L69 49 L72 55 Z M100 55 L104 51 L106 58 Z", "#fffafa"),
    line("M67 63 Q71 60 74 64 M99 63 Q102 60 105 65", "#fffafa", 1.35),
    path("M79 65 Q82 62 84 64 L84 67 L81 69 L79 68 Z M96 65 Q99 63 100 66 L100 69 L98 71 L95 69 Z", "#fffafa"),
    path("M87 68 Q89 67 92 69 L90 72 Z", "#fffafa"),
    line("M89 72 Q88 76 85 74 M90 72 Q91 76 93 74", "#fffafa", 1.2),
    ellipse(74.5, 71.8, 2.1, 1.15, "#d98686"), ellipse(101, 73.3, 2.0, 1.0, "#d98686"),
)

def note_frame():
    return "".join((
        rect(10, 22, 80, 67, blue),
        rect(16, 29, 68, 49, "#fbfaf8"),
        line("M34 20 V30 H46 V23 M33 15 H43 V28 H33 Z", "#dc8796", 1.1),
    ))

put(
    "ArrowUp", note_frame(),
    line("M23 48 L78 48 L70 56 V67 L58 65 L49 69 Z M23 48 L70 56 M23 48 L64 61 L58 65 M64 61 L70 67",red,1.8),
)

def heart(x):
    return path(f"M{x} 55 c-1.3 -1 -3.6 -2.1 -3.6 -3.5 c0 -1.6 2.3 -2.7 3.6 -1 c1.3 -1.7 3.6 -.6 3.6 1 c0 1.4 -2.3 2.5 -3.6 3.5z", red)

put(
    "ArrowLeft", note_frame(),
    line("M31 61 C17 49 32 38 49 38 C63 38 74 43 74 52 C74 60 61 68 43 65 L29 71 Z",red,1.85),
    *(heart(x) for x in (37,45.5,54,62.5)),
)

put(
    "ArrowDown", note_frame(),
    path("M57 36 L61 49 L76 54 L62 61 L60 74 L46 66 L30 69 L36 56 L28 44 L45 46 Z",red),
)

put(
    "ArrowRight", note_frame(),
    line("M50 69 C44 66 25 57 25 48 C25 37 41 34 50 43 C59 34 75 37 75 48 C75 57 56 66 50 69 Z",red,2.15),
)

for key, value in motifs.items():
    ElementTree.fromstring("<g>" + value + "</g>")

Path(__file__).with_name("motifs.json").write_text(
    json.dumps(motifs, ensure_ascii=False, indent=2), encoding="utf-8"
)
