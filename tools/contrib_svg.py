#!/usr/bin/env python3
"""Bake the contribution plate: a year of work as a breathing bead field.

The public contribution calendar is read from GitHub, its real levels are
kept, and the 53 x 7 grid is drawn in monochrome. Beads pour in from the left,
then keep moving: a slow swell travels through the field and a glass glint
crosses it. The total is the only number on the plate.

Usage:
    python3 tools/contrib_svg.py --out contrib.svg
    python3 tools/contrib_svg.py --html saved.html --out contrib.svg
"""
from __future__ import annotations

import argparse
import os
import re
import urllib.request

USER = "Officialpotatoxsudo"
URL = "https://github.com/users/{}/contributions"

BG = "#000000"
W = 781
H = 164
PITCH = 14
GAP = 3
CELL = PITCH - GAP
COLS_MAX = 54
Y0 = 52

LEVEL = {0: "#0E0E0E", 1: "#464646", 2: "#7E7E7E", 3: "#B4B4B4", 4: "#FFFFFF"}

TOTAL_FS = 26
LABEL_FS = 11
BASE = 33

POUR_START = 0.4     # first column starts
POUR_STEP = 0.04     # seconds between columns
POUR_DUR = 0.55
POUR_RISE = 7

BREATH = 9.0
DIM = 0.78
SCALE = 1.12

GLINT = 12.0
GLINT_TILE = 700.0
GLINT_PEAK = 0.22

TAG = re.compile(r"<td\b[^>]*>")
ATTR = re.compile(r'([\w:-]+)="([^"]*)"')
TIP = re.compile(
    r'<tool-tip\b[^>]*\bfor="(contribution-day-component-\d+-\d+)"[^>]*>(.*?)</tool-tip>',
    re.S,
)
TOTAL_H2 = re.compile(r"([\d,]+)\s+contributions\s+in the last year")


