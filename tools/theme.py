#!/usr/bin/env python3
"""Switch the whole profile between Event Horizon (space), monochrome, and Christmas edition.

Usage:
    python3 tools/theme.py space  # unified minimal B&W deep-space single-page profile
    python3 tools/theme.py mono   # original clean monochrome profile
    python3 tools/theme.py xmas   # festive colors, lights, snow, diorama
    python3 tools/theme.py auto   # default theme (space year-round)
"""
from __future__ import annotations

import argparse
import os
import re

import contrib_svg
import name_svg
import plate
import quote_svg
import space_svg
import stack_svg
import xmas_svg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XMAS_IMG = '<img src="xmas.svg" width="100%" alt="Winter diorama with Christmas tree, cabin, bonfire, and snow">'
SPACE_IMG = '<img src="space.svg" width="100%" alt="Kriman — mobile, backend, systems — under a rotating monochrome gravitationally lensed black hole with stars, galaxies, and nebulas">'
FOOTER_LINKS = '[mail](mailto:officialpotato567@gmail.com) · [github](https://github.com/Officialpotatoxsudo)'


def toggle_badapple(mode: str) -> None:
    """Restore pure crisp B&W Bad Apple!! ASCII animation in space mode (zero clutter)."""
    path = os.path.join(ROOT, "badapple.svg")
    if not os.path.isfile(path):
        return
    raw = open(path, encoding="utf-8").read()
    clean = plate.strip_themes(raw)
    if mode == "xmas":
        clean = clean.replace("font-size:12px;fill:#FFFFFF", "font-size:12px;fill:url(#xmas-ascii)")
        clean = xmas_svg.with_christmas(clean, 781, 383, count=48, seed=41, alpha=0.80, swags=5, y=1.0, droop=3.6)
        clean = plate.card_frame(clean, 781, 383, stroke="#1B2432")
    elif mode == "space":
        cache_path = os.path.join(ROOT, "tools", "assets", "badapple_luma.npz")
        try:
            import numpy  # noqa: F401
            has_np = True
        except ImportError:
            has_np = False
        if has_np and os.path.isfile(cache_path):
            import badapple_shader
            badapple_shader.build(path, cache_path=cache_path)
            return
        # Fallback if numpy unavailable (e.g. CI): keep existing badapple.svg borderless
        clean = re.sub(r"\n?<!-- card-def -->.*?<!-- /card-def -->\n?", "\n", clean, flags=re.S)
        clean = clean.replace('<g clip-path="url(#card-clip)">\n', "", 1)
        clean = re.sub(r"\n?<!-- card-border -->.*?<!-- /card-border -->\n?", "\n", clean, flags=re.S)
        clean = re.sub(r'\n?<!-- space-sep -->.*?<!-- /space-sep -->\n?', "\n", clean, flags=re.S)
        sep = (
            '<!-- space-sep -->\n'
            '<line x1="34" y1="0" x2="747" y2="0" stroke="#161616" stroke-width="0.75"/>\n'
            '<line x1="390.5" y1="0" x2="390.5" y2="18" stroke="#FFFFFF" stroke-width="0.8" opacity="0.28"/>\n'
            '<!-- /space-sep -->'
        )
        clean = re.sub(r'\n*</svg>\s*$', f"\n{sep}\n</svg>\n", clean)
        clean = plate.with_space(clean, 781, 383, seed=41, star_count=10, grain_opacity=0.026)
    else:
        clean = re.sub(r'\n?<!-- space-sep -->.*?<!-- /space-sep -->\n?', "\n", clean, flags=re.S)
        clean = plate.card_frame(clean, 781, 383, stroke="#1B2432")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(clean)


def _extract_contrib_from_svg(raw: str) -> tuple[list[dict], int, int] | None:
    """Losslessly extract existing contribution cells/total/active from contrib.svg (<rect> or <circle>)."""
    lvl_map = {
        **{v.upper(): k for k, v in contrib_svg.LEVEL.items()},
        **{k.upper(): v for k, v in contrib_svg.XMAS_TO_LEVEL.items()},
        **{v.upper(): k for k, v in contrib_svg.SPACE_LEVEL.items()},
        "#0A0A0A": 0, "#2E2E2E": 1, "#686868": 2, "#B2B2B2": 3,
    }
    m_aria = re.search(r'aria-label="Contributions:\s*([\d,]+)\s+in the last year,\s*(\d+)\s+active days"', raw)
    total = int(m_aria.group(1).replace(",", "")) if m_aria else 0
    active = int(m_aria.group(2)) if m_aria else 0

    cells = []
    for cx_s, cy_s, hex_col in re.findall(
        r'<g transform="translate\(([0-9.]+) ([0-9.]+)\)">\s*<(?:rect|circle)[^>]*?fill="(#[0-9A-Fa-f]{6})"',
        raw,
    ):
        col = int(round((float(cx_s) - 26.5) / contrib_svg.PITCH))
        row = int(round((float(cy_s) - 57.5) / contrib_svg.PITCH))
        level = lvl_map.get(hex_col.upper(), 0)
        if col >= 0 and row >= 0:
            cells.append({"row": row, "col": col, "level": level, "count": 1 if level > 0 else 0, "date": ""})
    if not cells:
        return None
    if not active:
        active = sum(1 for c in cells if c["level"] > 0)
    return cells, total, active


