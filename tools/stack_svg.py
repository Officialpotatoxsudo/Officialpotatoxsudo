#!/usr/bin/env python3
"""Bake the stack plate: four layers, one signal, no badges.

Same field and type as the film so the two read as one instrument. A pulse
runs the rail once per loop; as it reaches a row, a soft crest travels the
tech string, lifting and brightening each character in turn.

Usage:
    python3 tools/stack_svg.py --out stack.svg
"""
from __future__ import annotations

import argparse
import os

BG = "#000000"
RULE = "#141414"
RAIL = "#1A1A1A"
DIM = "#474747"      # index
MID = "#7C7C7C"      # layer name
HOT = "#FFFFFF"      # wave crest
PULSE = "#FFFFFF"

FS = 12.0        # tech size
ADV = 7.2        # monospace advance
W = 781
ROWH = 38
TOP = 18
RAIL_X = 21
IDX_X = 39
LAYER_X = 69
TECH_X = 175

PERIOD = 9.0      # loop, seconds
ROW_START = 0.38  # first crest
ROW_STEP = 0.50   # crest to crest
CHAR_STEP = 0.026 # per character
REST_OP = 0.66    # idle glyph brightness
LIFT = 2.2        # px each character rises at the crest
BLUR = 2.8        # crest halo blur

ROWS = [
    ("01", "CLIENT", "flutter · kotlin · compose · react · next · expo"),
    ("02", "SERVER", "typescript · python · fastapi · fastify · node · go"),
    ("03", "DATA", "postgres · supabase · redis · minio · prisma · room"),
    ("04", "OPS", "docker · actions · linux · cloudflare · gradle · git"),
]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


XMAS_LAYER_COLORS = ("#FF4757", "#2ED573", "#FFD24D", "#54B8FF")
XMAS_TECH_COLORS = ("#F5F8FC", "#F5F8FC", "#F5F8FC", "#F5F8FC")


def wave(text: str, base: float, y: float, halo: bool = False, fill_col: str | None = None) -> str:
    """One <text> per glyph, each with its own crest delay.

    halo=True draws the blur source: it has no lift and is invisible at rest,
    so only the passing crest glows.
    """
    out = []
    lo, hi = ("0", "1") if halo else (str(REST_OP), "1")
    fill_attr = "" if fill_col is None else f' style="fill:{fill_col}"'
    for j, ch in enumerate(text):
        if ch == " ":
            continue
        t0 = (base + j * CHAR_STEP) / PERIOD
        t1 = (base + j * CHAR_STEP + 0.22) / PERIOD
        t2 = (base + j * CHAR_STEP + 0.40) / PERIOD
        t3 = (base + j * CHAR_STEP + 1.20) / PERIOD
        times = f"0;{t0:.5f};{t1:.5f};{t2:.5f};{t3:.5f};1"
        splines = "0 0 1 1;.2 .1 .3 1;0 0 1 1;.4 0 .6 1;0 0 1 1"
        anim = (f'<animate attributeName="opacity" calcMode="spline" keySplines="{splines}" '
                f'values="{lo};{lo};{hi};{hi};{lo};{lo}" '
                f'keyTimes="{times}" dur="{PERIOD:.3f}s" repeatCount="indefinite"/>')
        if not halo:
            anim += (f'<animateTransform attributeName="transform" type="translate" calcMode="spline" '
                     f'keySplines="{splines}" values="0 0;0 0;0 {-LIFT};0 {-LIFT};0 0;0 0" '
                     f'keyTimes="{times}" dur="{PERIOD:.3f}s" repeatCount="indefinite"/>')
        out.append(
            f'    <text class="tech" x="{TECH_X + j * ADV:.1f}" y="{y:.1f}" '
            f'opacity="{lo}"{fill_attr}>{esc(ch)}{anim}</text>')
    return "\n".join(out)