def fetch(user: str) -> str:
    req = urllib.request.Request(
        URL.format(user), headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse(html: str) -> tuple[list[dict], int, int]:
    counts = {}
    for cid, text in TIP.findall(html):
        m = re.search(r"(\d+)\s+contribution", text)
        counts[cid] = int(m.group(1)) if m else 0

    cells = []
    for tag in TAG.findall(html):
        a = dict(ATTR.findall(tag))
        if "data-date" not in a or "data-level" not in a:
            continue
        m = re.search(r"contribution-day-component-(\d+)-(\d+)", a.get("id", ""))
        if not m:
            continue
        cells.append(
            {
                "date": a["data-date"],
                "row": int(m.group(1)),
                "col": int(m.group(2)),
                "level": int(a["data-level"]),
                "count": counts.get(a.get("id", ""), 0),
            }
        )

    if not cells:
        raise SystemExit("no contribution cells found")

    total = sum(c["count"] for c in cells)
    active = sum(1 for c in cells if c["count"] > 0)
    cells.sort(key=lambda c: c["date"])

    h2 = TOTAL_H2.search(html)
    if h2 and int(h2.group(1).replace(",", "")) != total:
        print(f"note: page total {h2.group(1)} vs summed {total:,}")

    return cells, total, active


XMAS_2 = ("#00B84D", "#00B84D", "#00B84D", "#E6243C", "#00B84D", "#E09A00", "#0094D4")
XMAS_3 = ("#00E65B", "#F51D36", "#FFB703", "#00B4FF", "#FF2A85")
XMAS_4 = ("#FFD000", "#FF1E38", "#00FF6A", "#00D4FF", "#FFFFFF")

# Every XMAS color maps uniquely back to its level 0..4 for lossless mono revert
XMAS_TO_LEVEL = {
    "#0A100D": 0,
    "#0B6E31": 1,
    **{c: 2 for c in XMAS_2},
    **{c: 3 for c in XMAS_3},
    **{c: 4 for c in XMAS_4},
}


SPACE_LEVEL = {0: "#1B1B1B", 1: "#4C4C4C", 2: "#888888", 3: "#C8C8C8", 4: "#FFFFFF"}
SPACE_RADIUS = {0: 1.45, 1: 2.35, 2: 3.30, 3: 4.15, 4: 4.85}
SPACE_TO_LEVEL = {v: k for k, v in SPACE_LEVEL.items()}


def xmas_bead(level: int, row: int, col: int) -> str:
    if level == 0:
        return "#0A100D"
    if level == 1:
        return "#0B6E31"
    if level == 2:
        return XMAS_2[(row * 5 + col * 3) % len(XMAS_2)]
    if level == 3:
        return XMAS_3[(row * 7 + col * 3) % len(XMAS_3)]
    return XMAS_4[(row * 5 + col * 3) % len(XMAS_4)]


def build(cells: list[dict], total: int, active: int, out_path: str, snow: bool = False, xmas: bool = False, space: bool = False) -> tuple[int, int]:
    cols = max(c["col"] for c in cells) + 1
    if cols > COLS_MAX:
        raise SystemExit(f"calendar has {cols} columns, widen the plate")
    rows = max(c["row"] for c in cells) + 1

    grid_w = (cols - 1) * PITCH + CELL
    grid_h = (rows - 1) * PITCH + CELL
    x0 = (W - grid_w) / 2
    x1 = x0 + grid_w
    mid_col = (cols - 1) / 2.0

    by_pos = {(c["row"], c["col"]): c for c in cells}

    if space:
        # Compute real stats strictly from the calendar cells (zero synthetic numbers!)
        ordered = sorted(cells, key=lambda c: (c["col"], c["row"]))
        best_streak = cur = 0
        for c in ordered:
            if c["level"] > 0:
                cur += 1
                if cur > best_streak:
                    best_streak = cur
            else:
                cur = 0
        consistency = int(round(100.0 * active / max(1, len(ordered))))

        out = []
        sh = 200
        pad_x = 34.0
        gx0 = pad_x
        g_w = W - pad_x * 2
        pitch = g_w / max(1, cols - 1)
        gy0 = 74.0
        g_step_y = 14.0
        months = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")

        out.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{sh}" '
            f'viewBox="0 0 {W} {sh}" role="img" '
            f'aria-label="Contributions: {total:,} in the last year, {active} active days">'
        )
        out.append("<title>Contributions</title>")
        out.append("<defs>")
        out.append(
            '<filter id="bloom" x="-120%" y="-120%" width="340%" height="340%">'
            '<feGaussianBlur stdDeviation="4.5"/></filter>'
        )
        out.append(
            '<filter id="numblur" x="-50%" y="-120%" width="200%" height="340%">'
            '<feGaussianBlur stdDeviation="0">'
            '<animate attributeName="stdDeviation" values="10;0" dur="1.3s" begin=".2s" '
            'fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>'
            "</feGaussianBlur></filter>"
        )
        out.append(
            f"""<linearGradient id="glint" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{GLINT_TILE:.0f}" y2="{GLINT_TILE * .2:.0f}" spreadMethod="repeat">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset=".42" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset=".50" stop-color="#FFFFFF" stop-opacity="0.28"/>
  <stop offset=".58" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="0 0;{GLINT_TILE:.0f} {GLINT_TILE * .2:.0f}" dur="11s" repeatCount="indefinite"/>
</linearGradient>"""
        )
        out.append("</defs>")
        out.append(f'<rect width="{W}" height="{sh}" fill="{BG}"/>')
        out.append("<style>")
        out.append(
            'text{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Inter,sans-serif}'
            '.mono{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace}'
            '.c-cap{font-size:10px;fill:#585858;letter-spacing:.18em}'
            '.c-num{font-size:28px;font-weight:300;fill:#FFFFFF;letter-spacing:.01em}'
            '.c-stat{font-size:10.5px;fill:#8A8A8A;letter-spacing:.08em}'
            '.c-mon{font-size:9px;fill:#444444;letter-spacing:.12em}'
        )
        out.append("</style>")

        # Top subtle section divider draws outward from center on load
        out.append(
            f'<line x1="{W / 2:.1f}" y1="8" x2="{W / 2:.1f}" y2="8" stroke="#181818" stroke-width="0.75">'
            f'<animate attributeName="x1" values="{W / 2:.1f};{pad_x:.1f}" dur="0.85s" begin="0.45s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>'
            f'<animate attributeName="x2" values="{W / 2:.1f};{W - pad_x:.1f}" dur="0.85s" begin="0.45s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>'
            f'</line>'
        )

        # Left: primary metric · Right: honest secondary stats
        out.append(
            f'<g filter="url(#numblur)" opacity="0">'
            f'<animate attributeName="opacity" values="0;1" dur="1.0s" begin=".2s" fill="freeze"/>'
            f'<text class="c-num mono" x="{pad_x:.1f}" y="48">{total:,}</text>'
            f'<text class="c-cap mono" x="{pad_x + 108:.1f}" y="44">contributions · past year</text>'
            f'</g>'
        )
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".9s" begin=".35s" fill="freeze"/>'
            f'<text class="c-stat mono" x="{W - pad_x:.1f}" y="45" text-anchor="end">'
            f'{active} days active · {best_streak}d best streak · {consistency}%</text></g>'
        )

        # Bloom behind bright magnitude nodes (fades up smoothly on startup!)
        out.append(
            '<g filter="url(#bloom)" opacity="0">'
            '<animate attributeName="opacity" values="0;0;0.48" keyTimes="0;0.42;1" dur="1.75s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.22 1 .36 1"/>'
        )
        for c in cells:
            if c["level"] < 3:
                continue
            cx_b = gx0 + c["col"] * pitch
            cy_b = gy0 + c["row"] * g_step_y
            out.append(f'<circle cx="{cx_b:.1f}" cy="{cy_b:.1f}" r="{SPACE_RADIUS[c["level"]] + 0.8:.2f}" fill="#FFFFFF"/>')
        out.append("</g>")

        # Star-magnitude constellation grid (radial center-out ripple reveal)
        out.append("<g>")
        for col in range(cols):
            begin = 0.58 + abs(col - mid_col) * 0.028
            out.append(
                f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur="0.5s" '
                f'begin="{begin:.2f}s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>'
            )
            for row in range(rows):
                c = by_pos.get((row, col))
                if not c:
                    continue
                # Encode exact original coords via transform translate so theme.py extracts losslessly!
                cx_orig = x0 + col * PITCH + CELL / 2
                cy_orig = Y0 + row * PITCH + CELL / 2
                cx = gx0 + col * pitch
                cy = gy0 + row * g_step_y
                dx_s = cx - cx_orig
                dy_s = cy - cy_orig
                phase = (col * 0.13 + row * 0.19) % BREATH
                phase_s = "0" if abs(phase) < 0.0005 else f"-{phase:.3f}"
                rad = SPACE_RADIUS[c["level"]]
                col_hex = SPACE_LEVEL[c["level"]]
                out.append(
                    f'<g transform="translate({cx_orig:.1f} {cy_orig:.1f})">'
                    f'<circle cx="{dx_s:.2f}" cy="{dy_s:.2f}" r="{rad:.2f}" fill="{col_hex}" opacity="1">'
                    f'<animate attributeName="opacity" values="{DIM};1;{DIM}" keyTimes="0;.5;1" '
                    f'dur="{BREATH:.3f}s" begin="{phase_s}s" repeatCount="indefinite" '
                    f'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1"/>'
                    f'</circle></g>'
                )
            out.append("</g>")
        out.append("</g>")

        # Quiet month scale along bottom edge
        for i, m in enumerate(months):
            mx = gx0 + (i / 11.0) * g_w
            anchor = "start" if i == 0 else "end" if i == 11 else "middle"
            out.append(f'<text class="c-mon mono" x="{mx:.1f}" y="186" text-anchor="{anchor}">{m}</text>')

        out.append("</svg>")
        svg = "\n".join(out) + "\n"
        import plate
        svg = plate.with_space(svg, W, sh, seed=29, star_count=10, grain_opacity=0.032)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        return W, sh

    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Contributions: {total:,} in the last year, {active} active days">'
    )
    out.append("<title>Contributions</title>")
    out.append("<defs>")
    out.append(
        f"""<linearGradient id="glint" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{GLINT_TILE:.0f}" y2="{GLINT_TILE * .2:.0f}" spreadMethod="repeat">
  <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset=".26" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset=".36" stop-color="#FFFFFF" stop-opacity=".05"/>
  <stop offset=".46" stop-color="#FFFFFF" stop-opacity=".16"/>
  <stop offset=".50" stop-color="#FFFFFF" stop-opacity="{GLINT_PEAK:.2f}"/>
  <stop offset=".54" stop-color="#FFFFFF" stop-opacity=".16"/>
  <stop offset=".64" stop-color="#FFFFFF" stop-opacity=".05"/>
  <stop offset=".74" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="0 0;{GLINT_TILE:.0f} {GLINT_TILE * .2:.0f}" dur="{GLINT:.3f}s" repeatCount="indefinite"/>
</linearGradient>"""
    )
    out.append(
        '<filter id="numblur" x="-50%" y="-120%" width="200%" height="340%">'
        '<feGaussianBlur stdDeviation="0">'
        '<animate attributeName="stdDeviation" values="12;0" dur="1.6s" begin=".4s" '
        'fill="freeze" calcMode="spline" keySplines=".37 0 .2 1"/>'
        "</feGaussianBlur></filter>"
    )
    out.append(
        '<filter id="bloom" x="-120%" y="-120%" width="340%" height="340%">'
        '<feGaussianBlur stdDeviation="5"/></filter>'
    )
    out.append("</defs>")
    out.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    out.append("<style>")
    out.append(
        'text{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,'
        'Consolas,"Liberation Mono",monospace}'
    )
    lbl_col = "#1ED968" if xmas else "#707070" if space else "#767676"
    tot_col = "#FFD000" if xmas else "#FFFFFF"
    lbl_wt = ";font-weight:700" if xmas else ""
    tot_wt = 700 if xmas else 500
    tot_anchor = "start" if space else "end"
    out.append(
        f".lbl{{font-size:{LABEL_FS}px;fill:{lbl_col};letter-spacing:.14em{lbl_wt}}}"
    )
    out.append(
        f".tot{{font-size:{TOTAL_FS}px;font-weight:{tot_wt};fill:{tot_col};"
        f"letter-spacing:.02em;text-anchor:{tot_anchor}}}"
    )
    out.append("</style>")

    if space:
        # Clean quiet astronomical header — real data only, zero filler jargon
        out.append(
            f'<g filter="url(#numblur)" opacity="0">'
            f'<animate attributeName="opacity" values="0;1" dur="1.15s" begin=".22s" fill="freeze"/>'
            f'<text class="tot" x="{x0:.1f}" y="{BASE + 4}">{total:,}</text></g>'
        )
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".9s" '
            f'begin=".15s" fill="freeze" calcMode="spline" keySplines=".4 0 .2 1"/>'
            f'<text class="lbl" x="{x1:.1f}" y="{BASE - 2}" text-anchor="end">'
            f'contributions · past year</text></g>'
        )
        out.append(
            f'<line x1="{x0:.1f}" y1="{Y0 - 7:.1f}" x2="{x1:.1f}" y2="{Y0 - 7:.1f}" '
            f'stroke="#161616" stroke-width="0.75"/>'
        )
    else:
        # label
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".9s" '
            f'begin=".15s" fill="freeze" calcMode="spline" keySplines=".4 0 .2 1"/>'
            f'<text class="lbl" x="{x0:.1f}" y="{BASE}">CONTRIBUTIONS · LAST 12 MONTHS</text></g>'
        )
        # total
        out.append(
            f'<g filter="url(#numblur)" opacity="0">'
            f'<animate attributeName="opacity" values="0;1" dur="1.2s" begin=".6s" fill="freeze"/>'
            f'<text class="tot" x="{x1:.1f}" y="{BASE + 5}">{total:,}</text></g>'
        )

    # bloom on the brightest days
    bloom_op = ".42" if xmas else ".38" if space else ".18"
    out.append(f'<g filter="url(#bloom)" opacity="{bloom_op}">')
    for c in cells:
        if c["level"] < 3:
            continue
        x = x0 + c["col"] * PITCH
        y = Y0 + c["row"] * PITCH
        if space:
            cx_b = x + CELL / 2
            cy_b = y + CELL / 2
            r_b = SPACE_RADIUS[c["level"]] + 0.9
            out.append(f'<circle cx="{cx_b:.1f}" cy="{cy_b:.1f}" r="{r_b:.2f}" fill="#FFFFFF"/>')
        else:
            bloom_col = xmas_bead(c["level"], c["row"], c["col"]) if xmas else "#FFFFFF"
            out.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="3" fill="{bloom_col}"/>'
            )
    out.append("</g>")

    # beads
    out.append("<g>")
    for col in range(cols):
        begin = (0.30 + abs(col - mid_col) * 0.032) if space else (POUR_START + col * POUR_STEP)
        rise = 0 if space else POUR_RISE
        out.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="0;1" dur="{POUR_DUR:.2f}s" '
            f'begin="{begin:.2f}s" fill="freeze" calcMode="spline" keySplines=".4 0 .2 1"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 {rise};0 0" dur=".7s" begin="{begin:.2f}s" '
            f'fill="freeze" calcMode="spline" keySplines=".37 0 .2 1"/>'
        )
        for row in range(rows):
            c = by_pos.get((row, col))
            if not c:
                continue
            cx = x0 + col * PITCH + CELL / 2
            cy = Y0 + row * PITCH + CELL / 2
            phase = (col * 0.13 + row * 0.19) % BREATH
            phase_s = "0" if abs(phase) < 0.0005 else f"-{phase:.3f}"
            out.append(f'<g transform="translate({cx:.1f} {cy:.1f})">')
            if xmas:
                bead_col = xmas_bead(c["level"], row, col)
            elif space:
                bead_col = SPACE_LEVEL[c["level"]]
            else:
                bead_col = LEVEL[c["level"]]
            if space:
                rad = SPACE_RADIUS[c["level"]]
                out.append(
                    f'<circle cx="0" cy="0" r="{rad:.2f}" fill="{bead_col}" opacity="1">'
                )
                out.append(
                    f'<animateTransform attributeName="transform" type="scale" '
                    f'values="1;{SCALE};1" keyTimes="0;.5;1" dur="{BREATH:.3f}s" '
                    f'begin="{phase_s}s" repeatCount="indefinite" '
                    f'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1"/>'
                )
                out.append(
                    f'<animate attributeName="opacity" values="{DIM};1;{DIM}" '
                    f'keyTimes="0;.5;1" dur="{BREATH:.3f}s" begin="{phase_s}s" '
                    f'repeatCount="indefinite" calcMode="spline" '
                    f'keySplines=".4 0 .6 1;.4 0 .6 1"/>'
                )
                out.append("</circle></g>")
            else:
                out.append(
                    f'<rect x="{-CELL / 2:.1f}" y="{-CELL / 2:.1f}" width="{CELL}" height="{CELL}" '
                    f'rx="3" fill="{bead_col}" opacity="1">'
                )
                out.append(
                    f'<animateTransform attributeName="transform" type="scale" '
                    f'values="1;{SCALE};1" keyTimes="0;.5;1" dur="{BREATH:.3f}s" '
                    f'begin="{phase_s}s" repeatCount="indefinite" '
                    f'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1"/>'
                )
                out.append(
                    f'<animate attributeName="opacity" values="{DIM};1;{DIM}" '
                    f'keyTimes="0;.5;1" dur="{BREATH:.3f}s" begin="{phase_s}s" '
                    f'repeatCount="indefinite" calcMode="spline" '
                    f'keySplines=".4 0 .6 1;.4 0 .6 1"/>'
                )
                out.append("</rect></g>")
        out.append("</g>")
    out.append("</g>")

    # glint, only on the nodes
    out.append(
        f'<mask id="cells" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
    )
    for c in cells:
        x = x0 + c["col"] * PITCH
        y = Y0 + c["row"] * PITCH
        if space:
            out.append(f'<circle cx="{x + CELL / 2:.1f}" cy="{y + CELL / 2:.1f}" r="{SPACE_RADIUS[c["level"]]:.2f}" fill="#FFFFFF"/>')
        else:
            out.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{CELL}" height="{CELL}" rx="3" fill="#FFFFFF"/>'
            )
    out.append("</mask>")
    out.append(
        f'<rect x="{x0:.1f}" y="{Y0:.1f}" width="{grid_w:.1f}" height="{grid_h:.1f}" '
        f'fill="url(#glint)" mask="url(#cells)"/>'
    )
    out.append("</svg>")

    svg = "\n".join(out) + "\n"
    import plate
    if space:
        svg = plate.with_space(svg, W, H, seed=29, star_count=14, grain_opacity=0.036)
        svg = plate.card_frame(svg, W, H, rx=6, stroke="#141414")
    elif xmas:
        from xmas_svg import with_christmas
        svg = with_christmas(svg, W, H, count=36, seed=29, alpha=0.78, swags=5, y=0.5, droop=2.6, shelves=((21, 760, 52, 0.25),))
        svg = plate.card_frame(svg, W, H, rx=6, stroke="#1B2432")
    elif snow:
        from xmas_svg import with_snow
        svg = with_snow(svg, W, H, count=36, seed=29, alpha=0.72)
        svg = plate.card_frame(svg, W, H, rx=6, stroke="#1B2432")
    else:
        svg = plate.card_frame(svg, W, H, rx=6, stroke="#1B2432")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return W, H


def main(argv):
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--out", default="contrib.svg")
    p.add_argument("--user", default=USER)
    p.add_argument("--html", help="read a saved contributions page instead of fetching")
    p.add_argument("--snow", action="store_true")
    p.add_argument("--xmas", action="store_true")
    p.add_argument("--space", action="store_true")
    p.add_argument("--auto", action="store_true", help="enable default theme automatically (space year-round)")
    a = p.parse_args(argv)

    space = a.space or (a.auto and not a.xmas)
    xmas = a.xmas and not space
    html = open(a.html, encoding="utf-8").read() if a.html else fetch(a.user)
    cells, total, active = parse(html)
    w, h = build(cells, total, active, a.out, snow=a.snow, xmas=xmas, space=space)
    print(
        f"{a.out}: {w}x{h}px · {os.path.getsize(a.out) / 1024:.1f} KB · "
        f"{total:,} contributions · {active} active days · "
        f"{cells[0]['date']} → {cells[-1]['date']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
