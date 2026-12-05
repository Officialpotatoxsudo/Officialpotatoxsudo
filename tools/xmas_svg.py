#!/usr/bin/env python3
"""Bake the Christmas diorama plate (aurora sky, snowy mountains, cozy cabin,
3D jewel-emerald pixel tree wrapped in chasing lights, gifts, bonfire,
animated walking/dancing pixel man, and falling/collecting snow) plus shared
Christmas helpers for the rest of the profile.

Pure SVG + SMIL (no JS, no external assets).

Usage:
    python3 tools/xmas_svg.py --out xmas.svg
"""
from __future__ import annotations

import argparse
import math
import os
import random
import re

INK = "#FFFFFF"

W = 781
H = 282
PX = 3
GW = 260          # 260 * 3 = 780, centered (+0.5px) in 781
GH = 94           # 94 * 3 = 282
OX = 0.5
CX = 130
GROUND_Y = 83
CYCLE = 26.0      # snowfall + accumulation loop
CYCLE_THOUGHT = 34.0  # dialog bubble cycle

# Saturated jewel-emerald foliage ramp (zero pale/muddy olive)
FOLIAGE = ("#042410", "#08421D", "#0E662D", "#158F40", "#1EBA54", "#32DF6B", "#62F28D")
BAYER2 = ((0, 2), (3, 1))

GLOW_SPECS = (
    ("warm", "#fff5cc", "#ffb703"),
    ("gold", "#ffe45e", "#ff9f1c"),
    ("fire", "#ffd166", "#ff3b00"),
    ("red", "#ff5c6c", "#e60026"),
    ("blue", "#66d9ff", "#0080ff"),
    ("pink", "#ff6ec7", "#e6007e"),
    ("green", "#66ff99", "#00cc55"),
)
BULB_COLORS = {
    "warm": ("#ffe066", "#ffffff"),
    "gold": ("#ffb703", "#fff5cc"),
    "red": ("#ff1e38", "#ffd6dc"),
    "blue": ("#00b4ff", "#d6f5ff"),
    "pink": ("#ff2a85", "#ffd6ea"),
    "green": ("#00e65b", "#d9ffe8"),
}
GARLAND_PALETTE = ("red", "gold", "green", "warm", "blue", "gold")


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else hi if v > hi else v


def bayer_shade(x: int, y: int, val: float, palette: tuple[str, ...]) -> str:
    n = len(palette) - 1
    scaled = clamp(val) * n
    idx = int(scaled)
    if idx >= n:
        return palette[-1]
    frac = scaled - idx
    thresh = (BAYER2[y & 1][x & 1] + 0.5) / 4.0
    return palette[idx + 1 if frac > thresh else idx]


def rects_from_spans(pixels: dict[tuple[int, int], str], ox: float = OX, oy: float = 0.0) -> list[str]:
    """Merge horizontal same-color pixels into <rect> spans to keep SVG compact."""
    by_row: dict[int, list[tuple[int, str]]] = {}
    for (x, y), col in pixels.items():
        by_row.setdefault(y, []).append((x, col))
    out = []
    for y in sorted(by_row):
        row = sorted(by_row[y])
        start_x, cur_col = row[0]
        prev_x = start_x
        for x, col in row[1:]:
            if x == prev_x + 1 and col == cur_col:
                prev_x = x
            else:
                out.append(
                    f'  <rect x="{ox + start_x * PX:.1f}" y="{oy + y * PX:.1f}" '
                    f'width="{(prev_x - start_x + 1) * PX}" height="{PX}" fill="{cur_col}"/>'
                )
                start_x, prev_x, cur_col = x, x, col
        out.append(
            f'  <rect x="{ox + start_x * PX:.1f}" y="{oy + y * PX:.1f}" '
            f'width="{(prev_x - start_x + 1) * PX}" height="{PX}" fill="{cur_col}"/>'
        )
    return out


def xmas_defs() -> str:
    defs = [
        '<filter id="xmas-bloom" x="-150%" y="-150%" width="400%" height="400%">'
        '<feGaussianBlur stdDeviation="2.6"/></filter>',
        '<linearGradient id="xmas-ascii" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="781" y2="180" spreadMethod="repeat">'
        '<stop offset="0" stop-color="#FFFFFF"/>'
        '<stop offset=".28" stop-color="#8CD3FF"/>'
        '<stop offset=".55" stop-color="#FFE28A"/>'
        '<stop offset=".80" stop-color="#7CC6FF"/>'
        '<stop offset="1" stop-color="#FFFFFF"/>'
        '<animateTransform attributeName="gradientTransform" type="translate" values="0 0;781 0" dur="16s" repeatCount="indefinite"/>'
        '</linearGradient>',
    ]
    for name, c0, c1 in GLOW_SPECS:
        defs.append(
            f'<radialGradient id="xmas-glow-{name}">'
            f'<stop offset="0%" stop-color="{c0}" stop-opacity="0.92"/>'
            f'<stop offset="36%" stop-color="{c1}" stop-opacity="0.42"/>'
            f'<stop offset="100%" stop-color="{c1}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
    return "\n".join(defs)


def bulb_svg(
    x: float,
    y: float,
    name: str,
    begin: float,
    dur: float = 3.0,
    size: float = 2.6,
    halo: float = 10.5,
    hang: float = 4.4,
    swing: float = 16.0,
    snow_cap: bool = False,
) -> str:
    """Realistic hanging bulb: cord stem, dark socket, teardrop glass, and breeze pendulum swing."""
    main_col, core_col = BULB_COLORS[name]
    by = y + hang
    rx, ry = size * 0.56, size * 0.78
    cap = f'<rect x="{x - 0.9:.1f}" y="{y - 1.2:.1f}" width="1.8" height="1.2" fill="#E8F4FF" opacity="0.85"/>' if snow_cap else ""
    sway_beg = -(x / 210.0)
    a_lo, a_hi = -swing * 0.65, swing
    return (
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" '
        f'values="{a_lo:.1f} {x:.1f} {y:.1f};{a_hi:.1f} {x:.1f} {y:.1f};{a_lo:.1f} {x:.1f} {y:.1f}" '
        f'keyTimes="0;0.5;1" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" '
        f'dur="4.2s" begin="{sway_beg:.2f}s" repeatCount="indefinite"/>'
        f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y + 1.6:.1f}" stroke="#1B3624" stroke-width="1.1"/>'
        f'<rect x="{x - 1.1:.1f}" y="{y + 0.8:.1f}" width="2.2" height="2.2" rx="0.4" fill="#233328"/>{cap}'
        f'<g><animate attributeName="opacity" values="0.38;1;0.58;1;0.38" keyTimes="0;0.25;0.5;0.75;1" '
        f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
        f'<circle cx="{x:.1f}" cy="{by:.1f}" r="{halo:.1f}" fill="url(#xmas-glow-{name})" opacity="0.68"/>'
        f'<ellipse cx="{x:.1f}" cy="{by:.1f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{main_col}" filter="url(#xmas-bloom)"/>'
        f'<ellipse cx="{x:.1f}" cy="{by:.1f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{main_col}"/>'
        f'<circle cx="{x:.1f}" cy="{by - 0.3:.1f}" r="{max(0.7, size * 0.28):.2f}" fill="{core_col}"/>'
        f'</g></g>'
    )


