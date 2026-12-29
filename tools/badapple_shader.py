#!/usr/bin/env python3
"""Re-shade Bad Apple!! into a silky, soft-glowing monochrome phosphor film
with dense shade-block halftone (zero '@' walls, zero sparse wireframe!),
CRT micro-scanlines, periodic horizontal glitch-tear + ghost echo bursts,
and a synchronized CRT horizontal-beam startup animation.

Uses lossless cached source luminance (tools/assets/badapple_luma.npz).

Usage:
    python3 tools/badapple_shader.py --out badapple.svg
"""
from __future__ import annotations

import argparse
import os
import re

import numpy as np

W = 781
H = 383
COLS = 104
ROWS = 25
FS = 12.0
ADV = 7.2
LH = 13.5
PAD_X = 16.0
PAD_Y = 20.0
FPS = 10.0
DUR = 30.0
NBSP = "\u00a0"

# Silky cinema halftone block ramp: velvety void -> subtle dot -> shade blocks -> solid glow!
# Zero ugly '@' blobs, zero fragmented punctuation — reads boldly like film from any distance!
RAMP_SOLID = " ·░▒▓█"

BAYER4 = np.array(
    [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ],
    dtype=np.float32,
) / 16.0


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _load_luma(cache_path: str) -> np.ndarray:
    if not os.path.isfile(cache_path):
        raise SystemExit(f"missing luminance cache: {cache_path}")
    return np.load(cache_path)["luma"]


def _smooth3(a: np.ndarray) -> np.ndarray:
    p = np.pad(a, 1, mode="edge")
    return (
        p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:]
        + 2 * p[1:-1, :-2] + 4 * p[1:-1, 1:-1] + 2 * p[1:-1, 2:]
        + p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]
    ) / 16.0


def _render_frame_rows(luma_cur: np.ndarray, luma_prev: np.ndarray, fi: int) -> list[str]:
    """Produce silky Bayer-dithered Unicode shade-block rows with gentle motion ghosting.

    On rhythmic glitch frames (brief 1-frame flickers every ~4.2s), applies a
    tasteful horizontal slice shift directly into the baked raster for true
    analog tape-tracking distortion alongside the live SVG displacement pass.
    """
    # Subtle anti-aliased smoothing so edges feather delicately into '░' and '▒'
    sm = luma_cur * 0.68 + _smooth3(luma_cur) * 0.32
    # Add whisper-soft temporal trail where silhouettes just left (1-frame phosphor persistence!)
    trail = np.maximum(0.0, (luma_prev - luma_cur) * 0.28)
    field = np.clip(np.maximum(sm, trail), 0.0, 1.0)

    # Gentle Bayer dithering softens 6-step shade ramp into silky film gradations
    yy, xx = np.mgrid[0:ROWS, 0:COLS]
    bayer = (BAYER4[yy % 4, xx % 4] - 0.5) * 0.14
    dithered = np.clip(field + bayer, 0.0, 1.0)

    # Brief authentic analog tracking tear on rare glitch beats (every ~42 frames)
    is_glitch = (fi % 42) in (19, 20)
    glitch_shifts = {}
    if is_glitch:
        seed = (fi * 17) % ROWS
        for band_y in (seed % ROWS, (seed + 7) % ROWS, (seed + 13) % ROWS):
            shift = -4 if (band_y % 2 == 0) else 5
            glitch_shifts[band_y] = shift
            if band_y + 1 < ROWS:
                glitch_shifts[band_y + 1] = shift // 2

    rows_out = []
    n_ramp = len(RAMP_SOLID) - 1
    for r in range(ROWS):
        row_vals = dithered[r]
        if r in glitch_shifts:
            row_vals = np.roll(row_vals, glitch_shifts[r])
        chars = []
        for c in range(COLS):
            v = float(row_vals[c])
            if v < 0.08:
                chars.append(" ")
            elif v < 0.20:
                chars.append("·")
            elif v < 0.40:
                chars.append("░")
            elif v < 0.62:
                chars.append("▒")
            elif v < 0.82:
                chars.append("▓")
            else:
                chars.append("█")
        s = "".join(chars).rstrip()
        if s:
            rows_out.append(s)
        else:
            rows_out.append("")
    return rows_out