def row(i: int, xmas: bool = False) -> str:
    idx, layer, tech = ROWS[i]
    top = TOP + i * ROWH
    base = top + 25
    start = ROW_START + i * ROW_STEP
    rule_col = "#17261B" if xmas else RULE
    layer_attr = f' style="fill:{XMAS_LAYER_COLORS[i]}"' if xmas else ""
    halo_col = "#FFD24D" if xmas else None
    tech_col = XMAS_TECH_COLORS[i] if xmas else None

    return f"""  <g>
    <line x1="{RAIL_X}" y1="{top + ROWH - 1}" x2="{W - RAIL_X}" y2="{top + ROWH - 1}" stroke="{rule_col}"/>
    <text class="idx" x="{IDX_X}" y="{base}">{idx}</text>
    <text class="layer" x="{LAYER_X}" y="{base}"{layer_attr}>{layer}</text>
    <g filter="url(#soft)" opacity=".65">
{wave(tech, start, base, halo=True, fill_col=halo_col)}
    </g>
{wave(tech, start, base, fill_col=tech_col)}
  </g>"""


def build(out_path: str, snow: bool = False, xmas: bool = False) -> tuple[int, int, int]:
    h = TOP + len(ROWS) * ROWH + 14
    rows = "\n".join(row(i, xmas=xmas) for i in range(len(ROWS)))
    pulse_end = ROW_START + (len(ROWS) - 1) * ROW_STEP
    pulse_y0 = TOP + 7
    pulse_y1 = TOP + (len(ROWS) - 1) * ROWH + 7
    rail_col = "#1A2E20" if xmas else RAIL
    pulse_col = "#FFD24D" if xmas else PULSE

    bold = ";font-weight:700" if xmas else ""
    tech_bold = ";font-weight:600" if xmas else ""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Stack: Flutter, Kotlin, Compose, React, Next, Expo for clients; TypeScript, Python, FastAPI, Fastify, Node, Go for services; Postgres, Supabase, Redis, MinIO, Prisma, Room for data; Docker, Actions, Linux, Cloudflare, Gradle, Git for ops">
<title>Stack</title>
<defs>
<filter id="soft" x="-4%" y="-60%" width="108%" height="220%">
  <feGaussianBlur stdDeviation="{BLUR}"/>
</filter>
</defs>
<rect width="{W}" height="{h}" fill="{BG}"/>
<style>
text{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-size:{FS:.0f}px;fill:{HOT}}}
.idx{{font-size:9px;fill:{DIM};letter-spacing:.06em{bold}}}
.layer{{font-size:9px;fill:{MID};letter-spacing:.18em{bold}}}
.tech{{fill:{HOT}{tech_bold}}}
</style>
<rect x="{RAIL_X}" y="{TOP}" width="1" height="{len(ROWS) * ROWH}" fill="{rail_col}"/>
<g opacity="0">
  <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{ROW_START / PERIOD - 0.01:.5f};{(pulse_end + 0.1) / PERIOD:.5f};{(pulse_end + 0.2) / PERIOD:.5f};1" dur="{PERIOD:.3f}s" repeatCount="indefinite"/>
  <rect x="{RAIL_X - 1}" y="{pulse_y0}" width="3" height="24" fill="{pulse_col}" opacity="0.70">
    <animate attributeName="y" values="{pulse_y0};{pulse_y0};{pulse_y1};{pulse_y1}" keyTimes="0;{ROW_START / PERIOD:.5f};{pulse_end / PERIOD:.5f};1" dur="{PERIOD:.3f}s" repeatCount="indefinite"/>
  </rect>
</g>
{rows}
</svg>
"""
    if xmas:
        from xmas_svg import with_christmas
        shelves = tuple((RAIL_X, W - RAIL_X, TOP + (i + 1) * ROWH - 1, 0.34) for i in range(len(ROWS)))
        svg = with_christmas(svg, W, h, count=36, seed=31, alpha=0.78, swags=5, y=0.5, droop=2.6, shelves=shelves)
    elif snow:
        from xmas_svg import with_snow
        svg = with_snow(svg, W, h, count=36, seed=31, alpha=0.72)
    from xmas_svg import card_frame
    svg = card_frame(svg, W, h)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return W, h, len(ROWS)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="stack.svg")
    p.add_argument("--snow", action="store_true")
    p.add_argument("--xmas", action="store_true")
    a = p.parse_args(argv)
    w, h, n = build(a.out, snow=a.snow, xmas=a.xmas)
    print(f"{a.out}: {n} rows · {w}x{h}px · "
          f"{os.path.getsize(a.out) / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
