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


berry = "#96384c"
plum = "#783342"
pink = "#cc7584"
light = "#e7e3d4"
frost = "#d3deda"

put(
    "Escape",
    # The red left tile belongs to the cap. The pale right tile carries the legend.
    path("M55 16 L94 15 L95 83 L54 84 Z", "#deded0"),
    path("M56 17 L93 16 L92 29 L56 25 Z", "#d9dacc"),
    path("M56 26 L72 24 L90 35 L93 56 L58 53 Z", "#c3d4cf"),
    path("M56 25 L68 24 L82 35 L60 37 Z", "#d1dad3"),
    rect(14, 50, 40, 33, "#ad354a"),
    line("M14 83 L14 50 L54 49 M14 83 L53 83 L54 50", "#d46b78", 1.05),
    path("M32 46 C22 42 9 38 8 29 C7 19 14 16 21 17 C27 17 30 20 32 24 C34 18 40 16 46 17 C54 18 56 23 54 29 C52 36 44 41 32 46 Z", "#ede4d6", "#dc8f94", 1.1),
    path("M12 27 C12 21 18 19 23 21 C24 22 26 24 28 25 L26 32 L16 32 Z", "#cad9cd"),
    path("M36 23 Q41 18 47 21 Q52 24 49 28 L40 34 L33 32 Z", "#c8d6cb"),
    line("M32 24 Q30 30 32 43", "#b7807f", 1.5),
    line("M56 17 L55 82", "#cd8b91", 1.0),
)

put(
    "Backspace",
    path("M10 15 Q44 10 80 11 L133 12 L138 18 L115 24 L73 23 L28 27 L8 24 Z", "#bfd6d3", extra='opacity=".60"'),
    path("M21 34 Q72 28 99 27 L128 26 L123 30 L109 34 L49 38 L28 39 Z", "#d6c8c1", extra='opacity=".45"'),
    path("M48 46 Q66 43 88 44 L104 42 L114 45 L108 48 L61 51 Z", "#bdd2d1", extra='opacity=".48"'),
    line("M105 55 L121 84 M121 54 L104 85 M124 55 L142 85 M142 54 L124 85", "#9c6a76", 1.8),
    line("M146 55 L163 84 M163 55 L145 85", "#ab5f70", 2.2),
    path("M158 54 L163 52 L168 54 L165 62 L161 64 L157 61 Z", "#9e4057"),
    line("M166 55 Q169 65 182 84 M180 55 Q176 65 162 86", "#a74960", 3.1),
    path("M177 56 L182 52 L184 54 L181 59 Z M179 82 L184 83 L187 87 L180 86 Z", "#a74960"),
)

put(
    "Tab",
    line("M99 57 L98 82 M141 54 L142 82 M104 65 L136 65 M104 76 L136 76", "#96767b", 1.4),
    path("M107 61 L101 65 L108 69 Z M133 72 L139 76 L133 80 Z", "#8c6270"),
)

put(
    "ScrollLock",
    path("M7 15 L19 19 L22 27 L16 30 Z M21 26 L33 19 L39 20 L25 32 Z M20 35 L25 34 L39 48 L29 47 Z M18 36 L21 36 L13 45 L8 46 Z", "#d7ddd4"),
    path("M11 17 L17 20 L19 25 Z M27 43 L33 45 L29 39 Z", "#adbcc2"),
)

def navigation_mark(point_up, color):
    up = path("M18 14 L22 21 L20.2 23 L20.2 28 L28 28 L27 30 L20.1 30 L20.1 34 L28 34 L27 36 L20 36 L19.7 46 L17 48 L16.2 36 L11 36 L11 34 L16.2 34 L16.1 30 L10 30 L10 28 L16.2 28 L16.2 23 L13 23 Z", color)
    return up if point_up else '<g transform="translate(0 62) scale(1 -1)">' + up + "</g>"

put("PageUp", navigation_mark(True, "#e3b8b1"))
put("PageDown", navigation_mark(False, "#c5d6d6"))

def fuzzy_star(x, y, color):
    star = path("M0 -12 L3.2 -4.2 L12 -4.1 L5.1 1.5 L7.4 10 L.1 5.3 L-7.6 10 L-5.4 1.5 L-12 -3.8 L-3.8 -4.5 Z", color)
    return f'<g transform="translate({x} {y}) rotate(-5)">{star}</g>'

for name, x, y, c in (
    ("KeyW", 71, 71, "#bfc8cf"), ("KeyA", 73, 73, "#cedad7"),
    ("KeyS", 77, 70, "#cbd6d8"), ("KeyD", 74, 73, "#cbdad7"),
):
    put(name, fuzzy_star(x, y, c))

def cross(x, y):
    return f'<g transform="translate({x} {y})">' + path("M0 1 L3 0 L7 3.6 L10.5 0 L14 1 L10.1 6 L13.3 9.6 L10.7 11 L6.8 7.8 L3.2 10.8 L0 9.4 L3.8 5.8 Z", "#883744") + "</g>"