def build(out_path: str, cache_path: str = "tools/assets/badapple_luma.npz") -> tuple[int, int]:
    luma = _load_luma(cache_path)
    n_frames = luma.shape[0]
    ys = [PAD_Y + (r + 1) * LH for r in range(ROWS)]
    step = 1.0 / n_frames

    frame_blocks = []
    still_rows = []
    for fi in range(n_frames):
        prev = luma[(fi - 1) % n_frames]
        rows = _render_frame_rows(luma[fi], prev, fi)
        lines = []
        for r, s in enumerate(rows):
            if not s:
                continue
            first = len(s) - len(s.lstrip())
            x = PAD_X + first * ADV
            txt = _esc(s[first:].replace(" ", NBSP))
            lines.append(f'<text x="{x:.1f}" y="{ys[r]:.1f}">{txt}</text>')
        body = "\n".join(lines)
        if fi == 0:
            still_rows = lines
            frame_blocks.append(
                f'  <g class="f0" visibility="visible">\n'
                f'    <animate attributeName="visibility" calcMode="discrete" values="visible;hidden" '
                f'keyTimes="0;{step:.6f}" dur="{DUR:.3f}s" begin="0s" repeatCount="indefinite"/>\n'
                f'{body}\n  </g>'
            )
        else:
            begin = fi / FPS
            frame_blocks.append(
                f'  <g class="f{fi}" visibility="hidden">\n'
                f'    <animate attributeName="visibility" calcMode="discrete" values="visible;hidden" '
                f'keyTimes="0;{step:.6f}" dur="{DUR:.3f}s" begin="{begin:.3f}s" repeatCount="indefinite"/>\n'
                f'{body}\n  </g>'
            )

    # Periodic horizontal glitch bursts (displaces the glowing film sharply for ~0.22s every 4.2s)
    # Plus startup condensation glitch right at t=0.38..0.85s!
    glitch_scale_anim = (
        '<animate attributeName="scale" '
        'values="0;0;18;0;8;0;0;22;0;0;14;0;0" '
        'keyTimes="0;0.14;0.16;0.19;0.54;0.56;0.58;0.60;0.62;0.87;0.89;0.91;1" '
        'dur="4.8s" repeatCount="indefinite"/>'
    )
    glitch_shift_anim = (
        '<animateTransform attributeName="transform" type="translate" '
        'values="0 0;0 0;9 0;-7 0;0 0;0 0;-11 0;6 0;0 0;0 0" '
        'keyTimes="0;0.14;0.155;0.17;0.19;0.57;0.585;0.60;0.62;1" '
        'dur="4.8s" repeatCount="indefinite"/>'
    )
    glitch_op_anim = (
        '<animate attributeName="opacity" '
        'values="0;0;0.55;0.35;0;0;0.62;0.28;0;0" '
        'keyTimes="0;0.14;0.155;0.17;0.19;0.57;0.585;0.60;0.62;1" '
        'dur="4.8s" repeatCount="indefinite"/>'
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Bad Apple!! rendered with soft-glow monochrome phosphor and glitch shader">
<title>Bad Apple!! in ASCII</title>
<defs>
<linearGradient id="ba-ink" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#FFFFFF"/>
  <stop offset="50%" stop-color="#E6E6E6"/>
  <stop offset="100%" stop-color="#CFCFCF"/>
</linearGradient>
<linearGradient id="ba-beam" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset="30%" stop-color="#FFFFFF" stop-opacity="0.82"/>
  <stop offset="50%" stop-color="#FFFFFF" stop-opacity="1"/>
  <stop offset="70%" stop-color="#FFFFFF" stop-opacity="0.82"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
</linearGradient>
<!-- Live dual-pass optical phosphor bloom + horizontal slice tear + live-frame ghost offset glitch -->
<filter id="ba-bloom-glitch" x="-8%" y="-8%" width="116%" height="116%" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="0.002 0.26" numOctaves="1" seed="9" result="slice"/>
  <feDisplacementMap in="SourceGraphic" in2="slice" scale="0" xChannelSelector="R" yChannelSelector="G" result="torn">
    {glitch_scale_anim}
  </feDisplacementMap>
  <!-- Live double-exposure echo offset (operates on the CURRENT playing frame!) -->
  <feOffset in="torn" dx="0" dy="0" result="ghostShift">
    <animate attributeName="dx" values="0;0;10;-8;0;0;-12;7;0;0;9;0;0" keyTimes="0;0.14;0.16;0.175;0.19;0.54;0.56;0.58;0.60;0.87;0.89;0.91;1" dur="4.8s" repeatCount="indefinite"/>
  </feOffset>
  <feComponentTransfer in="ghostShift" result="ghostDim">
    <feFuncA type="linear" slope="0.32"/>
  </feComponentTransfer>
  <feGaussianBlur in="torn" stdDeviation="1.9" result="g1"/>
  <feGaussianBlur in="torn" stdDeviation="6.4" result="g2"/>
  <feComponentTransfer in="g2" result="g2soft">
    <feFuncA type="linear" slope="0.62"/>
  </feComponentTransfer>
  <feMerge>
    <feMergeNode in="g2soft"/>
    <feMergeNode in="ghostDim"/>
    <feMergeNode in="g1"/>
    <feMergeNode in="torn"/>
  </feMerge>
</filter>
<!-- Startup phosphor condensation blur -->
<filter id="ba-boot" x="-6%" y="-10%" width="112%" height="120%">
  <feGaussianBlur stdDeviation="0">
    <animate attributeName="stdDeviation" values="14;0" dur="1.15s" begin="0.40s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
  </feGaussianBlur>
</filter>
<!-- Subtle CRT horizontal scanline texture -->
<pattern id="ba-scan" width="4" height="3" patternUnits="userSpaceOnUse">
  <rect width="4" height="1" y="2" fill="#000000" opacity="0.28"/>
</pattern>
</defs>
<rect width="{W}" height="{H}" fill="#000000"/>
<style>
text{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-size:{FS:.1f}px;fill:url(#ba-ink)}}
.ghost text{{fill:#BDBDBD}}
.still{{display:none}}
@media (prefers-reduced-motion:reduce){{.film,.ghost,.ba-anim{{display:none}}.still{{display:block}}}}
</style>

<!-- Main glowing phosphor cinema with periodic horizontal slice glitch -->
<g class="film" filter="url(#ba-boot)" opacity="0">
  <animate attributeName="opacity" values="0;0;0.35;0.12;0.88;0.62;1" keyTimes="0;0.24;0.34;0.40;0.54;0.64;1" dur="1.45s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.22 1 .36 1;0 0 1 1;.22 1 .36 1;0 0 1 1;.22 1 .36 1"/>
  <g filter="url(#ba-bloom-glitch)">
{chr(10).join(frame_blocks)}
  </g>
</g>

<!-- Subtle flickering horizontal glitch tear bars -->
<g class="ba-anim" pointer-events="none" opacity="0">
  {glitch_op_anim}
  <rect x="0" y="96" width="{W}" height="1.5" fill="#FFFFFF" opacity="0.55"/>
  <rect x="0" y="214" width="{W}" height="2.2" fill="#FFFFFF" opacity="0.32"/>
  <rect x="0" y="286" width="{W}" height="1.0" fill="#FFFFFF" opacity="0.45"/>
</g>

<!-- Reduced-motion fallback -->
<g class="still" id="f-still">
{chr(10).join(still_rows)}
</g>

<!-- Subtle CRT scanline texture overlay -->
<rect width="{W}" height="{H}" fill="url(#ba-scan)" pointer-events="none"/>

<!-- Startup CRT horizontal phosphor beam (0.32s -> 1.10s) -->
<rect class="ba-anim" x="390.5" y="{H / 2 - 0.8:.1f}" width="0" height="1.6" fill="url(#ba-beam)" opacity="0" pointer-events="none">
  <animate attributeName="x" values="390.5;390.5;24;24" keyTimes="0;0.28;0.62;1" dur="1.25s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.22 1 .36 1;0 0 1 1"/>
  <animate attributeName="width" values="0;0;{W - 48};{W - 48}" keyTimes="0;0.28;0.62;1" dur="1.25s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.22 1 .36 1;0 0 1 1"/>
  <animate attributeName="opacity" values="0;0.95;0.82;0" keyTimes="0;0.30;0.64;1" dur="1.25s" fill="freeze"/>
</rect>
</svg>
"""
    import plate
    svg = plate.with_space(svg, W, H, seed=41, star_count=10, grain_opacity=0.024)
    sep = (
        '<!-- space-sep -->\n'
        '<line x1="390.5" y1="0" x2="390.5" y2="0" stroke="#181818" stroke-width="0.75">'
        '<animate attributeName="x1" values="390.5;34" dur="0.9s" begin="0.30s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>'
        '<animate attributeName="x2" values="390.5;747" dur="0.9s" begin="0.30s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/></line>\n'
        '<line x1="390.5" y1="0" x2="390.5" y2="18" stroke="#FFFFFF" stroke-width="0.85" opacity="0">'
        '<animate attributeName="opacity" values="0;0.36;0.24" keyTimes="0;0.5;1" dur="1.1s" begin="0.35s" fill="freeze"/></line>\n'
        '<!-- /space-sep -->'
    )
    svg = re.sub(r"\n*</svg>\s*$", f"\n{sep}\n</svg>\n", svg)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"{out_path}: {W}x{H}px · {os.path.getsize(out_path) / 1024:.1f} KB · {n_frames} frames")
    return W, H


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="badapple.svg")
    p.add_argument("--cache", default="tools/assets/badapple_luma.npz")
    a = p.parse_args(argv)
    build(a.out, cache_path=a.cache)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
