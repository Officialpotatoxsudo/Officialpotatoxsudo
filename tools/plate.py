#!/usr/bin/env python3
"""Shared framing, monochrome film grain, and theme-cleanup helpers for plates.

Pure SVG + SMIL only — no JavaScript, no external URLs.
"""
from __future__ import annotations

import re


def card_frame(svg: str, w: int, h: int, rx: int = 6, stroke: str = "#1B2432") -> str:
    """Idempotently round plate corners (rx) and add a hairline border."""
    svg = re.sub(r"\n?<!-- card-def -->.*?<!-- /card-def -->\n?", "\n", svg, flags=re.S)
    svg = svg.replace('<g clip-path="url(#card-clip)">\n', "", 1)
    svg = re.sub(r"\n?<!-- card-border -->.*?<!-- /card-border -->\n?", "\n", svg, flags=re.S)
    cdef = (
        "<!-- card-def -->\n"
        f'<clipPath id="card-clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>\n'
        "<!-- /card-def -->"
    )
    if "</defs>" in svg:
        svg = svg.replace("</defs>", f"{cdef}\n</defs>", 1)
    else:
        svg = re.sub(
            r"(<svg\b[^>]*>(?:\s*<title>.*?</title>)?)",
            rf"\1\n<defs>\n{cdef}\n</defs>",
            svg,
            count=1,
            flags=re.S,
        )
    svg = svg.replace("</defs>\n", '</defs>\n<g clip-path="url(#card-clip)">\n', 1)
    border = (
        "<!-- card-border -->\n</g>\n"
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" '
        f'fill="none" stroke="{stroke}"/>\n'
        "<!-- /card-border -->"
    )
    return re.sub(r"\n*</svg>\s*$", f"\n{border}\n</svg>\n", svg)


def grain_defs(fid: str = "plate-grain", freq: float = 0.78, octaves: int = 2, seed: int = 7) -> str:
    """SVG monochrome silver-halide film grain filter definition."""
    return (
        f'<filter id="{fid}" x="0%" y="0%" width="100%" height="100%" color-interpolation-filters="sRGB">'
        f'<feTurbulence type="fractalNoise" baseFrequency="{freq:.2f}" numOctaves="{octaves}" '
        f'stitchTiles="stitch" seed="{seed}" result="g"/>'
        f'<feColorMatrix type="saturate" values="0" in="g" result="gm"/>'
        f'<feComponentTransfer in="gm">'
        f'<feFuncR type="linear" slope="1.25" intercept="-0.12"/>'
        f'<feFuncG type="linear" slope="1.25" intercept="-0.12"/>'
        f'<feFuncB type="linear" slope="1.25" intercept="-0.12"/>'
        f'<feFuncA type="linear" slope="1" intercept="0"/>'
        f'</feComponentTransfer>'
        f'</filter>'
    )


def strip_themes(svg: str) -> str:
    """Remove xmas/snow/space overlays cleanly and sanitize stray CSS braces."""
    for tag in ("xmas-defs", "xmas", "snow", "space-defs", "space"):
        svg = re.sub(rf"\n?<!-- {tag} -->.*?<!-- /{tag} -->\n?", "\n", svg, flags=re.S)
    svg = re.sub(
        r"@media \(prefers-reduced-motion:reduce\)\{\.(?:snow|space-anim)[^}]*\}\n?",
        "",
        svg,
    )

    def _clean_style(m: re.Match[str]) -> str:
        css = m.group(1)
        lines = []
        depth = 0
        for line in css.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped == "}" and depth == 0:
                # Drop orphaned closing braces left behind by earlier regex strips.
                continue
            depth += stripped.count("{") - stripped.count("}")
            if depth < 0:
                depth = 0
                continue
            lines.append(line)
        return "<style>\n" + "\n".join(lines) + "\n</style>"

    svg = re.sub(r"<style>(.*?)</style>", _clean_style, svg, flags=re.S)
    svg = re.sub(r"<defs>\s*</defs>\n?", "", svg)
    svg = re.sub(r"\n+</svg>", "\n</svg>", svg)
    svg = svg.replace("fill:url(#xmas-ascii)", "fill:#FFFFFF")
    svg = svg.replace("fill:url(#space-ascii)", "fill:#FFFFFF")
    return svg


def space_frame_overlay(w: int, h: int, seed: int = 19, star_count: int = 18, grain_opacity: float = 0.045) -> tuple[str, str]:
    """Return (defs_block, overlay_block) for deep-space film grain, star specks, and hairline corner ticks."""
    import random

    rng = random.Random(seed)
    stars = []
    for i in range(star_count):
        # Bias stars delicately along the outer perimeter so text stays razor sharp.
        if rng.random() < 0.72:
            if rng.random() < 0.5:
                x = rng.uniform(6, 56) if rng.random() < 0.5 else rng.uniform(w - 56, w - 6)
                y = rng.uniform(6, h - 6)
            else:
                x = rng.uniform(6, w - 6)
                y = rng.uniform(6, 28) if rng.random() < 0.5 else rng.uniform(h - 28, h - 6)
        else:
            x = rng.uniform(8, w - 8)
            y = rng.uniform(8, h - 8)
        r = rng.choice((0.55, 0.7, 0.9, 1.15))
        op = rng.uniform(0.18, 0.58)
        dur = rng.uniform(4.6, 9.8)
        begin = -rng.uniform(0, dur)
        stars.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="#FFFFFF" opacity="{op:.2f}">'
            f'<animate attributeName="opacity" values="{op * 0.35:.2f};{op:.2f};{op * 0.35:.2f}" '
            f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
        )

    defs = (
        "<!-- space-defs -->\n"
        f"{grain_defs(f'space-grain-{seed}', freq=0.82, octaves=2, seed=seed)}\n"
        "<!-- /space-defs -->"
    )
    overlay = (
        "<!-- space -->\n"
        f'<g class="space-stars" pointer-events="none">\n'
        + "\n".join(stars)
        + "\n</g>\n"
        f'<rect class="space-grain" width="{w}" height="{h}" filter="url(#space-grain-{seed})" '
        f'opacity="{grain_opacity:.3f}" pointer-events="none"/>\n'
        "<!-- /space -->"
    )
    return defs, overlay


def with_space(svg: str, w: int, h: int, seed: int = 19, star_count: int = 18, grain_opacity: float = 0.045) -> str:
    """Attach subtle monochrome deep-space dust, corner fiducials, and film grain to an SVG plate."""
    svg = strip_themes(svg)
    defs, overlay = space_frame_overlay(w, h, seed=seed, star_count=star_count, grain_opacity=grain_opacity)
    if "</defs>" in svg:
        svg = svg.replace("</defs>", f"{defs}\n</defs>", 1)
    else:
        svg = re.sub(
            r"(<svg\b[^>]*>(?:\s*<title>.*?</title>)?)",
            rf"\1\n<defs>\n{defs}\n</defs>",
            svg,
            count=1,
            flags=re.S,
        )
    if "@media (prefers-reduced-motion:reduce)" not in svg:
        style_rule = "@media (prefers-reduced-motion:reduce){.space-anim,.space-stars animate{display:none}}\n"
        if "</style>" in svg:
            svg = svg.replace("</style>", f"{style_rule}</style>", 1)
    return re.sub(r"\n*</svg>\s*$", f"\n{overlay}\n</svg>\n", svg)
