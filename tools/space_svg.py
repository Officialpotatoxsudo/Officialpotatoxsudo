#!/usr/bin/env python3
"""Bake the unified monochrome hero: bespoke liquid-chrome KRIMAN wordmark crowning
the top edge, connected by a subtle vertical photon axis straight through an
animated Schwarzschild black hole (with gravitationally lensed stars, spiral &
edge-on galaxies, and monochrome nebulas) and projecting downward into
badapple.svg below.

Pure, timeless, zero spaceships, zero fake HUD clutter. Pure SVG + SMIL.

Usage:
    python3 tools/space_svg.py --out space.svg
"""
from __future__ import annotations

import argparse
import base64
import io
import math
import os
import random

W = 781
BH_H = 380
BH_Y = 104
H = 496
CX = 390.5
CY = BH_Y + BH_H / 2.0
N_FRAMES = 32
FPS = 10.0
WEBP_QUALITY = 84


def _encode_webp(img) -> str:
    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=WEBP_QUALITY, method=5)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _kriman_wordmark_paths(cx: float = CX, y_top: float = 32.0, cap_h: float = 50.0) -> tuple[str, float]:
    """Bespoke high-contrast monochrome editorial display paths for 'KRIMAN'."""
    h = cap_h
    sw_t = 4.2
    sw_h = 1.45
    sr = 4.2

    gap = 29.0
    widths = [36.0, 38.0, 12.0, 52.0, 42.0, 38.0]
    total_w = sum(widths) + gap * (len(widths) - 1)
    x = cx - total_w / 2.0

    def _serif_h(xc: float, y: float, half: float = sr) -> str:
        return f"M{xc - half:.1f} {y:.1f}H{xc + half:.1f}"

    thick: list[str] = []
    hair: list[str] = []

    # K
    kx, kw = x, widths[0]
    thick.append(f"M{kx + 2:.1f} {y_top:.1f}V{y_top + h:.1f}")
    hair.append(_serif_h(kx + 2, y_top, 4.6))
    hair.append(_serif_h(kx + 2, y_top + h, 4.6))
    hair.append(f"M{kx + 2:.1f} {y_top + h * 0.56:.1f}L{kx + kw - 2:.1f} {y_top:.1f}")
    hair.append(_serif_h(kx + kw - 2, y_top, 4.2))
    thick.append(f"M{kx + kw * 0.36:.1f} {y_top + h * 0.42:.1f}L{kx + kw - 1.5:.1f} {y_top + h:.1f}")
    hair.append(_serif_h(kx + kw - 1.5, y_top + h, 4.6))
    x += kw + gap

    # R
    rx, rw = x, widths[1]
    thick.append(f"M{rx + 2:.1f} {y_top:.1f}V{y_top + h:.1f}")
    hair.append(_serif_h(rx + 2, y_top, 4.6))
    hair.append(_serif_h(rx + 2, y_top + h, 4.6))
    bx_mid = rx + rw * 0.58
    by_mid = y_top + h * 0.52
    hair.append(f"M{rx + 2:.1f} {y_top:.1f}H{bx_mid:.1f}")
    hair.append(f"M{rx + 2:.1f} {by_mid:.1f}H{bx_mid:.1f}")
    thick.append(
        f"M{bx_mid:.1f} {y_top + 1.0:.1f}C{rx + rw + 1:.1f} {y_top + 1.0:.1f},"
        f"{rx + rw + 1:.1f} {by_mid - 1.0:.1f},{bx_mid:.1f} {by_mid - 1.0:.1f}"
    )
    thick.append(f"M{rx + rw * 0.48:.1f} {by_mid:.1f}L{rx + rw - 1:.1f} {y_top + h:.1f}")
    hair.append(_serif_h(rx + rw - 1, y_top + h, 4.6))
    x += rw + gap

    # I
    ix, iw = x, widths[2]
    icx = ix + iw / 2.0
    thick.append(f"M{icx:.1f} {y_top:.1f}V{y_top + h:.1f}")
    hair.append(_serif_h(icx, y_top, 5.2))
    hair.append(_serif_h(icx, y_top + h, 5.2))
    x += iw + gap

    # M
    mx, mw = x, widths[3]
    hair.append(f"M{mx + 2:.1f} {y_top:.1f}V{y_top + h:.1f}")
    hair.append(_serif_h(mx + 2, y_top, 4.2))
    hair.append(_serif_h(mx + 2, y_top + h, 4.4))
    thick.append(f"M{mx + 2.8:.1f} {y_top + 1.2:.1f}L{mx + mw * 0.50:.1f} {y_top + h * 0.88:.1f}")
    hair.append(f"M{mx + mw * 0.50:.1f} {y_top + h * 0.88:.1f}L{mx + mw - 2.8:.1f} {y_top + 1.2:.1f}")
    thick.append(f"M{mx + mw - 2:.1f} {y_top:.1f}V{y_top + h:.1f}")
    hair.append(_serif_h(mx + mw - 2, y_top, 4.4))
    hair.append(_serif_h(mx + mw - 2, y_top + h, 4.6))
    x += mw + gap

    # A
    ax, aw = x, widths[4]
    apex_x = ax + aw / 2.0
    hair.append(f"M{ax + 1.5:.1f} {y_top + h:.1f}L{apex_x:.1f} {y_top + 1.0:.1f}")
    thick.append(f"M{apex_x:.1f} {y_top + 1.0:.1f}L{ax + aw - 1.5:.1f} {y_top + h:.1f}")
    hair.append(f"M{ax + aw * 0.23:.1f} {y_top + h * 0.65:.1f}H{ax + aw * 0.77:.1f}")
    hair.append(_serif_h(ax + 1.5, y_top + h, 4.6))
    hair.append(_serif_h(ax + aw - 1.5, y_top + h, 4.6))
    x += aw + gap

    # N
    nx, nw = x, widths[5]
    hair.append(f"M{nx + 2:.1f} {y_top:.1f}V{y_top + h:.1f}")
    thick.append(f"M{nx + 2.6:.1f} {y_top + 1.2:.1f}L{nx + nw - 2.6:.1f} {y_top + h - 1.2:.1f}")
    hair.append(f"M{nx + nw - 2:.1f} {y_top:.1f}V{y_top + h:.1f}")
    hair.append(_serif_h(nx + 2, y_top, 4.4))
    hair.append(_serif_h(nx + 2, y_top + h, 4.4))
    hair.append(_serif_h(nx + nw - 2, y_top, 4.4))
    hair.append(_serif_h(nx + nw - 2, y_top + h, 4.4))

    thick_d = " ".join(thick)
    hair_d = " ".join(hair)
    markup = (
        f'<path d="{thick_d}" fill="none" stroke="url(#wm-grad)" stroke-width="{sw_t}" stroke-linecap="butt" stroke-linejoin="miter"/>\n'
        f'<path d="{hair_d}" fill="none" stroke="url(#wm-grad)" stroke-width="{sw_h}" stroke-linecap="square" stroke-linejoin="miter"/>\n'
        f'<path d="{thick_d}" fill="none" stroke="url(#wm-sheen)" stroke-width="{sw_t}" stroke-linecap="butt"/>\n'
        f'<path d="{hair_d}" fill="none" stroke="url(#wm-sheen)" stroke-width="{sw_h}" stroke-linecap="square"/>'
    )
    return markup, total_w