put("KeyU", cross(40, 77), cross(58, 77), cross(76, 77))

put(
    "CapsLock",
    line("M138 59 C137 52 138 46 144 44 Q149 43 155 44 Q157 46 156 54", "#70555c", 1.9),
    path("M145 44 Q151 40 155 41 L157 43 L150 44 Z", "#aebbb5"),
    path("M147 83 C143 79 130 75 130 65 C129 58 133 54 138 54 C142 53 145 56 146 60 C148 55 151 53 156 54 C163 55 165 61 163 67 C161 75 153 79 147 83 Z", "#ad3652"),
    path("M146 60 Q143 68 148 79 Q154 76 160 67 Q159 73 153 79 L147 83 Q140 79 135 76 Z", "#a83449"),
    path("M133 62 Q134 57 138 56 L139 58 Q136 59 135 63 Z", "#cc5a6b"),
    ellipse(150, 60.3, 1.4, 2, "#d36a78"),
)

put(
    "Backslash",
    path("M119 55 Q125 54 128 58 Q128 66 133 71 C143 79 141 89 132 93 C125 96 115 95 110 91 C104 87 105 80 109 73 Q115 67 114 62 Q115 57 119 55 Z", "none", "#967281", 1.6),
    line("M131.5 87 Q136 84 133 80", "#b08c98", 1.1),
    line("M124 56 Q119 48 113 44", "#865563", 1.5),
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
    path("M164 64 C163 59 167 54 172 54 C173 49 178 46 183 48 C185 43 192 42 196 46 Q200 48 199 54 C205 54 208 59 207 64 Q207 69 202 70 L170 70 Q165 70 164 66 Z", "#e3e4d7"),
    path("M165 64 Q165 68 171 69 L202 69 L200 71 L170 71 Z", "#d4dacf"),
    path("M174 74 L172 80 L174 82 L176 75 Z M185 73 L183 79 L185 80 L187 74 Z M198 73 L196 79 L198 81 L200 74 Z M179 82 L177 87 L179 88 L180 83 Z M192 81 L190 87 L192 88 L193 82 Z", "#e3c7c0"),
)

put(
    "ShiftLeft",
    path("M68 75 Q69 69 77 70 L91 70 Q94 68 96 66 L99 68 L100 63 L103 66 L108 65 L112 71 L117 71 L120 67 L124 69 L127 64 L130 63 L132 65 L132 70 C142 71 148 76 143 84 Q139 92 127 93 L88 93 Q77 93 78 86 L78 82 Q68 82 68 78 Z", "#ae354d"),
    path("M78 88 Q85 91 98 91 L122 91 Q137 91 144 83 Q141 93 129 94 L88 94 Q79 93 78 91 Z", "#a63c4e"),
    path("M91 66 L96 62 L98 65 L94 67 Z M117 65 L121 62 L124 64 L124 66 Z", "#d6a5a3"),
    path("M160 48 Q170 44 176 48 L214 67 L161 90 Q151 90 152 69 Q153 53 160 48 Z", "#e4d8ca", "#885b66", 1.9),
    path("M161 49 Q168 48 168 65 Q168 81 161 88 Q155 86 154.6 74 Q154.2 59 160 50 Z", "#d9d9d0", "#986676", 1.3),
    line("M169 53 L207 66 M169 63 L189 59 M166 79 L201 68 M173 51 L181 78 M190 58 L193 73", "#956571", 1.5),
)

put(
    "ShiftRight",
    path("M8 23 Q37 31 64 26 L145 23 L156 26 L149 33 L132 36 L98 35 L75 40 L34 33 L10 31 Z", "#b7cbcc", extra='opacity=".70"'),
    path("M10 42 L27 45 L45 44 L83 49 L123 43 L144 45 L140 49 L123 50 L134 52 L107 53 L82 57 L43 55 L14 51 Z", "#c1d2d0", extra='opacity=".72"'),
    path("M50 56 L91 59 L129 55 L124 61 L101 64 L70 65 L57 61 Z", "#b3c7cb", extra='opacity=".62"'),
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
    path("M58 65 L64 54 L69 44 L75 51 L96 54 L104 47 L109 61 L113 73 L95 82 L85 85 L70 78 Z", "#b53750", "#e6a9a6", 2.2),
    path("M65 57 L69 49 L72 55 Z M100 55 L104 51 L106 58 Z", "#e4a2a0"),
    line("M67 63 Q71 60 74 64 M99 63 Q102 60 105 65", "#e3a49e", 1.35),
    path("M79 65 Q82 62 84 64 L84 67 L81 69 L79 68 Z M96 65 Q99 63 100 66 L100 69 L98 71 L95 69 Z", "#e5aba1"),
    path("M87 68 Q89 67 92 69 L90 72 Z", "#eab0a4"),
    line("M89 72 Q88 76 85 74 M90 72 Q91 76 93 74", "#e3a299", 1.2),
    ellipse(74.5, 71.8, 2.1, 1.15, "#d98686"), ellipse(101, 73.3, 2.0, 1.0, "#d98686"),
)

