"""Rebuild the native hit map and the millimetre centres used by the 3D scene."""
import json
from pathlib import Path


PITCH = 19.05
ROWS = [
    'Escape Digit1 Digit2 Digit3 Digit4 Digit5 Digit6 Digit7 Digit8 Digit9 Digit0 Minus Equal Backspace:2',
    'Tab:1.5 KeyQ KeyW KeyE KeyR KeyT KeyY KeyU KeyI KeyO KeyP BracketLeft BracketRight Backslash:1.5',
    'CapsLock:1.75 KeyA KeyS KeyD KeyF KeyG KeyH KeyJ KeyK KeyL Semicolon Quote Enter:2.25',
    'ShiftLeft:2.25 KeyZ KeyX KeyC KeyV KeyB KeyN KeyM Comma Period Slash ShiftRight:2.75',
    'ControlLeft:1.25 MetaLeft:1.25 AltLeft:1.25 Space:6.25 AltRight:1.25 ContextMenu:1.25 ControlRight:1.25 Fn:1.25',
]


def layout():
    keys = []
    for row, parts in enumerate(ROWS):
        offset = 0
        z = (row - 2) * PITCH + 2
        for part in parts.split():
            code, _, width = part.partition(':')
            units = float(width or 1)
            x = (offset + units / 2 - 7.5) * PITCH
            keys.append(dict(code=code, row=row, u=units, centerXmm=round(x, 4),
                             centerZmm=round(z, 4), x=round(25 + offset * 76),
                             y=round(62 + row * 76), w=round(units * 76 - 2), h=74))
            offset += units
        assert offset == 15
    return dict(width=1192, height=484, frames=7, pitchMm=PITCH, plateYmm=-3, keys=keys)


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[1] / 'builds/stock-frost/layout.json'
    path.write_text(json.dumps(layout(), indent=2) + '\n', encoding='utf-8')