def _twinkling_stars(rng: random.Random, count: int = 44) -> str:
    """Restrained pinpoint stars framing the deep void flanks."""
    out = []
    placed = 0
    attempts = 0
    while placed < count and attempts < count * 8:
        attempts += 1
        x = rng.uniform(14, W - 14)
        y = rng.uniform(12, H - 18)
        dx = x - CX
        dy = y - CY
        if math.hypot(dx, dy) < 164:
            continue
        if abs(dx) < 310 and abs(dy + dx * 0.11) < 52:
            continue
        if y < 118 and abs(dx) < 275:
            continue
        r = rng.choice((0.45, 0.58, 0.78, 1.0))
        op = rng.uniform(0.24, 0.78)
        dur = rng.uniform(4.2, 9.5)
        begin = -rng.uniform(0, dur)
        out.append(
            f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="#FFFFFF" opacity="{op:.2f}">'
            f'<animate attributeName="opacity" values="{op * 0.25:.2f};{op:.2f};{op * 0.25:.2f}" '
            f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
        )
        placed += 1
    return "\n".join(out)


def build(out_path: str, frames: list | None = None, n_frames: int = N_FRAMES) -> tuple[int, int]:
    if frames is None:
        import raytrace_blackhole as rt
        hero_png = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "blackhole.png")
        frames = rt.render_sequence(
            n_frames=n_frames,
            width=W,
            height=BH_H,
            ss=2,
            hero_png_out=hero_png,
        )

    step = 1.0 / len(frames)
    dur = len(frames) / FPS
    frame_nodes = []
    still_uri = ""
    for idx, img in enumerate(frames):
        uri = f"data:image/webp;base64,{_encode_webp(img)}"
        if idx == 0:
            still_uri = uri
            frame_nodes.append(
                f'    <image href="{uri}" x="0" y="{BH_Y}" width="{W}" height="{BH_H}" visibility="visible">'
                f'<animate attributeName="visibility" calcMode="discrete" values="visible;hidden" '
                f'keyTimes="0;{step:.6f}" dur="{dur:.3f}s" begin="0s" repeatCount="indefinite"/></image>'
            )
        else:
            begin = idx / FPS
            frame_nodes.append(
                f'    <image href="{uri}" x="0" y="{BH_Y}" width="{W}" height="{BH_H}" visibility="hidden">'
                f'<animate attributeName="visibility" calcMode="discrete" values="visible;hidden" '
                f'keyTimes="0;{step:.6f}" dur="{dur:.3f}s" begin="{begin:.3f}s" repeatCount="indefinite"/></image>'
            )

    wm_markup, _ = _kriman_wordmark_paths(CX, y_top=32.0, cap_h=50.0)
    rng = random.Random(108)
    stars = _twinkling_stars(rng, count=42)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Kriman — mobile, backend, systems — crowning an animated monochrome black hole with lensed stars, galaxies, and nebulas">
