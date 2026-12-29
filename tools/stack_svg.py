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


import plate


SPACE_SECTIONS = [
    ("clients", ["Flutter", "Kotlin", "Compose", "React", "Next", "Expo"]),
    ("services", ["TypeScript", "Python", "FastAPI", "Fastify", "Node", "Go"]),
    ("data", ["Postgres", "Supabase", "Redis", "MinIO", "Prisma", "Room"]),
    ("ops", ["Docker", "Actions", "Linux", "Cloudflare", "Gradle", "Git"]),
]


def build_space(out_path: str) -> tuple[int, int, int]:
    """Redesigned 2x2 Architectural Spec Grid for the monochrome Deep Space theme.

    Four spacious quadrants separated by delicate hairlines with a central '+'
    intersection. Inside each quadrant, 6 sharp dark-obsidian cells arranged in
    a crisp 3x2 grid carry a subtle travelling silver pulse wave.
    """
    h = 264
    pad_x = 34.0
    mid_x = W / 2.0
    top_y = 32.0
    mid_y = 148.0
    col_w = mid_x - pad_x - 20.0
    cell_gap_x = 8.0
    cell_gap_y = 8.0
    cell_w = (col_w - cell_gap_x * 2) / 3.0
    cell_h = 30.0
    period = 7.6

    quads = []
    for qi, (title, items) in enumerate(SPACE_SECTIONS):
        qc = qi % 2
        qr = qi // 2
        qx = pad_x if qc == 0 else mid_x + 20.0
        qy = top_y + 18.0 if qr == 0 else mid_y + 20.0
        q_delay = 0.78 + qi * 0.12

        cells_svg = []
        for idx, name in enumerate(items):
            cc = idx % 3
            cr = idx // 3
            cx_cell = qx + cc * (cell_w + cell_gap_x)
            cy_cell = qy + 20.0 + cr * (cell_h + cell_gap_y)
            # Subtle travelling diagonal illumination wave across the 24 cells
            phase_t = ((qi * 2.1 + cc * 0.65 + cr * 0.9) % period)
            t0 = phase_t / period
            t1 = min(0.98, t0 + 0.08)
            t2 = min(0.99, t0 + 0.22)
            # Build clean strictly monotonic keyTimes
            dot_anim = (
                f'<animate attributeName="opacity" values="0.22;0.95;0.22;0.22" '
                f'keyTimes="0;0.08;0.24;1" dur="{period:.2f}s" begin="-{phase_t:.2f}s" repeatCount="indefinite"/>'
            )
            txt_anim = (
                f'<animate attributeName="fill" values="#C8C8C8;#FFFFFF;#C8C8C8;#C8C8C8" '
                f'keyTimes="0;0.08;0.24;1" dur="{period:.2f}s" begin="-{phase_t:.2f}s" repeatCount="indefinite"/>'
            )
            brd_anim = (
                f'<animate attributeName="stroke" values="#1C1C1C;#4A4A4A;#1C1C1C;#1C1C1C" '
                f'keyTimes="0;0.08;0.24;1" dur="{period:.2f}s" begin="-{phase_t:.2f}s" repeatCount="indefinite"/>'
            )
            cells_svg.append(
                f'    <g>'
                f'<rect x="{cx_cell:.1f}" y="{cy_cell:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" rx="4" '
                f'fill="#060606" stroke="#1C1C1C" stroke-width="0.8">{brd_anim}</rect>'
                f'<circle cx="{cx_cell + 12:.1f}" cy="{cy_cell + cell_h * 0.5:.1f}" r="1.45" fill="#FFFFFF" opacity="0.22">{dot_anim}</circle>'
                f'<text class="tile-txt" x="{cx_cell + 21:.1f}" y="{cy_cell + cell_h * 0.5 + 3.8:.1f}">{esc(name)}{txt_anim}</text>'
                f'</g>'
            )

        quads.append(
            f'  <g opacity="0">'
            f'<animate attributeName="opacity" values="0;1" dur="0.7s" begin="{q_delay:.2f}s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 6;0 0" dur="0.7s" begin="{q_delay:.2f}s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>'
            f'<text class="q-title" x="{qx:.1f}" y="{qy + 6:.1f}">{esc(title)}</text>'
            f'<text class="q-cnt" x="{qx + col_w:.1f}" y="{qy + 6:.1f}" text-anchor="end">{len(items)}</text>\n'
            + "\n".join(cells_svg)
            + "\n  </g>"
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Stack — clients: Flutter, Kotlin, Compose, React, Next, Expo; services: TypeScript, Python, FastAPI, Fastify, Node, Go; data: Postgres, Supabase, Redis, MinIO, Prisma, Room; ops: Docker, Actions, Linux, Cloudflare, Gradle, Git">
<title>Stack</title>
<defs>
<radialGradient id="st-center-glow" cx="50%" cy="56%" r="36%">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.08"/>
  <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
</radialGradient>
<filter id="st-boot" x="-6%" y="-10%" width="112%" height="120%">
  <feGaussianBlur stdDeviation="0">
    <animate attributeName="stdDeviation" values="8;0" dur="1.1s" begin="0.70s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
  </feGaussianBlur>
</filter>
</defs>
<rect width="{W}" height="{h}" fill="#000000"/>
<style>
.sec-hd{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-size:10px;fill:#585858;letter-spacing:.18em}}
.q-title{{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Inter,sans-serif;font-size:10.5px;font-weight:500;fill:#828282;letter-spacing:.20em;text-transform:uppercase}}
.q-cnt{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-size:9.5px;fill:#424242}}
.tile-txt{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-size:11px;fill:#C8C8C8;letter-spacing:.01em}}
@media (prefers-reduced-motion:reduce){{.space-anim animate,.space-anim animateTransform{{display:none}}}}
</style>
<line x1="{mid_x:.1f}" y1="8" x2="{mid_x:.1f}" y2="8" stroke="#181818" stroke-width="0.75">
  <animate attributeName="x1" values="{mid_x:.1f};{pad_x:.1f}" dur="0.85s" begin="0.62s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
  <animate attributeName="x2" values="{mid_x:.1f};{W - pad_x:.1f}" dur="0.85s" begin="0.62s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
</line>
<rect width="{W}" height="{h}" fill="url(#st-center-glow)" pointer-events="none"/>
<text class="sec-hd" x="{pad_x:.1f}" y="28" opacity="0">stack<animate attributeName="opacity" values="0;1" dur="0.8s" begin="0.68s" fill="freeze"/></text>
<g class="space-anim" filter="url(#st-boot)">
  <!-- Clean architectural hairline cross expanding outward from center on load -->
  <line x1="{mid_x:.1f}" y1="{mid_y:.1f}" x2="{mid_x:.1f}" y2="{mid_y:.1f}" stroke="#161616" stroke-width="0.75">
    <animate attributeName="y1" values="{mid_y:.1f};42" dur="0.85s" begin="0.74s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
    <animate attributeName="y2" values="{mid_y:.1f};{h - 18}" dur="0.85s" begin="0.74s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
  </line>
  <line x1="{mid_x:.1f}" y1="{mid_y:.1f}" x2="{mid_x:.1f}" y2="{mid_y:.1f}" stroke="#161616" stroke-width="0.75">
    <animate attributeName="x1" values="{mid_x:.1f};{pad_x:.1f}" dur="0.85s" begin="0.74s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
    <animate attributeName="x2" values="{mid_x:.1f};{W - pad_x:.1f}" dur="0.85s" begin="0.74s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
  </line>
  <path d="M{mid_x - 4.5:.1f} {mid_y:.1f}H{mid_x + 4.5:.1f}M{mid_x:.1f} {mid_y - 4.5:.1f}V{mid_y + 4.5:.1f}" stroke="#FFFFFF" stroke-width="0.85" opacity="0">
    <animate attributeName="opacity" values="0;0.9;0.34" keyTimes="0;0.45;1" dur="1.1s" begin="0.72s" fill="freeze"/>
  </path>
{chr(10).join(quads)}
</g>
</svg>
"""
    svg = plate.with_space(svg, W, h, seed=31, star_count=10, grain_opacity=0.030)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return W, h, len(SPACE_SECTIONS)


def build(out_path: str, snow: bool = False, xmas: bool = False, space: bool = False) -> tuple[int, int, int]:
    if space:
        return build_space(out_path)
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
        svg = with_christmas(svg, W, h, count=14, seed=31, alpha=0.55, swags=5, y=0.5, droop=2.6, shelves=(), border=False)
    elif snow:
        from xmas_svg import with_snow
        svg = with_snow(svg, W, h, count=14, seed=31, alpha=0.52, border=False)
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
    p.add_argument("--space", action="store_true")
    a = p.parse_args(argv)
    w, h, n = build(a.out, snow=a.snow, xmas=a.xmas, space=a.space)
    print(f"{a.out}: {n} rows · {w}x{h}px · "
          f"{os.path.getsize(a.out) / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
