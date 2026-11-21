#!/usr/bin/env python3
"""Writes palette/default.json, palette/autumn.json and palette/night.json (256 swatches each).

The first swatches carry semantic names used by the generators; the rest are named ramps so the
atlas is full and stable. Hand-tuned values, no third-party palette copied.
Usage: python -I tools/make_palettes.py
"""

from __future__ import annotations

import colorsys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# name: (top, bottom) — top is the lit end of the vertical gradient.
NAMED = {
    "stone_light": ("#c9c3b6", "#a59d8e"),
    "stone_mid": ("#9e978a", "#7c7466"),
    "stone_dark": ("#6f685e", "#4e4943"),
    "adobe_light": ("#e2b98f", "#c79a70"),
    "adobe_mid": ("#c9956a", "#a8764f"),
    "adobe_dark": ("#9c6a47", "#7a4f33"),
    "plaster_white": ("#f1ece0", "#d8d0bf"),
    "tile_red": ("#c0573a", "#97402a"),
    "tile_dark": ("#8e3d2a", "#6c2d1f"),
    "wood_light": ("#c79c68", "#a47c4e"),
    "wood_mid": ("#9b7047", "#7a5536"),
    "wood_dark": ("#6b4a30", "#4f3622"),
    "wood_bark": ("#5e4634", "#433226"),
    "wood_grey": ("#9a9286", "#777064"),
    "leaf_light": ("#9cc45a", "#78a043"),
    "leaf_mid": ("#6f9e3f", "#557d30"),
    "leaf_dark": ("#4c7432", "#385826"),
    "pine_mid": ("#3f6f4a", "#2f5639"),
    "pine_dark": ("#2e5238", "#213d2a"),
    "eucalyptus_leaf": ("#8fae9b", "#6e8f7c"),
    "eucalyptus_bark": ("#c9bba3", "#a89878"),
    "quenua_leaf": ("#7a8f4c", "#5e7139"),
    "quenua_bark": ("#b0623e", "#8a4a2d"),
    "grass_dry": ("#d6bf72", "#b39b52"),
    "grass_mid": ("#a9b25a", "#879043"),
    "moss": ("#7d9a4a", "#617a37"),
    "soil": ("#8c6a48", "#6c5036"),
    "soil_dark": ("#634a34", "#4a3726"),
    "path_dirt": ("#b89670", "#977653"),
    "sand": ("#e0cc9a", "#c4ad7a"),
    "water": ("#5ea3c4", "#3f84a6"),
    "water_deep": ("#3c7596", "#2a5a76"),
    "metal_dark": ("#4c4f55", "#34363b"),
    "metal_light": ("#a4a9b1", "#7f858e"),
    "iron": ("#5b534c", "#403a35"),
    "rope": ("#c8ad7c", "#a58c5e"),
    "canvas": ("#e5d7b5", "#c6b691"),
    "cloth_red": ("#b8473d", "#90342d"),
    "cloth_blue": ("#4b6f9e", "#38557b"),
    "cloth_ochre": ("#d2a03c", "#ad802a"),
    "cloth_green": ("#5d8a5a", "#466c44"),
    "fire_core": ("#ffe08a", "#ffb43c"),
    "fire_outer": ("#f2793a", "#d45626"),
    "ash": ("#7d7872", "#5f5b56"),
    "glow_warm": ("#ffe6a8", "#f6c76a"),
    "flower_red": ("#d9534f", "#b33d3a"),
    "flower_yellow": ("#f2c94c", "#d8ac2f"),
    "flower_purple": ("#9b6bc0", "#7a51a0"),
    "flower_white": ("#f5f1e6", "#ddd6c4"),
    "mushroom_cap": ("#c45a3c", "#9e4329"),
    "mushroom_stem": ("#efe4cf", "#d3c5aa"),
    "terracotta": ("#c67a4e", "#a35f39"),
    "ceramic_cream": ("#eadcc0", "#cbbb9b"),
    "paper": ("#f3ead2", "#d9cdad"),
    "ink": ("#3b3a45", "#26252e"),
    "straw": ("#dcc07a", "#bb9f58"),
    "food_bread": ("#d4a05a", "#b07f3c"),
    "black": ("#2a2a2e", "#1c1c20"),
    "white": ("#f7f5ef", "#e3e0d6"),
}


def ramps() -> list[tuple[str, str, str]]:
    out = []
    for h in range(12):
        for s, l in (
            (0.35, 0.78),
            (0.45, 0.62),
            (0.5, 0.46),
            (0.5, 0.32),
            (0.25, 0.70),
            (0.25, 0.50),
            (0.2, 0.36),
            (0.15, 0.24),
            (0.6, 0.70),
            (0.65, 0.55),
            (0.7, 0.40),
            (0.4, 0.86),
            (0.1, 0.80),
            (0.1, 0.60),
            (0.1, 0.42),
            (0.3, 0.28),
        ):
            r, g, b = colorsys.hls_to_rgb(h / 12, l, s)
            r2, g2, b2 = colorsys.hls_to_rgb(h / 12, l * 0.8, s)
            out.append((f"ramp_h{h:02d}_l{round(l * 100):02d}_s{round(s * 100):02d}", _hex(r, g, b), _hex(r2, g2, b2)))
    for k in range(16):
        l = 0.08 + k * 0.058
        out.append((f"grey_{k:02d}", _hex(l, l, l), _hex(l * 0.85, l * 0.85, l * 0.85)))
    return out


def _hex(r: float, g: float, b: float) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c * 255))):02x}" for c in (r, g, b))


def shift(hexc: str, hue: float, sat: float, light: float) -> str:
    r, g, b = (int(hexc[i : i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return _hex(*colorsys.hls_to_rgb((h + hue) % 1.0, max(0, min(1, l * light)), max(0, min(1, s * sat))))


def build(name: str, hue: float = 0.0, sat: float = 1.0, light: float = 1.0, greens_to_autumn: bool = False) -> dict:
    sw = []
    for n, (t, b) in NAMED.items():
        if greens_to_autumn and n.startswith(("leaf_", "quenua_leaf", "moss", "grass_mid")):
            t, b = shift(t, -0.17, 1.15, 1.0), shift(b, -0.17, 1.15, 1.0)
        sw.append({"name": n, "hex_top": shift(t, hue, sat, light), "hex_bottom": shift(b, hue, sat, light)})
    for n, t, b in ramps()[: 256 - len(sw)]:
        sw.append({"name": n, "hex_top": shift(t, hue, sat, light), "hex_bottom": shift(b, hue, sat, light)})
    assert len(sw) == 256, len(sw)
    return {"name": name, "license": "MIT and CC0 (original, Trysac)", "swatches": sw}


def main() -> None:
    out = ROOT / "palette"
    out.mkdir(exist_ok=True)
    for pal in (build("default"), build("autumn", greens_to_autumn=True, sat=1.05), build("night", sat=0.55, light=0.6)):
        (out / f"{pal['name']}.json").write_text(json.dumps(pal, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"palette/{pal['name']}.json")


if __name__ == "__main__":
    main()
