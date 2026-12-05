#!/usr/bin/env python3
"""Switch the whole profile between monochrome and Christmas edition.

Usage:
    python3 tools/theme.py xmas   # festive colors, lights, snow, diorama
    python3 tools/theme.py mono   # original clean monochrome profile
    python3 tools/theme.py auto   # xmas in December, mono Jan-Nov
"""
from __future__ import annotations

import argparse
import datetime
import os
import re

import contrib_svg
import name_svg
import quote_svg
import stack_svg
import xmas_svg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XMAS_IMG = '<img src="xmas.svg" width="100%" alt="Winter diorama with Christmas tree, cabin, bonfire, and snow">'


def toggle_badapple(xmas: bool) -> None:
    path = os.path.join(ROOT, "badapple.svg")
    raw = open(path, encoding="utf-8").read()
    clean = xmas_svg.strip_christmas(raw)
    if xmas:
        clean = clean.replace("font-size:12px;fill:#FFFFFF", "font-size:12px;fill:url(#xmas-ascii)")
        clean = xmas_svg.with_christmas(clean, 781, 383, count=48, seed=41, alpha=0.80, swags=5, y=1.0, droop=3.6)
    clean = xmas_svg.card_frame(clean, 781, 383)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(clean)


def toggle_contrib(xmas: bool) -> None:
    path = os.path.join(ROOT, "contrib.svg")
    raw = open(path, encoding="utf-8").read()
    clean = xmas_svg.strip_christmas(raw)
    lvl_from_mono = {v: k for k, v in contrib_svg.LEVEL.items()}

    def level_of(hex_col: str) -> int:
        return lvl_from_mono.get(hex_col, contrib_svg.XMAS_TO_LEVEL.get(hex_col, 0))

    def recolor_bloom_block(text: str, fill_fn) -> str:
        def _sub(m):
            inner = re.sub(
                r'<rect x="([0-9.]+)" y="([0-9.]+)" width="11" height="11" rx="3" fill="#[^"]+"/>',
                lambda r: f'<rect x="{r.group(1)}" y="{r.group(2)}" width="11" height="11" rx="3" fill="{fill_fn(r)}"/>',
                m.group(2),
            )
            return m.group(1) + inner + m.group(3)
        return re.sub(r'(<g filter="url\(#bloom\)"[^>]*>)(.*?)(</g>)', _sub, text, count=1, flags=re.S)

    if xmas:
        clean = clean.replace("fill:#767676;letter-spacing:.14em", "fill:#1ED968;letter-spacing:.14em;font-weight:700")
        clean = clean.replace("font-weight:500;fill:#FFFFFF;letter-spacing", "font-weight:700;fill:#FFD000;letter-spacing")
        clean = clean.replace('filter="url(#bloom)" opacity=".18"', 'filter="url(#bloom)" opacity=".42"')
        clean = re.sub(
            r'<g transform="translate\(([0-9.]+) ([0-9.]+)\)">\n<rect([^>]*?)fill="(#[^"]+)"',
            lambda m: (
                f'<g transform="translate({m.group(1)} {m.group(2)})">\n'
                f'<rect{m.group(3)}fill="{contrib_svg.xmas_bead(level_of(m.group(4)), int(round((float(m.group(2)) - 57.5) / 14)), int(round((float(m.group(1)) - 26.5) / 14)))}"'
            ),
            clean,
        )
        clean = recolor_bloom_block(
            clean,
            lambda r: contrib_svg.xmas_bead(4, int(round((float(r.group(2)) - 52.0) / 14)), int(round((float(r.group(1)) - 21.0) / 14))),
        )
        clean = xmas_svg.with_christmas(clean, 781, 164, count=36, seed=29, alpha=0.78, swags=5, y=0.5, droop=2.6, shelves=((21, 760, 52, 0.25),))
    else:
        clean = clean.replace("fill:#1ED968;letter-spacing:.14em;font-weight:700", "fill:#767676;letter-spacing:.14em")
        clean = clean.replace("fill:#1ED968;", "fill:#767676;").replace("fill:#38C973;", "fill:#767676;")
        clean = clean.replace("font-weight:700;fill:#FFD000;letter-spacing", "font-weight:500;fill:#FFFFFF;letter-spacing")
        clean = clean.replace("fill:#FFD000;letter-spacing", "fill:#FFFFFF;letter-spacing").replace("fill:#FFD24D;letter-spacing", "fill:#FFFFFF;letter-spacing")
        clean = clean.replace('filter="url(#bloom)" opacity=".42"', 'filter="url(#bloom)" opacity=".18"').replace('filter="url(#bloom)" opacity=".28"', 'filter="url(#bloom)" opacity=".18"')
        clean = re.sub(
            r'<g transform="translate\(([0-9.]+) ([0-9.]+)\)">\n<rect([^>]*?)fill="(#[^"]+)"',
            lambda m: f'<g transform="translate({m.group(1)} {m.group(2)})">\n<rect{m.group(3)}fill="{contrib_svg.LEVEL[level_of(m.group(4))]}"',
            clean,
        )
        clean = recolor_bloom_block(clean, lambda _: "#FFFFFF")

    clean = xmas_svg.card_frame(clean, 781, 164)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(clean)


def toggle_readme(xmas: bool) -> None:
    path = os.path.join(ROOT, "README.md")
    md = open(path, encoding="utf-8").read()
    md = re.sub(r'<img src="xmas\.svg"[^>]*>\n\n', "", md)
    if xmas:
        md = md.replace('<img src="name.svg" width="100%" alt="Kriman">\n\n', f'<img src="name.svg" width="100%" alt="Kriman">\n\n{XMAS_IMG}\n\n', 1)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md)


def apply(mode: str) -> str:
    if mode == "auto":
        mode = "xmas" if datetime.date.today().month == 12 else "mono"
    xmas = mode == "xmas"

    toggle_badapple(xmas)
    toggle_contrib(xmas)
    stack_svg.build(os.path.join(ROOT, "stack.svg"), xmas=xmas)
    quote_svg.build(os.path.join(ROOT, "quote.svg"), xmas=xmas)
    if xmas:
        xmas_svg.build(os.path.join(ROOT, "xmas.svg"))
    name_svg.build(os.path.join(ROOT, "name.svg"), window="invert", film_path=os.path.join(ROOT, "badapple.svg"), xmas=xmas)
    toggle_readme(xmas)
    print(f"theme: {mode}")
    return mode


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=("mono", "xmas", "auto"))
    a = p.parse_args(argv)
    apply(a.mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