def note_frame():
    return "".join((
        path("M9 15 L87 15 L90 88 L11 88 L8 85 Z", "#c5d3cf"),
        path("M13 17 L85 17 L86 83 L13 84 Z", "#ccd7d1"),
        path("M19 23 L80 23 L81 75 L19 76 Z", "#dedbd1"),
        line("M13 81 L84 80 M12 21 L85 22", "#bdcecf", 1.4),
        path("M27 9 L39 7 L39.5 22 L37 24 L26 24 L25.5 21 Z", "#d6cbc7", "#bbaaad", 1.0),
        path("M29 11 L36 10 L36 18 L30 18 Z", "#e5ded2"),
        line("M30 19 L30 21 L37 20", "#bca4a7", 1),
    ))

put(
    "ArrowUp", note_frame(),
    path("M21 40 L75 41 L68 48 L65 51 L67 62 L62 61 L46 66 L25 50 Z", "#e4dbcf", "#9a6972", 1.75),
    path("M22 41 L61 51 L66 60 L47 58 L30 47 Z", "#b58087"),
    line("M23 42 L55 48 L67 51 M45 65 L56 55 L65 61", "#a36e78", 1.3),
)

put(
    "ArrowLeft", note_frame(),
    path("M22 47 C22 37 34 34 46 35 C58 35 66 39 66 47 C67 55 60 60 52 63 Q43 65 35 62 L23 68 L25 57 Q21 52 22 47 Z", "none", "#936b77", 1.75),
    line("M30 49 L58 49", "#ac7c87", 1.65),
    ellipse(35, 50.3, 1.7, 1.65, "#a67b83"), ellipse(44, 50.3, 1.7, 1.65, "#a67b83"), ellipse(54, 50.3, 1.7, 1.65, "#a67b83"),
)

put(
    "ArrowDown", note_frame(),
    path("M49 70 C44 67 29 58 27 50 C24 43 26 38 33 37 C39 35 44 37 49 42 C53 37 58 36 64 37 C72 38 74 44 72 50 C70 59 56 67 49 70 Z", "none", "#9c727d", 2.0),
)

put(
    "ArrowRight",
    path("M28 81 Q25 59 30 51 C33 44 39 42 46 42 L46 47 C39 46 35 49 33 55 Q30 64 32 81 Z M61 44 Q72 47 73 57 L75 81 L70.5 82 L68.8 59 Q68 51 59 48 Z", "#303b50"),
    path("M47 21 L54 33 L68 38 L54 45 L48 56 L41 45 L26 39 L41 33 Z", "#d5dcd3"),
    path("M47 22 L49 36 L55 41 L48 53 L42 45 L31 40 L42 35 Z", "#dce1d7", extra='opacity=".55"'),
)

put(
    "Unidentified",
    # Red novelty cap with a small dark-and-cream standing motif. The engraving
    # does not identify this as any particular object or firmware function.
    path("M12 88 L18 58 L26 50 L32 56 L39 80 L43 90 Z", "#742433"),
    path("M15 88 L20 66 L32 64 L37 87 Z", "#50252d"),
    path("M19 66 L21 62 L31 62 L32.5 66 Z", "#d8c8ba"),
    path("M20 60 L21 53 L25 50 L29 57 L30 61 Z", "#88313d"),
    path("M14 87 L40 86 L41 90 L14 90 Z", "#5a2530"),
    ellipse(21, 87.5, 1.7, .9, "#a94b5b"), ellipse(29, 87.5, 1.7, .9, "#a94b5b"),
    path("M39 29 L61 25 L85 26 L91 30 L86 86 L68 92 L43 89 Z", "#69313b"),
    path("M40 31 L56.5 29 L62 89.5 L45 88.7 Z", "#d9c9bf"),
    path("M41 32 L44.5 32 L48.8 87.4 L45.3 87.8 Z", "#e7d9c9"),
    path("M56 28 L83 29 L79 88 L62 91 Z", "#333b3d"),
    path("M61 29 L80 29 L76 85 L64 88 Z", "#283235"),
    path("M82 29 L88 31 L89 84 L78 88 Z", "#262a2d"),
    path("M55 27 L61 24 L83 24.5 L88 28 L81 30 L57 29 Z", "#3b3034"),
    ellipse(66.5, 59.5, 2.0, 1.1, "#bfcbc3"),
)

for key, value in motifs.items():
    ElementTree.fromstring("<g>" + value + "</g>")

Path(__file__).with_name("motifs.json").write_text(
    json.dumps(motifs, ensure_ascii=False, indent=2), encoding="utf-8"
)