def lights_garland(w: int, swags: int = 5, per_swag: int = 5, y: float = 1.0, droop: float = 4.0) -> str:
    """Realistic catenary cord swaying gently in breeze with hanging sockets & teardrop bulbs."""
    out = ['<g class="xmas-lights">']
    margin = 10.0
    span = (w - 2 * margin) / swags
    idx = 0
    for s in range(swags):
        x0, x1 = margin + s * span, margin + (s + 1) * span
        # Slight natural sag variation between swags
        d = droop * (0.90 + 0.20 * ((s * 3) % 2))
        xm, ym = (x0 + x1) * 0.5, y + d * 2.0
        d0 = f"M{x0:.1f} {y:.1f} Q{xm - 1.4:.1f} {ym:.1f} {x1:.1f} {y:.1f}"
        d1 = f"M{x0:.1f} {y:.1f} Q{xm + 2.2:.1f} {ym - 0.5:.1f} {x1:.1f} {y:.1f}"
        out.append(
            f'  <path d="{d0}" fill="none" stroke="#1B3624" stroke-width="1.5" stroke-linecap="round">'
            f'<animate attributeName="d" values="{d0};{d1};{d0}" keyTimes="0;0.5;1" '
            f'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" '
            f'dur="4.2s" begin="{-(xm / 210.0):.2f}s" repeatCount="indefinite"/></path>'
        )
        out.append(f'  <circle cx="{x0:.1f}" cy="{y:.1f}" r="1.3" fill="#2E4A37"/>')
        for b in range(per_swag):
            u = (b + 0.5) / per_swag
            bx = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * xm + u ** 2 * x1
            by = (1 - u) ** 2 * y + 2 * (1 - u) * u * ym + u ** 2 * y
            name = GARLAND_PALETTE[idx % len(GARLAND_PALETTE)]
            out.append("  " + bulb_svg(bx, by, name, begin=-(idx * 0.21), dur=2.8, size=2.5, halo=9.5, hang=4.3, swing=17.0, snow_cap=(idx % 3 == 0)))
            idx += 1
    out.append(f'  <circle cx="{w - margin:.1f}" cy="{y:.1f}" r="1.3" fill="#2E4A37"/>')
    out.append("</g>")
    return "\n".join(out)


def snow_layer(
    w: int,
    h: int,
    count: int = 58,
    seed: int = 25,
    fall_to: int | None = None,
    alpha: float = 1.0,
    heat_x: float | None = None,
    land_fx: bool = False,
) -> str:
    """SMIL-animated falling pixel snowflakes with wind flutter & surface interaction."""
    rng = random.Random(seed)
    target_y = (h + 12) if fall_to is None else fall_to
    out = ['<g class="snow">']
    for i in range(count):
        x = rng.uniform(10, w - 10)
        sway_a = rng.uniform(-14, 14)
        sway_b = sway_a + rng.uniform(-12, 12)
        layer = i % 3
        size = (2, 3, 3)[layer]
        dur = (
            rng.uniform(10.0, 14.0)
            if layer == 0
            else (rng.uniform(7.2, 10.2) if layer == 1 else rng.uniform(5.2, 7.6))
        )
        begin = -rng.uniform(0, dur)
        base_op = (
            rng.uniform(0.32, 0.52)
            if layer == 0
            else (rng.uniform(0.58, 0.80) if layer == 1 else rng.uniform(0.84, 1.0))
        )
        op = clamp(base_op * alpha, 0.16, 1.0)
        col = ("#9CD2FF", "#E0F2FF", "#FFFFFF")[layer]

        # Snow near bonfire updraft evaporates early & rises slightly instead of passing through fire
        near_fire = heat_x is not None and abs(x - heat_x) < 38
        end_y = (target_y - 34) if near_fire else target_y
        mid_y = end_y * 0.48
        if near_fire:
            sway_b += (14 if x >= heat_x else -14)

        if layer == 2 and i % 4 == 0:
            flake = (
                f'<path d="M{x:.1f} -3h{PX}v{PX}h{PX}v{PX}h-{PX}v{PX}h-{PX}v-{PX}h-{PX}v-{PX}h{PX}z" '
                f'fill="{col}" opacity="{op:.2f}">'
            )
            tag_end = "</path>"
        else:
            flake = (
                f'<rect x="{x:.1f}" y="0" width="{size}" height="{size}" '
                f'fill="{col}" opacity="{op:.2f}">'
            )
            tag_end = "</rect>"

        anim = (
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 -12;{sway_a:.1f} {mid_y:.1f};{sway_b:.1f} {end_y:.1f}" '
            f'keyTimes="0;0.5;1" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" '
            f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
        )
        fade_end = "0.72" if near_fire else "0.86"
        fade = (
            f'<animate attributeName="opacity" values="{op:.2f};{op:.2f};0" '
            f'keyTimes="0;{fade_end};1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
        )
        out.append(f"  {flake}{anim}{fade}{tag_end}")

        # Ground touchdown sparkle where heavier foreground flakes settle onto snowbank
        if land_fx and not near_fire and layer == 2:
            lx = clamp(x + sway_b, 8, w - 8)
            ly = end_y - 4
            out.append(
                f'  <rect x="{lx:.1f}" y="{ly:.1f}" width="2" height="2" fill="#FFFFFF" opacity="0">'
                f'<animate attributeName="opacity" values="0;0;0.9;0" keyTimes="0;0.84;0.90;1" '
                f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/></rect>'
            )
    out.append("</g>")
    return "\n".join(out)