<title>Kriman</title>
<defs>
<linearGradient id="bh-flare" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset="30%" stop-color="#FFFFFF" stop-opacity="0.88"/>
  <stop offset="50%" stop-color="#FFFFFF" stop-opacity="1"/>
  <stop offset="70%" stop-color="#FFFFFF" stop-opacity="0.88"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
</linearGradient>
<linearGradient id="bh-top-melt" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#000000" stop-opacity="1"/>
  <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
</linearGradient>
<linearGradient id="wm-grad" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#FFFFFF"/>
  <stop offset="32%" stop-color="#DFDFDF"/>
  <stop offset="48%" stop-color="#FFFFFF"/>
  <stop offset="56%" stop-color="#767676"/>
  <stop offset="76%" stop-color="#D8D8D8"/>
  <stop offset="100%" stop-color="#FFFFFF"/>
</linearGradient>
<linearGradient id="wm-sheen" gradientUnits="userSpaceOnUse" x1="-220" y1="0" x2="220" y2="0">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset="40%" stop-color="#FFFFFF" stop-opacity="0.28"/>
  <stop offset="50%" stop-color="#FFFFFF" stop-opacity="1"/>
  <stop offset="60%" stop-color="#FFFFFF" stop-opacity="0.28"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-220 0;{W + 220} 0;-220 0" keyTimes="0;0.52;1" dur="6.8s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
</linearGradient>
<linearGradient id="wm-flare-bar" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
  <stop offset="30%" stop-color="#FFFFFF" stop-opacity="0.18"/>
  <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.62"/>
  <stop offset="70%" stop-color="#FFFFFF" stop-opacity="0.18"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
</linearGradient>
<linearGradient id="tether-down" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.0"/>
  <stop offset="45%" stop-color="#FFFFFF" stop-opacity="0.52"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.06"/>
