"""(Same palette as theme.js in the glass extensions.) Colour themes for the whole desktop: one palette, every part recoloured from its violet original.

The sources stay violet (the original Mor look). Each part runs its colours through recolor():
colours in the violet family turn to the chosen theme's hue (or to grey); everything else (white
text, red warnings, green status) is left alone. The JS twin is theme.js in
each extension, and glassfiles/tint.py in Glass Files; keep the three identical.

The chosen theme lives in ~/.config/tema/current.json; the extensions and Glass Files watch it.
"""
import colorsys
import json
import os
import re
from pathlib import Path

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "tema" / "current.json"
BASE_HUE = 258  # the original violet

# hue: degrees; sat: saturation factor (0 = greyscale); lum: lightness factor for accent colours,
# so white text stays readable on light hues like turquoise; icon_*: the Papirus icons, which
# need their own hue and a darker, fuller tone (cyan at violet's lightness looks washed out).
THEMES = {
    "turkuaz": {"hue": 178, "sat": 1.0, "lum": 0.62, "accent": "teal", "label": "Turquoise",
                "icon_hue": 176, "icon_lum": 0.68, "icon_sat": 0.08},
    "yesil": {"hue": 150, "sat": 0.85, "lum": 0.70, "accent": "green", "label": "Green",
              "icon_hue": 148, "icon_lum": 0.70, "icon_sat": 0.06},
    "mavi": {"hue": 215, "sat": 1.0, "lum": 0.90, "accent": "blue", "label": "Blue",
             "icon_hue": 216, "icon_lum": 0.82, "icon_sat": 0.04},
    "mor": {"hue": 258, "sat": 1.0, "lum": 1.0, "accent": "purple", "label": "Violet",
            "icon_hue": 265, "icon_lum": 1.0, "icon_sat": 0.0},
    "cam": {"hue": 220, "sat": 0.75, "lum": 1.0, "accent": "blue", "label": "Glass", "round": True,
            "icon_hue": 220, "icon_lum": 0.85, "icon_sat": 0.0},
    "gri": {"hue": 0, "sat": 0.0, "lum": 0.85, "accent": "slate", "label": "Grey",
            "icon_hue": 0, "icon_lum": 0.9, "icon_sat": 0.0},
    # Smoke: dark smoked glass, amber accent, blur transitions in the shell (2026-11-01). Shares
    # cam's rounded shapes; its own extras where it has them, cam's ("base") elsewhere.
    "fume": {"hue": 28, "sat": 0.95, "lum": 0.9, "accent": "orange", "label": "Smoke", "round": True,
             "base": "cam", "icon_hue": 28, "icon_lum": 0.8, "icon_sat": 0.0},
    # iOS 27: Liquid Glass in the shell (lensing, specular rim, clear glass), iOS system blue
    # #0A84FF; cam's shapes and extras underneath (2026-11-27).
    "ios": {"hue": 211, "sat": 1.0, "lum": 1.0, "accent": "blue", "label": "iOS", "round": True,
            "liquid": True, "base": "cam", "icon_hue": 211, "icon_lum": 0.9, "icon_sat": 0.0},
}
ALIASES = {"ios27": "ios", "liquid": "ios", "glass": "cam", "frosted": "cam", "smoke": "fume", "füme": "fume", "duman": "fume", "turquoise": "turkuaz", "green": "yesil", "yeşil": "yesil", "blue": "mavi", "purple": "mor",
           "violet": "mor", "grey": "gri", "gray": "gri", "siyah": "gri", "beyaz": "gri", "mono": "gri"}


def current():
    try:
        p = json.loads(CONFIG.read_text())
        return {**THEMES[p["name"]], "name": p["name"]}
    except (OSError, ValueError, KeyError):
        return {**THEMES["mor"], "name": "mor"}


def recolor(r, g, b, p=None):
    """0..255 in, 0..255 out."""
    p = p or current()
    if p["name"] == "mor":
        return r, g, b
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    deg = h * 360
    if s < 0.08 or not 225 <= deg <= 300:
        return r, g, b
    accent = s >= 0.3 and 0.35 <= l <= 0.85
    if p["sat"] == 0:
        s2, h2 = 0.0, h
    else:
        h2 = ((deg + p["hue"] - BASE_HUE) % 360) / 360
        s2 = min(1.0, s * p["sat"])
    l2 = l * p["lum"] if accent else l
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h2, l2, s2))


_HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_RGBA = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(,\s*[\d.]+\s*)?\)")


def recolor_css(text, p=None):
    p = p or current()
    if p["name"] == "mor":
        return text

    def hex_(m):
        v = m.group(1)
        if len(v) == 3:
            v = "".join(c * 2 for c in v)
        r, g, b = recolor(*(int(v[i:i + 2], 16) for i in (0, 2, 4)), p)
        return f"#{r:02x}{g:02x}{b:02x}"

    def rgba(m):
        r, g, b = recolor(int(m.group(1)), int(m.group(2)), int(m.group(3)), p)
        a = m.group(4)
        return f"rgba({r}, {g}, {b}{a.rstrip()})" if a else f"rgb({r}, {g}, {b})"
    return _RGBA.sub(rgba, _HEX.sub(hex_, text))