def toggle_contrib(mode: str) -> None:
    path = os.path.join(ROOT, "contrib.svg")
    raw = open(path, encoding="utf-8").read()
    extracted = _extract_contrib_from_svg(raw)
    if extracted is not None:
        cells, total, active = extracted
        contrib_svg.build(
            cells,
            total,
            active,
            path,
            xmas=(mode == "xmas"),
            space=(mode == "space"),
        )
        return

    clean = plate.strip_themes(raw)
    clean = plate.card_frame(clean, 781, 164, stroke="#141414" if mode == "space" else "#1B2432")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(clean)


def toggle_readme(mode: str) -> None:
    path = os.path.join(ROOT, "README.md")
    if mode == "space":
        # One continuous flush vertical #000000 monolith (no blank-line card gaps!)
        md = (
            '<p align="center">\n'
            f'  {SPACE_IMG}<br>\n'
            '  <img src="badapple.svg" width="100%" alt="Bad Apple!! — 30 seconds rendered with edge-aware monochrome ASCII shader"><br>\n'
            '  <img src="contrib.svg" width="100%" alt="Contributions — past year"><br>\n'
            '  <img src="stack.svg" width="100%" alt="Stack — clients: Flutter, Kotlin, Compose, React, Next, Expo · services: TypeScript, Python, FastAPI, Fastify, Node, Go · data: Postgres, Supabase, Redis, MinIO, Prisma, Room · ops: Docker, Actions, Linux, Cloudflare, Gradle, Git"><br>\n'
            '  <img src="quote.svg" width="100%" alt="Quote — simplicity is prerequisite for reliability, by Edsger W. Dijkstra">\n'
            '</p>\n\n'
            f'<p align="center"><a href="mailto:officialpotato567@gmail.com">mail</a> · <a href="https://github.com/Officialpotatoxsudo">github</a></p>\n'
        )
    elif mode == "xmas":
        md = "\n\n".join([
            '<img src="name.svg" width="100%" alt="Kriman">',
            XMAS_IMG,
            '<img src="badapple.svg" width="100%" alt="Bad Apple!! — 30 seconds of the film rendered as an ASCII filmstrip, looping">',
            '<img src="contrib.svg" width="100%" alt="Contributions — last 12 months">',
            '<img src="stack.svg" width="100%" alt="Stack — clients: Flutter, Kotlin, Compose, React, Next, Expo · services: TypeScript, Python, FastAPI, Fastify, Node, Go · data: Postgres, Supabase, Redis, MinIO, Prisma, Room · ops: Docker, Actions, Linux, Cloudflare, Gradle, Git">',
            '<img src="quote.svg" width="100%" alt="Quote — simplicity is prerequisite for reliability, by Edsger W. Dijkstra">',
            FOOTER_LINKS,
        ]) + "\n"
    else:
        md = "\n\n".join([
            '<img src="name.svg" width="100%" alt="Kriman">',
            '<img src="badapple.svg" width="100%" alt="Bad Apple!! — 30 seconds of the film rendered as an ASCII filmstrip, looping">',
            '<img src="contrib.svg" width="100%" alt="Contributions — last 12 months">',
            '<img src="stack.svg" width="100%" alt="Stack — clients: Flutter, Kotlin, Compose, React, Next, Expo · services: TypeScript, Python, FastAPI, Fastify, Node, Go · data: Postgres, Supabase, Redis, MinIO, Prisma, Room · ops: Docker, Actions, Linux, Cloudflare, Gradle, Git">',
            '<img src="quote.svg" width="100%" alt="Quote — simplicity is prerequisite for reliability, by Edsger W. Dijkstra">',
            FOOTER_LINKS,
        ]) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md)


def apply(mode: str) -> str:
    if mode == "auto":
        mode = "space"
    xmas = mode == "xmas"
    space = mode == "space"

    toggle_badapple(mode)
    toggle_contrib(mode)
    stack_svg.build(os.path.join(ROOT, "stack.svg"), xmas=xmas, space=space)
    quote_svg.build(os.path.join(ROOT, "quote.svg"), xmas=xmas, space=space)
    if xmas:
        xmas_svg.build(os.path.join(ROOT, "xmas.svg"))
    if space:
        space_path = os.path.join(ROOT, "space.svg")
        try:
            import numpy  # noqa: F401
            import PIL  # noqa: F401
            has_render_deps = True
        except ImportError:
            has_render_deps = False
        if has_render_deps or not os.path.isfile(space_path):
            space_svg.build(space_path)
        else:
            print("note: keeping existing space.svg (numpy/Pillow not installed)")
    name_svg.build(
        os.path.join(ROOT, "name.svg"),
        window="invert",
        film_path=os.path.join(ROOT, "badapple.svg"),
        xmas=xmas,
        space=space,
    )
    toggle_readme(mode)
    print(f"theme: {mode}")
    return mode


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=("space", "mono", "xmas", "auto"))
    a = p.parse_args(argv)
    apply(a.mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