</linearGradient>
<linearGradient id="beam-out" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.0"/>
  <stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.30"/>
  <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.42"/>
</linearGradient>
<radialGradient id="wm-halo" cx="50%" cy="50%" r="50%">
  <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.22"/>
  <stop offset="48%" stop-color="#FFFFFF" stop-opacity="0.06"/>
  <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
</radialGradient>
<filter id="wm-shader" x="-22%" y="-90%" width="144%" height="280%" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="0.012 0.022" numOctaves="2" seed="14" result="turb"/>
  <feOffset in="turb" result="shift">
    <animate attributeName="dx" values="0;28;0;-28;0" dur="14s" repeatCount="indefinite"/>
    <animate attributeName="dy" values="0;12;0;-12;0" dur="14s" repeatCount="indefinite"/>
  </feOffset>
  <feDisplacementMap in="SourceGraphic" in2="shift" scale="0" xChannelSelector="R" yChannelSelector="G" result="warp">
    <animate attributeName="scale" values="46;0;0.9;0;0.9;0" keyTimes="0;0.14;0.35;0.58;0.80;1" dur="12s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1;.45 0 .55 1;.45 0 .55 1;.45 0 .55 1;.45 0 .55 1"/>
  </feDisplacementMap>
  <feGaussianBlur in="warp" stdDeviation="0" result="cond">
    <animate attributeName="stdDeviation" values="16;0" dur="1.45s" begin="0.06s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
  </feGaussianBlur>
  <feGaussianBlur in="cond" stdDeviation="2.6" result="gTight"/>
  <feGaussianBlur in="cond" stdDeviation="10.5" result="gWide"/>
  <feComponentTransfer in="gWide" result="gWideSoft">
    <feFuncA type="linear" slope="0.52"/>
  </feComponentTransfer>
  <feMerge>
    <feMergeNode in="gWideSoft"/>
    <feMergeNode in="gTight"/>
    <feMergeNode in="cond"/>
  </feMerge>
</filter>
<filter id="bh-boot" x="-6%" y="-6%" width="112%" height="112%">
  <feGaussianBlur stdDeviation="0">
    <animate attributeName="stdDeviation" values="14;0" dur="1.4s" begin="0.18s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
  </feGaussianBlur>
</filter>
<filter id="flare-blur" x="-15%" y="-180%" width="130%" height="460%">
  <feGaussianBlur stdDeviation="11 2.2"/>
