from __future__ import annotations


BORDER_COLORS = {"red", "pink", "purple", "blue", "green", "white", "black", "none"}
TEXT_PACKS = {"minimal", "cyber_neon", "hot_pink", "blood_red", "blackmetal", "ghost", "glitch", "pulse_alert"}
TEXT_FONTS = {"Orbitron", "Rajdhani", "Bebas Neue", "Share Tech Mono"}
TEXT_WEIGHTS = {"regular", "medium", "semibold", "bold", "black"}
TEXT_EFFECTS = {"none", "pulse", "flicker", "glitch"}
TEXT_STROKES = {"none", "thin", "medium", "thick"}
CENSOR_STYLES = {"mosaic", "blur", "solid", "reverse", "image"}
SHAPES = {"box", "rounded", "ellipse"}


def _validate_choice(value: str, allowed: set[str], default: str) -> str:
    return value if value in allowed else default


def validate_border_color(value: str) -> str:
    return _validate_choice(value, BORDER_COLORS, "red")


def validate_text_pack(value: str) -> str:
    return _validate_choice(value, TEXT_PACKS, "minimal")


def validate_text_font(value: str) -> str:
    return _validate_choice(value, TEXT_FONTS, "Orbitron")


def validate_text_weight(value: str) -> str:
    return _validate_choice(value, TEXT_WEIGHTS, "regular")


def validate_text_effect(value: str) -> str:
    return _validate_choice(value, TEXT_EFFECTS, "none")


def validate_text_stroke(value: str) -> str:
    return _validate_choice(value, TEXT_STROKES, "none")


def label_shape(value: str) -> str:
    labels = {"box": "Box", "rounded": "Rounded", "ellipse": "Ellipse"}
    return labels.get(value, value.title())