def border_snow(
    w: int,
    h: int,
    shelves: tuple[tuple[int, int, float, float], ...] = (),
    cycle: float = CYCLE,
    seed: int = 71,
    border: bool = True,
) -> str:
    """Progressive pixel snow settling on plate bottom border and element shelves."""
    rng = random.Random(seed)
    waves: dict[int, dict[tuple[int, int], str]] = {}
    cols = w // PX
    # Bottom plate border drift (columns 1..cols-2)
    if border:
        for c in range(1, cols - 1):
            edge = min(c, cols - 1 - c)
            drift_bias = 1.8 if edge < 18 else (0.5 + 0.5 * math.sin(c * 0.11 + seed))
            if rng.random() > 0.72 and edge > 18:
                continue
            height = 2 if (drift_bias > 1.05 and rng.random() < 0.65) else 1
            for dh in range(height):
                w_idx = min(7, dh * 3 + rng.randint(0, 5))
                col = "#FFFFFF" if dh == height - 1 else "#CBE4FF"
                waves.setdefault(w_idx, {})[(c, h - (dh + 1) * PX)] = col

    # Element shelf ledges (x0_px, x1_px, y_px, density)
    shelf_rects: dict[int, list[str]] = {}
    for sx0, sx1, sy, density in shelves:
        c0, c1 = max(1, sx0 // PX), min(cols - 2, sx1 // PX)
        for c in range(c0, c1):
            if rng.random() < density:
                w_idx = rng.randint(1, 7)
                col = "#FFFFFF" if rng.random() < 0.7 else "#DCEBFF"
                shelf_rects.setdefault(w_idx, []).append(
                    f'  <rect x="{c * PX}" y="{sy - 2.0:.1f}" width="{PX}" height="2" fill="{col}"/>'
                )

    out = ['<g class="snow-settle" shape-rendering="crispEdges">']
    for w_idx in sorted(set(waves) | set(shelf_rects)):
        t_on = (1.6 + w_idx * 2.1) / cycle
        t_full = min(0.84, t_on + 0.04)
        t_hold = 0.89
        rects = []
        for (c, y_px), col in sorted(waves.get(w_idx, {}).items()):
            rects.append(f'  <rect x="{c * PX}" y="{y_px}" width="{PX}" height="{PX}" fill="{col}"/>')
        rects.extend(shelf_rects.get(w_idx, []))
        out.append(
            f'<g opacity="0">\n'
            f'  <animate attributeName="opacity" values="0;0;1;1;0" '
            f'keyTimes="0;{t_on:.4f};{t_full:.4f};{t_hold:.4f};1" '
            f'dur="{cycle:.1f}s" repeatCount="indefinite"/>\n'
            f'{chr(10).join(rects)}\n'
            f'</g>'
        )
    out.append("</g>")
    return "\n".join(out)


def with_snow(
    svg: str,
    w: int,
    h: int,
    count: int = 38,
    seed: int = 25,
    alpha: float = 0.78,
    shelves: tuple[tuple[int, int, float, float], ...] = (),
    border: bool = True,
) -> str:
    """Idempotently inject falling + border/shelf-settling pixel snow into any SVG plate."""
    svg = re.sub(r"\n?<!-- snow -->.*?<!-- /snow -->\n?", "\n", svg, flags=re.S)
    rule = "@media (prefers-reduced-motion:reduce){.snow,.snow-settle{display:none}}"
    svg = re.sub(r"@media \(prefers-reduced-motion:reduce\)\{\.snow[^}]*\}\n?", "", svg)
    if "</style>" in svg:
        svg = svg.replace("</style>", f"{rule}\n</style>", 1)
    else:
        svg = svg.replace("</defs>", f"</defs>\n<style>\n{rule}\n</style>", 1)
    settle = border_snow(w, h, shelves=shelves, seed=seed + 46, border=border)
    layer = snow_layer(w, h, count=count, seed=seed, fall_to=h - 2, alpha=alpha, land_fx=True)
    return svg.replace("</svg>", f"<!-- snow -->\n{settle}\n{layer}\n<!-- /snow -->\n</svg>", 1)


def with_christmas(
    svg: str,
    w: int,
    h: int,
    count: int = 38,
    seed: int = 25,
    alpha: float = 0.80,
    swags: int = 5,
    y: float = 1.0,
    droop: float = 3.8,
    shelves: tuple[tuple[int, int, float, float], ...] = (),
    border: bool = True,
) -> str:
    """Idempotently inject vivid Christmas defs + top garland lights + snow."""
    svg = re.sub(r"\n?<!-- xmas-defs -->.*?<!-- /xmas-defs -->\n?", "\n", svg, flags=re.S)
    svg = re.sub(r"\n?<!-- xmas -->.*?<!-- /xmas -->\n?", "\n", svg, flags=re.S)
    defs_block = f"<!-- xmas-defs -->\n{xmas_defs()}\n<!-- /xmas-defs -->"
    if "</defs>" in svg:
        svg = svg.replace("</defs>", f"{defs_block}\n</defs>", 1)
    else:
        svg = re.sub(r"(<svg\b[^>]*>\s*)", rf"\1<defs>\n{defs_block}\n</defs>\n", svg, count=1)
    garland = lights_garland(w, swags=swags, y=y, droop=droop)
    svg = svg.replace("</svg>", f"<!-- xmas -->\n{garland}\n<!-- /xmas -->\n</svg>", 1)
    return with_snow(svg, w, h, count=count, seed=seed, alpha=alpha, shelves=shelves, border=border)


def card_frame(svg: str, w: int, h: int, rx: int = 6) -> str:
    """Idempotently round plate corners (rx) and add subtle border for light/dark GitHub."""
    svg = re.sub(r"\n?<!-- card-def -->.*?<!-- /card-def -->\n?", "\n", svg, flags=re.S)
    svg = svg.replace('<g clip-path="url(#card-clip)">\n', "", 1)
    svg = re.sub(r"\n?<!-- card-border -->.*?<!-- /card-border -->\n?", "\n", svg, flags=re.S)
    cdef = f'<!-- card-def -->\n<clipPath id="card-clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>\n<!-- /card-def -->'
    if "</defs>" in svg:
        svg = svg.replace("</defs>", f"{cdef}\n</defs>", 1)
    else:
        svg = re.sub(r"(<svg\b[^>]*>(?:\s*<title>.*?</title>)?)", rf"\1\n<defs>\n{cdef}\n</defs>", svg, count=1, flags=re.S)
    svg = svg.replace("</defs>\n", '</defs>\n<g clip-path="url(#card-clip)">\n', 1)
    border = f'<!-- card-border -->\n</g>\n<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="#1B2432"/>\n<!-- /card-border -->'
    return re.sub(r"\n*</svg>\s*$", f"\n{border}\n</svg>\n", svg)


def strip_christmas(svg: str) -> str:
    """Restore an SVG plate back to clean monochrome (removes snow, garlands, and xmas defs)."""
    svg = re.sub(r"\n?<!-- xmas-defs -->.*?<!-- /xmas-defs -->\n?", "\n", svg, flags=re.S)
    svg = re.sub(r"\n?<!-- xmas -->.*?<!-- /xmas -->\n?", "\n", svg, flags=re.S)
    svg = re.sub(r"\n?<!-- snow -->.*?<!-- /snow -->\n?", "\n", svg, flags=re.S)
    svg = re.sub(r"@media \(prefers-reduced-motion:reduce\)\{\.snow[^}]*\}\n?", "", svg)
    svg = re.sub(r"<defs>\s*</defs>\n?", "", svg)
    svg = re.sub(r"\n+</svg>", "\n</svg>", svg)
    return svg.replace("fill:url(#xmas-ascii)", "fill:#FFFFFF")


def draw_background(pixels: dict[tuple[int, int], str], snow_spots: list[tuple[int, int, str]]) -> tuple[float, float, float, float]:
    """Rich starry night sky, crescent moon, moonlit snow peaks, forest, and cozy cabin."""
    rng = random.Random(77)

    # Subtle crisp stars in upper night sky
    for _ in range(36):
        sx = rng.randint(4, GW - 5)
        sy = rng.randint(3, 46)
        if abs(sx - CX) < 28 and sy > 12:
            continue
        pixels[(sx, sy)] = rng.choice(("#FFFFFF", "#9BE7FF", "#FFE47A", "#6898D8"))

    # Far & mid snowy mountain ridges (solid distinct indigo silhouettes + continuous snow crest)
    for x in range(GW):
        far_y = int(round(56 - 10 * math.sin(x * 0.030 + 0.5) - 5 * math.cos(x * 0.072)))
        mid_y = int(round(66 - 6 * math.sin(x * 0.044 + 2.1) - 3 * math.cos(x * 0.105)))
        slope_far = math.cos(x * 0.030 + 0.5)
        slope_mid = math.cos(x * 0.044 + 2.1)
        for y in range(far_y, GROUND_Y):
            dy = y - far_y
            if dy < 2:
                pixels[(x, y)] = "#7EB8F2" if slope_far > -0.1 else "#32588A"
            elif dy == 2 and slope_far > 0.15:
                pixels[(x, y)] = "#4473AD"
            else:
                pixels[(x, y)] = "#10213D"
        for y in range(mid_y, GROUND_Y):
            dy = y - mid_y
            if dy == 0:
                pixels[(x, y)] = "#5D94D1" if slope_mid > -0.1 else "#2A4B7A"
            else:
                pixels[(x, y)] = "#152B4D"

    # Crescent moon in upper-left sky
    moon = (
        "..####..",
        ".####...",
        "####....",
        "###.....",
        "###.....",
        "####....",
        ".####...",
        "..####..",
    )
    mx0, my0 = 20, 9
    for j, row in enumerate(moon):
        for i, ch in enumerate(row):
            if ch == "#":
                pixels[(mx0 + i, my0 + j)] = "#FFFBE6" if i < 3 else "#9ED4FF"

    # Lush dark evergreen forest silhouettes framing left & right
    for cx, top_y, h, max_r in (
        (8, 55, 28, 10),
        (21, 61, 22, 8),
        (59, 64, 19, 7),
        (75, 67, 16, 6),
        (185, 66, 17, 6),
        (225, 62, 21, 8),
        (241, 56, 27, 10),
        (254, 63, 20, 7),
    ):
        for dy in range(h):
            y = top_y + dy
            if not (0 <= y < GROUND_Y):
                continue
            tier = (dy * 3) // max(1, h)
            local = (dy % max(1, h // 3)) / max(1, h // 3)
            r = int(1 + max_r * (0.28 * tier + 0.45 * local) * (0.45 + 0.55 * dy / h))
            for dx in range(-r, r + 1):
                x = cx + dx
                if 0 <= x < GW:
                    pixels[(x, y)] = "#0B3B1E" if dx <= 0 else "#051B0D"
                    if dx <= 0 and dy % max(2, h // 4) == 0 and abs(dx) > r * 0.45:
                        snow_spots.append((x, y, "#9ED4FF"))

    # Cozy cedar winter cabin in left clearing (x=31..51, y=67..82)
    cx0, cy0 = 31, 67
    for y in range(64, 72):
        for x in range(46, 49):
            pixels[(x, y)] = "#525C70" if x == 46 else "#323847"
    for dy in range(6):
        y = cy0 + dy
        span = 3 + dy * 2
        mid = cx0 + 9
        for x in range(mid - span, mid + span + 1):
            if dy < 2 or x <= mid:
                pixels[(x, y)] = "#FFFFFF" if dy % 2 == 0 else "#BFE4FF"
                if dy == 0 or abs(x - mid) == span:
                    snow_spots.append((x, y - 1, "#FFFFFF"))
            else:
                pixels[(x, y)] = "#78AADE"
    for y in range(73, GROUND_Y):
        for x in range(33, 48):
            pixels[(x, y)] = "#7A3918" if y % 2 == 0 else "#4F220D"
    for y in range(77, GROUND_Y):
        for x in range(35, 38):
            pixels[(x, y)] = "#2B1106"
    for y in range(75, 79):
        for x in range(40, 45):
            if x == 42 or y == 77:
                pixels[(x, y)] = "#5C2A10"
            else:
                pixels[(x, y)] = "#FFD94A"

    return OX + (mx0 + 3) * PX, (my0 + 4) * PX, OX + 42.5 * PX, 77 * PX


def draw_star(pixels: dict[tuple[int, int], str], cx: int, cy: int) -> tuple[float, float]:
    shape = (
        "....#....",
        "....#....",
        "...###...",
        "#########",
        ".#######.",
        "..#####..",
        ".###.###.",
        ".#.....#.",
    )
    h, w = len(shape), len(shape[0])
    x0, y0 = cx - w // 2, cy - h // 2
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            if ch != "#":
                continue
            x, y = x0 + i, y0 + j
            dx, dy = i - w // 2, j - h // 2
            col = "#FFFFFF" if abs(dx) + abs(dy) <= 1 else ("#FFE247" if dx + dy <= 0 else "#FF9E00")
            pixels[(x, y)] = col
    return OX + (cx + 0.5) * PX, (cy + 0.5) * PX


def draw_bauble(pixels: dict[tuple[int, int], str], cx: int, cy: int, col_main: str, col_dark: str) -> None:
    """Crisp 3x3 glossy jewel ornament with specular white highlight."""
    for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
        pixels[(cx + dx, cy + dy)] = col_dark if (dx > 0 or dy > 0) else col_main
    pixels[(cx - 1, cy - 1)] = "#FFFFFF"


def draw_gift(
    pixels: dict[tuple[int, int], str],
    snow_spots: list[tuple[int, int, str]],
    x0: int,
    y0: int,
    w: int,
    h: int,
    depth: int,
    body_l: str,
    body_r: str,
    lid_top: str,
    ribbon: str,
) -> tuple[float, float]:
    for x in range(x0 + 1, x0 + w + depth + 1):
        pixels[(x, GROUND_Y)] = "#091326"
    mid_x = x0 + w // 2
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if y == y0:
                pixels[(x, y)] = lid_top
            elif x == mid_x:
                pixels[(x, y)] = ribbon
            elif x == x0 or y == y0 + h - 1:
                pixels[(x, y)] = "#0D111A"
            else:
                pixels[(x, y)] = body_l
    for d in range(1, depth + 1):
        for y in range(y0 - d, y0 + h - d):
            x = x0 + w + d - 1
            if y == y0 - d:
                pixels[(x, y)] = lid_top
            elif d == depth // 2 + 1:
                pixels[(x, y)] = ribbon
            else:
                pixels[(x, y)] = body_r
    for d in range(1, depth + 1):
        for x in range(x0 + d, x0 + w + d):
            y = y0 - d
            pixels[(x, y)] = ribbon if x == mid_x + d else lid_top
            if d == depth and (x - x0 - d) % 2 == 0:
                snow_spots.append((x, y - 1, "#FFFFFF"))
    bx, by = mid_x + depth // 2 + 1, y0 - depth - 1
    for dx, dy in ((-2, 0), (-1, -1), (0, 0), (1, -1), (2, 0)):
        pixels[(bx + dx, by + dy)] = ribbon
    return OX + (x0 + w * 0.5) * PX, (y0 + h) * PX


def build_man_svg() -> tuple[str, str]:
    """Sitting pixel person beside the campfire + sporadic philosophical dialog boxes."""
    colors = {
        "H": "#FFFFFF",
        "R": "#E6192E",
        "W": "#EBF4FF",
        "L": "#FFB35C",
        "F": "#F2AE79",
        "B": "#181E29",
        "S": "#FFD24D",
        "C": "#1D56A3",
        "M": "#4788D9",
        "P": "#182438",
        "K": "#0D1017",
        "T": "#5C3216",
        "D": "#381C0A",
    }
    # 11 cols x 11 rows sitting on log beside the bonfire (facing left toward fire)
    poses = {
        "sit_a": (
            "....HH.....",
            "...RRRR....",
            "...WWWW....",
            "..LFFBB....",
            "...SSSS....",
            "..MMCCBS...",
            ".HHCCCCB...",
            "..MCCCCB...",
            ".PPPCCCTT..",
            ".PP..TTTT..",
            ".KK..DDDD..",
        ),
        "sit_b": (
            "........... ",
            "....HH.....",
            "...RRRR....",
            "...WWWW....",
            "..LFFBB....",
            "..HSSSS....",
            ".HMCCCCB...",
            "..MCCCCB...",
            ".PPPCCCTT..",
            ".PP..TTTT..",
            ".KK..DDDD..",
        ),
    }

    man_x = 204
    man_y = GROUND_Y - 11
    ox_man = OX + man_x * PX
    oy_man = man_y * PX

    pose_groups = []
    for idx, (name, grid) in enumerate(poses.items()):
        pix: dict[tuple[int, int], str] = {}
        for j, row in enumerate(grid):
            for i, ch in enumerate(row):
                if ch in colors:
                    pix[(i, j)] = colors[ch]
        rects = "\n".join(rects_from_spans(pix, ox=ox_man, oy=oy_man))
        vis = "visible" if idx == 0 else "hidden"
        vals = "visible;hidden;visible" if idx == 0 else "hidden;visible;hidden"
        pose_groups.append(
            f'<g shape-rendering="crispEdges" visibility="{vis}">\n'
            f'  <animate attributeName="visibility" calcMode="discrete" '
            f'values="{vals}" keyTimes="0;0.5;1" dur="3.6s" repeatCount="indefinite"/>\n'
            f'{rects}\n'
            f'</g>'
        )

    # Sporadic philosophical dialog boxes popping above the sitting man
    thoughts = (
        (1.8, 6.8, "simplicity outlasts noise."),
        (10.5, 15.5, "even fire needs stillness."),
        (19.0, 24.0, "cold nights sharpen light."),
        (27.5, 32.5, "we build what warms us."),
    )
    head_x = ox_man + 4.5 * PX
    head_y = oy_man - 6.0
    bubbles = []
    for t0, t1, text in thoughts:
        bw = round(len(text) * 6.2 + 24)
        bh = 22
        bx = min(W - 14.0 - bw, max(530.0, head_x - bw * 0.52))
        by = head_y - bh - 8.0
        tx = head_x
        k0 = t0 / CYCLE_THOUGHT
        k1 = (t0 + 0.25) / CYCLE_THOUGHT
        k2 = (t1 - 0.35) / CYCLE_THOUGHT
        k3 = t1 / CYCLE_THOUGHT
        bubbles.append(
            f'<g opacity="0">\n'
            f'  <animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{k0:.4f};{k1:.4f};{k2:.4f};{k3:.4f};1" '
            f'dur="{CYCLE_THOUGHT:.1f}s" repeatCount="indefinite"/>\n'
            f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw}" height="{bh}" rx="3" '
            f'fill="#070E1C" fill-opacity="0.94" stroke="#FFB703" stroke-width="1.2"/>\n'
            f'  <rect x="{bx + 3:.1f}" y="{by + 3:.1f}" width="2" height="2" fill="#FFFFFF"/>\n'
            f'  <polygon points="{tx - 4:.1f},{by + bh:.1f} {tx + 4:.1f},{by + bh:.1f} {tx:.1f},{by + bh + 6:.1f}" '
            f'fill="#070E1C" stroke="#FFB703" stroke-width="1.2"/>\n'
            f'  <line x1="{tx - 3.5:.1f}" y1="{by + bh:.1f}" x2="{tx + 3.5:.1f}" y2="{by + bh:.1f}" '
            f'stroke="#070E1C" stroke-width="1.8"/>\n'
            f'  <text x="{bx + bw / 2:.1f}" y="{by + 14.5:.1f}" text-anchor="middle" '
            f'font-family="ui-monospace,SFMono-Regular,\'SF Mono\',Menlo,Consolas,\'Liberation Mono\',monospace" '
            f'font-size="10" font-weight="700" letter-spacing="0.03em" fill="#FFE27A">{text}</text>\n'
            f'</g>'
        )

    return "", "\n".join(pose_groups) + "\n" + "\n".join(bubbles)


def build_scene():
    rng = random.Random(20261225)
    pixels: dict[tuple[int, int], str] = {}
    bough_snow: list[tuple[int, int, str]] = []

    moon_px_x, moon_px_y, win_px_x, win_px_y = draw_background(pixels, bough_snow)

    # Trunk
    for y in range(73, GROUND_Y):
        for x in range(CX - 4, CX + 5):
            nx = (x - CX) / 4.0
            pixels[(x, y)] = "#7D4820" if nx < -0.2 else ("#522B10" if nx < 0.4 else "#2B1406")

    # 7 overlapping 3D-lit jewel-emerald bough tiers
    tiers = [
        (16, 25, 7.5, 3),
        (21, 32, 13.5, 4),
        (28, 41, 20.0, 5),
        (36, 51, 27.0, 6),
        (45, 61, 34.0, 7),
        (54, 70, 41.0, 8),
        (63, 77, 47.0, 9),
    ]
    lx, ly, lz = -0.64, -0.46, 0.61

    for ti, (y0, y1, r_max, lobes) in enumerate(tiers):
        h = y1 - y0
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, h)
            half_w = max(1.0, r_max * (0.18 + 0.82 * t))
            for x in range(CX - int(math.ceil(half_w)) - 1, CX + int(math.ceil(half_w)) + 2):
                nx = (x - CX) / half_w
                if abs(nx) > 1.0:
                    continue
                ang = math.atan2(nx, math.sqrt(max(0.0, 1.0 - nx * nx)))
                scallop = 0.16 * abs(math.sin(ang * lobes + ti * 0.7))
                if t > 1.0 - scallop:
                    continue
                ridge = 0.18 * math.cos(ang * lobes * 2.0 + ti * 1.1)
                rx = clamp(nx + ridge * 0.5, -1.0, 1.0)
                rn = math.sqrt(max(0.05, 1.0 - rx * rx))
                ndotl = rx * lx + (-0.32 + 0.25 * t) * ly + rn * lz
                lit = clamp(0.18 + 0.78 * ndotl + 0.10 * (1.0 - t))
                if ti > 0 and y < y0 + 2:
                    lit *= 0.48
                pixels[(x, y)] = bayer_shade(x, y, lit, FOLIAGE)

                # Clean snow caps ONLY on outer scalloped bough tips (no messy noise inside tree)
                if t > 0.80 and abs(nx) > 0.42:
                    bough_snow.append((x, y, "#FFFFFF" if nx < 0.2 else "#BFE4FF"))

    # Glossy 3D jewel ornaments nestled cleanly across the boughs
    for bx, by, cm, cd in (
        (CX - 3, 27, "#FF1E38", "#8F091A"),
        (CX + 5, 30, "#FFB703", "#996A00"),
        (CX - 9, 37, "#1C8CFF", "#0C4B99"),
        (CX + 2, 39, "#FF2A85", "#940D46"),
        (CX + 10, 38, "#FFB703", "#996A00"),
        (CX - 15, 47, "#FF1E38", "#8F091A"),
        (CX - 4, 49, "#1C8CFF", "#0C4B99"),
        (CX + 8, 46, "#FF1E38", "#8F091A"),
        (CX + 16, 49, "#FF2A85", "#940D46"),
        (CX - 22, 57, "#FFB703", "#996A00"),
        (CX - 9, 59, "#FF2A85", "#940D46"),
        (CX + 4, 56, "#1C8CFF", "#0C4B99"),
        (CX + 15, 59, "#FF1E38", "#8F091A"),
        (CX + 23, 57, "#FFB703", "#996A00"),
        (CX - 28, 67, "#1C8CFF", "#0C4B99"),
        (CX - 14, 69, "#FF1E38", "#8F091A"),
        (CX - 1, 67, "#FFB703", "#996A00"),
        (CX + 11, 70, "#FF2A85", "#940D46"),
        (CX + 22, 67, "#1C8CFF", "#0C4B99"),
        (CX + 31, 69, "#FF1E38", "#8F091A"),
    ):
        draw_bauble(pixels, bx, by, cm, cd)

    # Spiral golden garland wires & chasing jewel lights wrapped around the tree
    bulb_palette = ("gold", "red", "blue", "green", "pink", "warm")
    wrap_wires: list[str] = []
    tree_lights: list[tuple[float, float, str, int]] = []

    def tree_half_w(y_f: float) -> float:
        s = clamp((y_f - 16.0) / (77.0 - 16.0))
        return 0.86 * (3.5 + 41.5 * s)

    strands = [
        (19.0, 23.0, 4),
        (25.0, 32.0, 6),
        (33.0, 42.0, 8),
        (42.0, 52.0, 10),
        (52.0, 63.0, 12),
        (63.0, 74.0, 14),
    ]
    for si, (ya, yb, n_bulbs) in enumerate(strands):
        x_l = OX + (CX - tree_half_w(ya)) * PX
        x_r = OX + (CX + tree_half_w(yb)) * PX
        ya_px = (ya + 0.5) * PX
        yb_px = (yb + 0.5) * PX
        cx_q = (x_l + x_r) * 0.5
        cy_q = (ya_px + yb_px) * 0.5 + (7.5 + si * 1.8)
        wrap_wires.append(
            f'<path d="M{x_l:.1f} {ya_px:.1f} Q{cx_q:.1f} {cy_q:.1f} {x_r:.1f} {yb_px:.1f}" '
            f'fill="none" stroke="#15331E" stroke-width="1.5" opacity="0.88"/>'
        )
        for bi in range(n_bulbs):
            u = (bi + 0.5) / n_bulbs
            bx = (1 - u) ** 2 * x_l + 2 * (1 - u) * u * cx_q + u ** 2 * x_r
            by = (1 - u) ** 2 * ya_px + 2 * (1 - u) * u * cy_q + u ** 2 * yb_px
            kind = bulb_palette[(len(tree_lights) + si) % len(bulb_palette)]
            tree_lights.append((bx, by, kind, len(tree_lights)))

    # Hanging eaves lights tucked under cozy cabin roof overhang
    cabin_lights: list[tuple[float, float, str, int]] = []
    for ci, cx_eave in enumerate(range(33, 49, 4)):
        cabin_lights.append((OX + (cx_eave + 0.5) * PX, 72.3 * PX, bulb_palette[ci % len(bulb_palette)], len(tree_lights) + ci))

    star_px = draw_star(pixels, CX, 12)

    # 4 vibrant jewel 3D gift boxes around the base
    g1 = draw_gift(pixels, bough_snow, CX - 38, 77, 10, 6, 3, "#E6192E", "#8A0B18", "#FF3B52", "#FFD000")
    g2 = draw_gift(pixels, bough_snow, CX - 26, 74, 12, 9, 3, "#00B84D", "#006328", "#20E06C", "#FF2442")
    g3 = draw_gift(pixels, bough_snow, CX + 11, 75, 13, 8, 4, "#1C75FF", "#0C3D99", "#4D9BFF", "#FFFFFF")
    g4 = draw_gift(pixels, bough_snow, CX + 27, 77, 10, 6, 3, "#9D4EDD", "#522080", "#C77DFF", "#FFD000")

    # Bonfire in right clearing
    fire_cx = 194
    logs = (
        "..##......##..",
        "...###..###...",
        "..##########..",
        ".##EE##EE####.",
    )
    log_x0, log_y0 = fire_cx - 7, GROUND_Y - 3
    for j, row in enumerate(logs):
        for i, ch in enumerate(row):
            if ch == "#":
                pixels[(log_x0 + i, log_y0 + j)] = "#5E3216" if (i + j) % 2 == 0 else "#331908"
            elif ch == "E":
                pixels[(log_x0 + i, log_y0 + j)] = "#FF3D00" if i % 2 == 0 else "#FFAA00"

    flame_frames = [
        ("....O....", "...OYO...", "...OYO...", "..OYYYO..", "..OYWYO..", ".OYYWYYO.", ".OYYWYYO.", "..OYYYO.."),
        ("...O.....", "...OY....", "..OYYO...", "..OYYYO..", ".OYYWYO..", ".OYWWYYO.", ".OYYWYYO.", "..OYYYO.."),
        (".....O...", "....YO...", "...OYYO..", "..OYYYO..", "..OYWYYO.", ".OYYWWYO.", ".OYYWYYO.", "..OYYYO.."),
    ]
    flame_colors = {"O": "#FF3300", "Y": "#FF9E00", "W": "#FFF5A8"}
    flame_x0, flame_y0 = fire_cx - 4, GROUND_Y - 10
    flame_pixels = []
    for frame in flame_frames:
        fp: dict[tuple[int, int], str] = {}
        for j, row in enumerate(frame):
            for i, ch in enumerate(row):
                if ch in flame_colors:
                    fp[(flame_x0 + i, flame_y0 + j)] = flame_colors[ch]
        flame_pixels.append(fp)

    # Crisp cobalt-blue shadowed snowbank (makes white snow pop brilliantly)
    for y in range(GROUND_Y, GH):
        depth_t = (y - GROUND_Y) / max(1, GH - GROUND_Y - 1)
        for x in range(GW):
            dist = abs(x - CX)
            fire_d = abs(x - fire_cx)
            if fire_d < 8 and y <= GROUND_Y + 1:
                col = "#24130D" if fire_d < 5 else "#3E2A26"
            elif y <= GROUND_Y + 2 and dist < 38:
                col = "#142442" if dist < 14 else "#2C5085"
            elif y == GROUND_Y:
                col = "#D4EEFF" if (x % 6 != 0) else "#FFFFFF"
            else:
                val = 0.88 - 0.72 * depth_t
                col = bayer_shade(x, y, val, ("#0D1B36", "#162C54", "#244780", "#3D70B8", "#7FB6EB", "#D4EEFF"))
            pixels.setdefault((x, y), col)

    # Progressive snow accumulation waves
    snow_waves: dict[int, dict[tuple[int, int], str]] = {}
    for x in range(GW):
        dist = abs(x - CX)
        fire_d = abs(x - fire_cx)
        if fire_d < 9:
            continue
        shelter = 0.35 if dist < 18 else (0.68 if dist < 44 else 1.0)
        undulation = 0.5 + 0.5 * math.sin(x * 0.08 + 0.6) + 0.25 * math.cos(x * 0.21)
        target_h = int(round((1.5 + 3.4 * undulation) * shelter))
        for dh in range(target_h):
            y = GROUND_Y - 1 - dh
            if ((x, y) in pixels or 203 <= x <= 216) and (dh > 1 or fire_d < 24 or 30 <= x <= 52):
                continue
            wave = min(17, int(dh * 3.4 + rng.randint(0, 4) + (abs(math.sin(x * 0.13)) * 3)))
            col = "#FFFFFF" if dh == target_h - 1 else ("#D4EEFF" if dh >= target_h - 2 else "#8DC3F5")
            snow_waves.setdefault(wave, {})[(x, y)] = col

    for x, y, col in bough_snow:
        snow_waves.setdefault(rng.randint(1, 16), {})[(x, y)] = col

    fire_px_x = OX + (fire_cx + 0.5) * PX
    fire_px_y = (GROUND_Y - 5) * PX
    env_lights = [
        (g1[0], g1[1] + 5, 42, 12, "red", 0.42),
        (g2[0], g2[1] + 5, 46, 13, "green", 0.38),
        (g3[0], g3[1] + 5, 48, 14, "blue", 0.42),
        (g4[0], g4[1] + 5, 42, 12, "pink", 0.34),
        (star_px[0], GROUND_Y * PX + 6, 128, 22, "gold", 0.32),
        (fire_px_x, GROUND_Y * PX + 4, 68, 18, "fire", 0.58),
        (fire_px_x, fire_px_y, 42, 30, "fire", 0.62),
        (win_px_x, win_px_y + 16, 40, 14, "warm", 0.45),
        (win_px_x, win_px_y, 24, 18, "warm", 0.56),
        (moon_px_x, moon_px_y, 44, 38, "blue", 0.36),
    ]
    sky_lights = [
        (36, 26, "warm"), (154, 24, "gold"), (224, 38, "blue"),
        (610, 28, "gold"), (684, 46, "blue"), (742, 22, "warm"),
        (194, 96, "blue"), (586, 98, "gold"),
    ]

    return (
        pixels, star_px, wrap_wires, tree_lights, cabin_lights, env_lights, sky_lights,
        snow_waves, flame_pixels, (fire_px_x, fire_px_y),
    )


def build(out_path: str) -> tuple[int, int]:
    (
        pixels, star_px, wrap_wires, tree_lights, cabin_lights, env_lights, sky_lights,
        waves, flame_pixels, fire_px,
    ) = build_scene()

    static_rects = "\n".join(rects_from_spans(pixels))
    pose_defs, man_markup = build_man_svg()

    flame_groups = []
    for fi, fp in enumerate(flame_pixels):
        vis = "visible" if fi == 0 else "hidden"
        t0 = fi / 3.0
        t1 = (fi + 1) / 3.0
        vals = "visible;hidden" if fi == 0 else "hidden;visible;hidden"
        kts = f"0;{t1:.4f}" if fi == 0 else f"0;{t0:.4f};{t1:.4f}"
        anim = (
            f'  <animate attributeName="visibility" calcMode="discrete" '
            f'values="{vals}" keyTimes="{kts}" dur="0.54s" repeatCount="indefinite"/>\n'
        )
        flame_groups.append(
            f'<g visibility="{vis}">\n{anim}' + "\n".join(rects_from_spans(fp)) + "\n</g>"
        )

    embers = []
    for dx, dy, dur, beg, col in (
        (-4, -36, 2.2, 0.0, "#FFE066"),
        (3, -44, 2.7, -0.9, "#FF9A1F"),
        (-1, -38, 2.4, -1.6, "#FF4500"),
        (5, -34, 2.0, -0.4, "#FFE066"),
    ):
        ex = fire_px[0] + dx
        ey = fire_px[1] - 4
        embers.append(
            f'<rect x="{ex:.1f}" y="{ey:.1f}" width="{PX}" height="{PX}" fill="{col}" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx * 1.4:.1f} {dy}" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0" keyTimes="0;0.25;1" '
            f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/></rect>'
        )
    smoke = []
    for dx, dy, dur, beg in ((4, -36, 4.4, 0.0), (8, -42, 4.8, -1.6), (6, -38, 4.2, -3.0)):
        sx = OX + 47 * PX
        sy = 64 * PX
        smoke.append(
            f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{PX}" height="{PX}" fill="#7CA0C9" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx} {dy}" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.55;0" keyTimes="0;0.22;1" '
            f'dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/></rect>'
        )

    accum_groups = []
    for wave in sorted(waves):
        t_on = (0.9 + wave * 0.98) / CYCLE
        t_full = min(0.84, t_on + 0.03)
        t_hold = 0.89
        spans = "\n".join(rects_from_spans(waves[wave]))
        accum_groups.append(
            f'<g opacity="0">\n'
            f'  <animate attributeName="opacity" values="0;0;1;1;0" '
            f'keyTimes="0;{t_on:.4f};{t_full:.4f};{t_hold:.4f};1" '
            f'dur="{CYCLE:.1f}s" repeatCount="indefinite"/>\n'
            f'{spans}\n'
            f'</g>'
        )

    env_svg = []
    for idx, (ex, ey, rx, ry, name, op) in enumerate(env_lights):
        if name == "fire":
            env_svg.append(
                f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{rx}" ry="{ry}" '
                f'fill="url(#xmas-glow-fire)" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="{op * 0.72:.2f};{op:.2f};{op * 0.80:.2f};{op * 0.96:.2f};{op * 0.72:.2f}" '
                f'keyTimes="0;0.25;0.5;0.75;1" dur="0.54s" repeatCount="indefinite"/></ellipse>'
            )
        else:
            dur = 4.0 + idx * 0.6
            env_svg.append(
                f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{rx}" ry="{ry}" '
                f'fill="url(#xmas-glow-{name})" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="{op * 0.65:.2f};{op:.2f};{op * 0.65:.2f}" '
                f'dur="{dur:.1f}s" repeatCount="indefinite"/></ellipse>'
            )

    sky_svg = []
    for idx, (lx, ly, name) in enumerate(sky_lights):
        dur = 2.8 + (idx % 5) * 0.65
        begin = -((idx * 0.8) % dur)
        sky_svg.append(
            f'<g><animate attributeName="opacity" values="0.25;1;0.25" '
            f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="10" fill="url(#xmas-glow-{name})" opacity="0.65"/>'
            f'<rect x="{lx - 1.5:.1f}" y="{ly - 1.5:.1f}" width="{PX}" height="{PX}" fill="#FFFFFF"/></g>'
        )

    lights_svg = [
        bulb_svg(lx, ly, name, begin=-(idx * 0.14), dur=3.0, size=2.6, halo=9.0, hang=3.6, swing=11.0)
        for lx, ly, name, idx in tree_lights
    ] + [
        bulb_svg(lx, ly, name, begin=-(idx * 0.22), dur=2.6, size=2.1, halo=5.5, hang=2.9, swing=13.0)
        for lx, ly, name, idx in cabin_lights
    ]

    star_halo = (
        f'<g><circle cx="{star_px[0]:.1f}" cy="{star_px[1]:.1f}" r="48" fill="url(#xmas-glow-gold)">'
        f'<animate attributeName="opacity" values="0.58;0.96;0.58" dur="3.0s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{star_px[0]:.1f}" cy="{star_px[1]:.1f}" r="9" fill="#ffe666" filter="url(#xmas-bloom)" opacity="0.90"/>'
        f'<path d="M{star_px[0] - 20:.1f} {star_px[1]:.1f}h40M{star_px[0]:.1f} {star_px[1] - 20:.1f}v40" '
        f'stroke="#FFF4B8" stroke-width="1.2" opacity="0.55">'
        f'<animate attributeName="opacity" values="0.25;0.75;0.25" dur="2.6s" repeatCount="indefinite"/></path></g>'
    )

    # Shimmering aurora borealis ribbons + rare shooting star in upper sky
    aurora = """<g filter="url(#aurora-blur)" opacity="0.44">
  <path d="M90 68 Q210 22 330 56 T590 36 T750 58" fill="none" stroke="url(#aurora-grad)" stroke-width="22" stroke-linecap="round">
    <animate attributeName="opacity" values="0.55;1;0.55" dur="9s" repeatCount="indefinite"/>
  </path>
  <path d="M40 94 Q170 46 310 78 T560 54 T740 82" fill="none" stroke="url(#aurora-grad)" stroke-width="14" stroke-linecap="round" opacity="0.6">
    <animate attributeName="opacity" values="0.85;0.35;0.85" dur="11s" repeatCount="indefinite"/>
  </path>
</g>
<g opacity="0">
  <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.34;0.36;0.41;1" dur="14.0s" repeatCount="indefinite"/>
  <animateTransform attributeName="transform" type="translate" values="0 0;0 0;-130 54;-130 54" keyTimes="0;0.34;0.41;1" dur="14.0s" repeatCount="indefinite"/>
  <line x1="600" y1="22" x2="626" y2="11" stroke="#E0F4FF" stroke-width="1.3" stroke-linecap="round" opacity="0.75"/>
  <circle cx="600" cy="22" r="1.6" fill="#FFFFFF"/>
</g>"""

    snow = snow_layer(W, H, count=72, seed=25, fall_to=GROUND_Y * PX + 6, heat_x=fire_px[0], land_fx=True)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Winter diorama with aurora sky, cozy cabin, 3D Christmas tree wrapped in jewel lights, crackling bonfire, seated pixel person with philosophical thoughts, and collecting snow">
<title>Winter Scene</title>
<defs>
<linearGradient id="sky-bg" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#020510"/>
  <stop offset=".55" stop-color="#06142C"/>
  <stop offset="1" stop-color="#0B1E3D"/>
</linearGradient>
<linearGradient id="aurora-grad" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#00E676"/>
  <stop offset=".45" stop-color="#00C4FF"/>
  <stop offset="1" stop-color="#9D4EDD"/>
</linearGradient>
<filter id="aurora-blur" x="-15%" y="-40%" width="130%" height="180%">
  <feGaussianBlur stdDeviation="11"/>
</filter>
{xmas_defs()}
{pose_defs}
</defs>
<rect width="{W}" height="{H}" fill="url(#sky-bg)"/>
{aurora}
<style>
@media (prefers-reduced-motion:reduce){{.snow{{display:none}}}}
</style>
<g shape-rendering="crispEdges">
{static_rects}
</g>
<g shape-rendering="crispEdges">
{chr(10).join(flame_groups)}
{chr(10).join(embers)}
{chr(10).join(smoke)}
</g>
<g shape-rendering="crispEdges">
{chr(10).join(accum_groups)}
</g>
<g>
{chr(10).join(env_svg)}
</g>
<g>
{chr(10).join(sky_svg)}
</g>
<g>
{chr(10).join(wrap_wires)}
</g>
{star_halo}
<g class="xmas-lights">
{chr(10).join(lights_svg)}
</g>
{man_markup}
<!-- snow -->
{snow}
<!-- /snow -->
</svg>
"""
    svg = card_frame(svg, W, H)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return W, H


def main(argv):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="xmas.svg")
    a = p.parse_args(argv)
    w, h = build(a.out)
    print(f"{a.out}: {w}x{h}px · {os.path.getsize(a.out) / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