</filter>
</defs>
<rect width="{W}" height="{H}" fill="#000000"/>
<style>
.role{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-size:10px;fill:#757575;letter-spacing:0.28em;text-anchor:middle}}
.bh-still{{display:none}}
@media (prefers-reduced-motion:reduce){{.bh-anim{{display:none}}.bh-still{{display:block}}.space-anim animate,.space-anim animateTransform{{display:none}}}}
</style>

<!-- 1. Exact Schwarzschild animated black hole + lensed stars, galaxies & nebulas -->
<g class="event-horizon space-anim bh-anim" filter="url(#bh-boot)" opacity="0">
  <animate attributeName="opacity" values="0;1" dur="1.45s" begin="0.18s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
{chr(10).join(frame_nodes)}
</g>
<image class="bh-still" href="{still_uri}" x="0" y="{BH_Y}" width="{W}" height="{BH_H}"/>

<!-- Soft upper melt so KRIMAN floats seamlessly inside the upper gravitational halo -->
<rect x="0" y="{BH_Y}" width="{W}" height="68" fill="url(#bh-top-melt)" pointer-events="none"/>

<!-- Subtle twinkling accent stars across void flanks -->
<g class="space-stars" opacity="0">
  <animate attributeName="opacity" values="0;0;1" keyTimes="0;0.35;1" dur="2.2s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.22 1 .36 1"/>
{stars}
</g>

<!-- 2. Majestic liquid-chrome KRIMAN wordmark with refraction shader, anamorphic flare & star glints -->
<g class="space-anim">
  <ellipse cx="{CX:.1f}" cy="60" rx="285" ry="56" fill="url(#wm-halo)">
    <animate attributeName="opacity" values="0;0.9;0.6;1;0.6" keyTimes="0;0.18;0.45;0.72;1" dur="7.6s" repeatCount="indefinite"/>
  </ellipse>
  <rect x="86" y="56" width="609" height="4" fill="url(#wm-flare-bar)" filter="url(#flare-blur)" opacity="0">
    <animate attributeName="opacity" values="0;0.85;0.24;0.58;0.24" keyTimes="0;0.14;0.42;0.68;1" dur="6.8s" repeatCount="indefinite"/>
  </rect>
  <g filter="url(#wm-shader)" opacity="0">
    <animate attributeName="opacity" values="0;1" dur="1.2s" begin="0.06s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1"/>
    {wm_markup}
  </g>
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.17;0.23;0.31;1" dur="6.8s" repeatCount="indefinite"/>
    <path d="M201 32H221M211 22V42" stroke="#FFFFFF" stroke-width="0.85" stroke-linecap="round"/>
    <circle cx="211" cy="32" r="2.0" fill="#FFFFFF"/>
  </g>
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.26;0.32;0.40;1" dur="6.8s" repeatCount="indefinite"/>
    <path d="M337 32H357M347 22V42" stroke="#FFFFFF" stroke-width="0.85" stroke-linecap="round"/>
    <circle cx="347" cy="32" r="2.0" fill="#FFFFFF"/>
  </g>
  <g opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.37;0.43;0.51;1" dur="6.8s" repeatCount="indefinite"/>
    <path d="M474 33H494M484 23V43" stroke="#FFFFFF" stroke-width="0.85" stroke-linecap="round"/>
    <circle cx="484" cy="33" r="2.0" fill="#FFFFFF"/>
  </g>
  <text class="role" x="{CX:.1f}" y="106" opacity="0">mobile · backend · systems<animate attributeName="opacity" values="0;0;1" keyTimes="0;0.45;1" dur="1.65s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.22 1 .36 1"/></text>
</g>

<!-- 3. Subtle vertical light axis tying KRIMAN -> Black Hole -> Bad Apple below -->
<line x1="{CX:.1f}" y1="118" x2="{CX:.1f}" y2="162" stroke="url(#tether-down)" stroke-width="0.75" opacity="0">
  <animate attributeName="opacity" values="0;0;0.9" keyTimes="0;0.45;1" dur="1.8s" fill="freeze"/>
</line>
<g opacity="0">
  <animate attributeName="opacity" values="0;0;1" keyTimes="0;0.52;1" dur="2.0s" fill="freeze"/>
  <line x1="{CX:.1f}" y1="432" x2="{CX:.1f}" y2="{H}" stroke="url(#beam-out)" stroke-width="0.8"/>
  <circle cx="{CX:.1f}" cy="462" r="1.4" fill="#FFFFFF" opacity="0.55">
    <animate attributeName="cy" values="430;{H - 2}" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.85;0.15" keyTimes="0;0.35;1" dur="2.6s" repeatCount="indefinite"/>
  </circle>
</g>

<!-- Clean opening horizon-aperture sweep -->
<rect x="{CX:.1f}" y="{CY - 0.5:.1f}" width="0" height="1" fill="url(#bh-flare)" opacity="0.95" pointer-events="none">
  <animate attributeName="x" values="{CX:.1f};24;24" keyTimes="0;0.42;1" dur="1.05s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1;0 0 1 1"/>
  <animate attributeName="width" values="0;{W - 48:.1f};{W - 48:.1f}" keyTimes="0;0.42;1" dur="1.05s" fill="freeze" calcMode="spline" keySplines=".22 1 .36 1;0 0 1 1"/>
  <animate attributeName="opacity" values="0.96;0.80;0" keyTimes="0;0.48;1" dur="1.05s" fill="freeze"/>
</rect>
</svg>
"""
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return W, H


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="space.svg")
    p.add_argument("--frames", type=int, default=N_FRAMES)
    a = p.parse_args(argv)
    w, h = build(a.out, n_frames=a.frames)
    print(f"{a.out}: {w}x{h}px · {os.path.getsize(a.out) / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
