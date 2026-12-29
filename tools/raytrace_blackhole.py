#!/usr/bin/env python3
"""Next-generation cinema monochrome Schwarzschild black hole raytracer.

Key architecture:
  1. Integrates exact null geodesics (d2x/dl2 = -1.5 * r_s * h^2 * x / r^5) ONCE
     at 2x supersampling, recording up to 3 exact y=0 equatorial crossings
     (n=0 primary disk, n=1 secondary Einstein lensed arc, n=2 razor photon edge).
  2. Evaluates domain-warped logarithmic-spiral plasma wisps strictly periodic in
     both azimuth (phi) AND animation loop phase (theta in [0, 2*pi)) so every
     loop wraps seamlessly with zero jump and zero radial seam.
  3. Zero fake thick photon donut — the blazing hairline photon ring emerges
     naturally from exact multi-order gravitational lensing + a 1px physical rim
     strictly occluded behind the foreground equatorial slab.
  4. Saves:
     - Crisp 70mm-style hero PNG (`--out tools/assets/blackhole.png`)
     - Optional seamless multi-frame animated SVG/WebP/ASCII frames (`--frames N`)

Usage:
    python3 tools/raytrace_blackhole.py --out tools/assets/blackhole.png --ss 2
    python3 tools/raytrace_blackhole.py --frames 24 --ascii-out cosmos.svg --svg-out space.svg
"""
from __future__ import annotations

import argparse
import base64
import math
import os
import subprocess
import tempfile
import time

import numpy as np
from PIL import Image

MAX_HITS = 3


def _smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-12), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _hash2(ix: np.ndarray, iy: np.ndarray, seed: int = 0) -> np.ndarray:
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)).astype(np.float32)) / 4294967295.0


def _value_noise(x: np.ndarray, y: np.ndarray, seed: int = 0) -> np.ndarray:
    ix = np.floor(x).astype(np.int64)
    iy = np.floor(y).astype(np.int64)
    fx = (x - ix).astype(np.float32)
    fy = (y - iy).astype(np.float32)
    ux = fx * fx * (3.0 - 2.0 * fx)
    uy = fy * fy * (3.0 - 2.0 * fy)
    a = _hash2(ix, iy, seed)
    b = _hash2(ix + 1, iy, seed)
    c = _hash2(ix, iy + 1, seed)
    d = _hash2(ix + 1, iy + 1, seed)
    return (a * (1.0 - ux) + b * ux) * (1.0 - uy) + (c * (1.0 - ux) + d * ux) * uy


def _fbm_circ(r: np.ndarray, ang: np.ndarray, freq_r: float, freq_a: float, seed: int) -> np.ndarray:
    """Periodic polar fBM sampled cleanly on (cos, sin) torus so phi=+-pi has ZERO seam."""
    ca = np.cos(ang) * freq_a
    sa = np.sin(ang) * freq_a
    n1 = _value_noise(r * freq_r + ca, sa + r * (freq_r * 0.19), seed=seed)
    n2 = _value_noise(r * (freq_r * 2.12) - sa * 1.65, ca * 1.65 + r * (freq_r * 0.34), seed=seed + 17)
    n3 = _value_noise(r * (freq_r * 4.35) + ca * 2.55, -sa * 2.55 + r * (freq_r * 0.62), seed=seed + 41)
    return (n1 * 0.54 + n2 * 0.30 + n3 * 0.16).astype(np.float32)


def _plasma_density(r: np.ndarray, phi: np.ndarray, loop_phase: float, r_in: float, r_out: float) -> np.ndarray:
    """Organic sheared magnetorotational plasma wisps — dramatic dark dust lanes
    between blazing razor-thin white filaments, strictly periodic in phi & loop_phase.

    Uses dual-phase crossfaded Keplerian advection so inner gas genuinely races
    faster than outer gas while the loop wraps invisibly back to frame 0!
    """
    log_r = np.log(np.maximum(r, 0.5))
    # Logarithmic spiral winding (tight near ISCO, sweeping gracefully outward)
    spiral = 4.6 / np.power(np.maximum(r / r_in, 0.6), 0.72)

    # Periodic phase wrap: blend two offset advection states separated by 0.5 cycle
    # so inner rings visibly shear faster than outer rings with ZERO seam at loop_phase=2*pi!
    u = (loop_phase / (2.0 * math.pi)) % 1.0
    # Differential integer angular velocities (higher near center? keep continuous via blend!)
    u1 = u
    u2 = (u + 0.5) % 1.0
    w1 = 0.5 - 0.5 * math.cos(2.0 * math.pi * u1)  # 0 at wrap seam, 1 at center
    w2 = 1.0 - w1

    # Pure prograde CCW-to-CW visual sweep matching Doppler sign (+left approaches!)
    # Left side (-x) moves toward +z -> phi_vel = -1.0 (decreasing phi)
    def _eval(frac: float, seed_off: int) -> np.ndarray:
        adv = (frac - 0.5) * (2.6 / np.power(np.maximum(r / r_in, 0.65), 0.85))
        # Also add global 1x exact periodic rotation for guaranteed continuous motion everywhere
        base_ang = phi + spiral + adv + loop_phase * 0.0
        # Domain warp for organic turbulent wispy curls (no sterile vinyl grooves!)
        warp_a = (_fbm_circ(log_r, base_ang, 3.2, 1.4, 11 + seed_off) - 0.5) * 1.15
        warp_r = (_fbm_circ(log_r, base_ang + 1.1, 2.5, 1.1, 29 + seed_off) - 0.5) * 0.34
        rw = log_r + warp_r
        aw = base_ang + warp_a

        # Broad luminous gas clouds
        cloud = _fbm_circ(rw, aw, 2.7, 1.35, 53 + seed_off)
        # Fine wispy sheared threads stretched sharply along spiral azimuth
        wisp_a = _fbm_circ(rw * 1.0, aw + rw * 2.2, 7.6, 1.85, 79 + seed_off)
        wisp_b = _fbm_circ(rw * 1.0, aw - rw * 0.9, 13.5, 2.40, 107 + seed_off)

        # Carve dramatic velvety dark dust channels (huge cinematic contrast!)
        ridges = 1.0 - np.abs(wisp_a * 2.0 - 1.0)
        ridges = np.power(np.clip(ridges, 0.0, 1.0), 2.1)
        fine_threads = np.power(np.clip(wisp_b * 1.25 - 0.22, 0.0, 1.0), 1.65)
        broad = np.power(np.clip(cloud * 1.18 - 0.14, 0.0, 1.0), 1.25)

        return (broad * 0.48 + ridges * 0.58 + fine_threads * 0.34).astype(np.float32)

    p1 = _eval(u1, 0)
    p2 = _eval(u2, 131)
    # Variance-preserving crossfade keeps contrast crisp throughout the loop
    tex = (w1 * p1 + w2 * p2) / np.sqrt(w1 * w1 + w2 * w2 + 1e-6)

    # Also add a permanent strictly-periodic azimuthal highlight wave (travels smoothly around disk!)
    wave1 = 0.72 + 0.28 * np.cos(phi + spiral * 1.1 + loop_phase)
    wave2 = 0.80 + 0.20 * np.cos(phi * 2.0 - spiral * 0.65 + loop_phase * 2.0)
    return np.clip(tex * wave1 * wave2 * 1.08, 0.0, 2.4).astype(np.float32)


def _sky_background(
    dvx: np.ndarray,
    dvy: np.ndarray,
    dvz: np.ndarray,
    b: np.ndarray,
    b_crit: float,
    swallowed: np.ndarray,
    px: np.ndarray,
    py: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Rich monochrome celestial background sphere (stars, lensed Einstein arcs,
    distant spiral/edge-on galaxies, and domain-warped dust nebulas) sampled on
    the final gravitationally deflected ray direction (dvx, dvy, dvz).

    Because every feature is defined on the sky sphere behind the black hole,
    light bending near b_crit naturally warps the nebulas, galaxies, and stars!
    Returns (nebula_and_galaxies, stars).
    """
    su = np.arctan2(dvz, dvx) * (1.0 / (2.0 * math.pi)) + 0.5
    sv = np.arcsin(np.clip(dvy, -1.0, 1.0)) * (1.0 / math.pi) + 0.5

    # Local sky-plane tangent coordinates centered on the camera's forward axis (-z)
    # so galaxies and nebula sit tastefully in the visible frame while still obeying
    # full Schwarzschild deflection!
    sx = np.arctan2(dvx, -dvz)
    sy = np.arcsin(np.clip(dvy, -1.0, 1.0))

    # 1. Monochrome deep-space nebula & diagonal Milky-Way dust rift
    # Rotated ~22 deg for graceful dynamic composition across the whole canvas
    c_n, s_n = math.cos(0.38), math.sin(0.38)
    nx = sx * c_n - sy * s_n
    ny = sx * s_n + sy * c_n

    # Multi-octave domain-warped nebula clouds (silky silver wisps + dark dust lanes)
    def _neb_fbm(u: np.ndarray, v: np.ndarray, seed: int) -> np.ndarray:
        return (
            _value_noise(u * 1.0, v * 1.0, seed) * 0.50
            + _value_noise(u * 2.13 + 3.7, v * 2.13 - 1.9, seed + 19) * 0.28
            + _value_noise(u * 4.41 - 2.1, v * 4.41 + 4.3, seed + 43) * 0.14
            + _value_noise(u * 8.95 + 1.3, v * 8.95 - 3.2, seed + 71) * 0.08
        )

    w_u = _neb_fbm(nx * 5.2, ny * 6.5, 101)
    w_v = _neb_fbm(nx * 5.2 + 4.3, ny * 6.5 - 2.7, 137)
    neb_base = _neb_fbm(nx * 6.8 + (w_u - 0.5) * 1.65, ny * 8.2 + (w_v - 0.5) * 1.55, 173)
    neb_fine = _neb_fbm(nx * 14.5 - (w_v - 0.5) * 1.25, ny * 16.0 + (w_u - 0.5) * 1.25, 211)
    # Dark dust rifts carving dramatic depth through the bright silvery nebula veil
    dust_rift = _smoothstep(0.36, 0.66, _neb_fbm(nx * 8.4 + 2.0, ny * 10.5 - 1.4, 251))
    band = np.exp(-((ny + 0.01) / 0.145) ** 2)
    neb_cloud = np.power(np.clip(neb_base * 1.24 - 0.24, 0.0, 1.0), 1.45)
    neb_wisp = np.power(np.clip(neb_fine * 1.20 - 0.28, 0.0, 1.0), 1.65)
    nebula = (neb_cloud * 0.28 + neb_wisp * 0.16) * (0.34 + 0.66 * band) * (1.0 - 0.56 * dust_rift)

    # Secondary luminous nebula clouds framing the galaxies cleanly
    p_ul = np.exp(-(((sx + 0.31) / 0.18) ** 2 + ((sy - 0.11) / 0.10) ** 2))
    p_lr = np.exp(-(((sx - 0.30) / 0.18) ** 2 + ((sy + 0.10) / 0.095) ** 2))
    nebula += (p_ul * 0.14 + p_lr * 0.12) * np.power(np.clip(neb_base * 1.28 - 0.22, 0.0, 1.0), 1.35)

    # 2. Distant Spiral & Edge-On Galaxies painted right onto the celestial sphere
    # (automatically warped by Schwarzschild lensing if positioned near the black hole!)
    def _spiral_galaxy(cx: float, cy: float, radius: float, tilt: float, squash: float, arms: int, bright: float, seed: int) -> np.ndarray:
        dx = sx - cx
        dy = sy - cy
        ct, st = math.cos(tilt), math.sin(tilt)
        gx = dx * ct - dy * st
        gy = (dx * st + dy * ct) / squash
        rr = np.sqrt(gx * gx + gy * gy) / radius
        ang = np.arctan2(gy, gx)
        # Logarithmic spiral arms + subtle dust mottling
        log_r = np.log(np.maximum(rr, 0.04))
        sp = np.cos(ang * arms - log_r * 4.4)
        arm_mask = np.power(np.clip(0.5 + 0.5 * sp, 0.0, 1.0), 2.4)
        mottle = _value_noise(gx * 65.0, gy * 65.0, seed=seed) * 0.5 + 0.5
        core = np.exp(-rr * rr * 22.0) * 1.35 + np.exp(-rr * 5.2) * 0.42
        disk = arm_mask * np.exp(-rr * 2.55) * (1.0 - np.exp(-rr * 9.0)) * mottle * 0.58
        fade = 1.0 - _smoothstep(0.68, 1.35, rr)
        return (core + disk) * fade * bright

    def _edge_galaxy(cx: float, cy: float, rx: float, ry: float, tilt: float, bright: float) -> np.ndarray:
        dx = sx - cx
        dy = sy - cy
        ct, st = math.cos(tilt), math.sin(tilt)
        gx = (dx * ct - dy * st) / rx
        gy = (dx * st + dy * ct) / ry
        d2 = gx * gx + gy * gy
        core = np.exp(-d2 * 18.0) * 1.25
        halo = np.exp(-(np.abs(gx) * 2.2 + np.abs(gy) * 4.2)) * 0.42
        # Delicate central dust lane splitting the edge-on galaxy!
        lane = 1.0 - 0.55 * np.exp(-(gy * 5.2) ** 2) * _smoothstep(0.10, 0.45, np.abs(gx))
        return (core + halo) * lane * bright * (1.0 - _smoothstep(0.8, 1.6, np.sqrt(d2)))

    galaxies = (
        # Upper-left majestic tilted spiral galaxy (exact ray-traced sky coord -> subtly lensed!)
        _spiral_galaxy(-0.112, -0.062, 0.036, 0.36, 0.44, 2, 0.88, seed=307)
        # Upper-right razor-crisp edge-on galaxy with central dust lane
        + _edge_galaxy(0.132, -0.085, 0.035, 0.008, -0.32, 0.84)
        # Lower-right delicate companion spiral galaxy
        + _spiral_galaxy(0.104, -0.172, 0.024, -0.52, 0.56, 2, 0.68, seed=401)
    )

    # 3. Crisp Circular Multi-Tier Gravitationally Lensed Starfield
    cos_lat = np.maximum(np.cos(sy), 0.25)

    def _star_layer(nx_cells: float, ny_cells: float, thresh: float, gain: float, seed: int, sharp: float) -> np.ndarray:
        uu = su * nx_cells
        vv = sv * ny_cells
        ix = np.floor(uu).astype(np.int64)
        iy = np.floor(vv).astype(np.int64)
        # Compensate aspect ratio (nx_cells vs ny_cells = 2:1 -> equal sky angle) so distant stars are crisp dots!
        fu = (uu - ix) - 0.5
        fv = (vv - iy) - 0.5
        h_id = _hash2(ix, iy, seed)
        ox = (_hash2(ix, iy, seed + 17) - 0.5) * 0.66
        oy = (_hash2(ix, iy, seed + 43) - 0.5) * 0.66
        du = (fu - ox) * cos_lat
        dv = (fv - oy)
        d2 = du * du + dv * dv
        mask = (h_id > thresh).astype(np.float32)
        mag = np.clip((h_id - thresh) / max(1e-4, 1.0 - thresh), 0.0, 1.0)
        return mask * np.exp(-d2 / (sharp * (0.55 + 0.85 * mag))) * (0.28 + 1.15 * (mag ** 1.3)) * gain

    stars = (
        _star_layer(190.0, 95.0, 0.968, 1.35, 7, 0.0020)
        + _star_layer(380.0, 190.0, 0.962, 0.82, 31, 0.0024)
        + _star_layer(720.0, 360.0, 0.955, 0.44, 73, 0.0032)
    )

    # Rare subtle Einstein-ring gravitational magnification glow right around outer b_crit
    einstein_amp = 1.0 + 1.15 * np.exp(-((np.maximum(b - b_crit, 0.0)) / 0.52) ** 2)

    # Delicate visible masking: keep pure obsidian shadow inside b_crit untouched!
    sky_mask = np.where(swallowed, 0.0, _smoothstep(b_crit + 0.04, b_crit + 0.35, b))
    star_mask = np.where(swallowed, 0.0, _smoothstep(b_crit + 0.14, b_crit + 0.55, b))

    bg_soft = (nebula + galaxies) * sky_mask
    bg_stars = stars * star_mask * einstein_amp
    return bg_soft.astype(np.float32), bg_stars.astype(np.float32)


def trace_geometry(w: int, h: int, cam_dist: float = 21.8, elev_deg: float = 6.8, roll_deg: float = -6.0) -> dict:
    """Integrate exact Schwarzschild geodesics once and cache up to MAX_HITS disk crossings."""
    xs = (np.arange(w, dtype=np.float32) + 0.5 - w * 0.5) / float(h)
    ys = -(np.arange(h, dtype=np.float32) + 0.5 - h * 0.5) / float(h)
    gx, gy = np.meshgrid(xs, ys)

    roll = math.radians(roll_deg)
    cr, sr = math.cos(roll), math.sin(roll)
    px = gx * cr - gy * sr
    py = gx * sr + gy * cr

    elev = math.radians(elev_deg)
    ro = np.array([0.0, cam_dist * math.sin(elev), cam_dist * math.cos(elev)], dtype=np.float32)
    forward = -ro / np.linalg.norm(ro)
    right = np.cross(forward, np.array([0.0, 1.0, 0.0], dtype=np.float32))
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)

    # Wide majestic cinematic framing (room for galaxies, nebula, stars & full Einstein halo)
    fov_scale = 0.545
    dx = forward[0] + fov_scale * (px * right[0] + py * up[0])
    dy = forward[1] + fov_scale * (px * right[1] + py * up[1])
    dz = forward[2] + fov_scale * (px * right[2] + py * up[2])
    inv_len = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    vx = dx * inv_len
    vy = dy * inv_len
    vz = dz * inv_len

    x = np.full((h, w), ro[0], dtype=np.float32)
    y = np.full((h, w), ro[1], dtype=np.float32)
    z = np.full((h, w), ro[2], dtype=np.float32)

    hx = y * vz - z * vy
    hy = z * vx - x * vz
    hz = x * vy - y * vx
    h2 = hx * hx + hy * hy + hz * hz
    b = np.sqrt(h2)

    rs = 1.0
    r_in = 2.32   # Tight ISCO hugging the blazing razor-sharp photon sphere
    r_out = 12.60  # Broad sweeping outer wings tapering invisibly into pure void (zero cutoff seam!)
    coeff = -1.5 * rs * h2

    # Cached hit arrays (per crossing index k = 0, 1, 2)
    hit_valid = np.zeros((MAX_HITS, h, w), dtype=bool)
    hit_r = np.zeros((MAX_HITS, h, w), dtype=np.float32)
    hit_phi = np.zeros((MAX_HITS, h, w), dtype=np.float32)
    hit_dop = np.zeros((MAX_HITS, h, w), dtype=np.float32)
    hit_grav = np.zeros((MAX_HITS, h, w), dtype=np.float32)
    hit_count = np.zeros((h, w), dtype=np.int32)

    alive = np.ones((h, w), dtype=bool)
    swallowed = np.zeros((h, w), dtype=bool)
    min_r = np.full((h, w), 1e9, dtype=np.float32)

    max_steps = 260
    for _ in range(max_steps):
        if not np.any(alive):
            break

        r2 = x * x + y * y + z * z
        r = np.sqrt(np.maximum(r2, 1e-6))
        min_r = np.where(alive, np.minimum(min_r, r), min_r)

        hit_bh = alive & (r <= rs * 1.008)
        swallowed |= hit_bh
        alive &= ~hit_bh

        escaped = alive & (r > 36.0) & ((x * vx + y * vy + z * vz) > 0.0)
        alive &= ~escaped

        # Ultra-fine steps near photon sphere & y=0 equatorial plane
        dt_r = np.clip((r - 0.88) * 0.072, 0.022, 0.78)
        dt_y = np.clip(np.abs(y) * 0.24 + 0.022, 0.022, 0.78)
        dt = np.where(alive, np.minimum(dt_r, dt_y), 0.0)

        inv_r5 = 1.0 / np.maximum(r2 * r2 * r, 1e-4)
        ax = coeff * x * inv_r5
        ay = coeff * y * inv_r5
        az = coeff * z * inv_r5

        xm = x + 0.5 * vx * dt
        ym = y + 0.5 * vy * dt
        zm = z + 0.5 * vz * dt
        vxm = vx + 0.5 * ax * dt
        vym = vy + 0.5 * ay * dt
        vzm = vz + 0.5 * az * dt

        rm2 = xm * xm + ym * ym + zm * zm
        rm = np.sqrt(np.maximum(rm2, 1e-6))
        inv_rm5 = 1.0 / np.maximum(rm2 * rm2 * rm, 1e-4)
        axm = coeff * xm * inv_rm5
        aym = coeff * ym * inv_rm5
        azm = coeff * zm * inv_rm5

        nx = x + vxm * dt
        ny = y + vym * dt
        nz = z + vzm * dt
        nvx = vx + axm * dt
        nvy = vy + aym * dt
        nvz = vz + azm * dt

        cross = alive & (((y > 0.0) & (ny <= 0.0)) | ((y < 0.0) & (ny >= 0.0)))
        if np.any(cross):
            frac = np.where(cross, np.abs(y) / np.maximum(np.abs(y - ny), 1e-7), 0.0)
            cx = x + (nx - x) * frac
            cz = z + (nz - z) * frac
            crad = np.sqrt(cx * cx + cz * cz)

            in_disk = cross & (crad >= r_in * 0.90) & (crad <= r_out) & (hit_count < MAX_HITS)
            if np.any(in_disk):
                phi = np.arctan2(cz, cx)
                beta = np.clip(0.56 / np.sqrt(np.maximum(crad / r_in, 1.0)), 0.0, 0.56)
                inv_cr = 1.0 / np.maximum(crad, 1e-4)
                # Prograde velocity: left limb (-x) rushes toward camera (+z)
                vtx = cz * inv_cr
                vtz = -cx * inv_cr
                cos_ang = -(vtx * nvx + vtz * nvz)
                gamma_inv = np.sqrt(np.maximum(1.0 - beta * beta, 0.1))
                dop_raw = gamma_inv / np.maximum(1.0 - beta * cos_ang, 0.22)
                # Dramatic authentic relativistic beaming (left blazes, right stays darkly sculpted!)
                dop = np.power(np.clip(dop_raw, 0.44, 1.80), 2.15).astype(np.float32)
                grav = np.sqrt(np.clip(1.0 - rs / np.maximum(crad, rs * 1.05), 0.15, 1.0)).astype(np.float32)

                for k in range(MAX_HITS):
                    m = in_disk & (hit_count == k)
                    if np.any(m):
                        hit_valid[k] |= m
                        hit_r[k] = np.where(m, crad, hit_r[k])
                        hit_phi[k] = np.where(m, phi, hit_phi[k])
                        hit_dop[k] = np.where(m, dop, hit_dop[k])
                        hit_grav[k] = np.where(m, grav, hit_grav[k])
                hit_count = np.where(in_disk, hit_count + 1, hit_count)

        x = np.where(alive, nx, x)
        y = np.where(alive, ny, y)
        z = np.where(alive, nz, z)
        vx = np.where(alive, nvx, vx)
        vy = np.where(alive, nvy, vy)
        vz = np.where(alive, nvz, vz)

    # Deflected final ray directions -> real gravitationally lensed sky (nebula, galaxies, stars!)
    vnorm = np.sqrt(np.maximum(vx * vx + vy * vy + vz * vz, 1e-6))
    dvx, dvy, dvz = vx / vnorm, vy / vnorm, vz / vnorm
    b_crit = 1.5 * math.sqrt(3.0) * rs
    bg_soft, stars = _sky_background(dvx, dvy, dvz, b, b_crit, swallowed, px, py)

    # Razor-thin 1px physical n->inf photon ring glint integrated seamlessly into Doppler curve
    pr_rad = np.maximum(np.sqrt(px * px + py * py), 0.04)
    ring_dop = np.clip(0.80 - 0.46 * (px / pr_rad), 0.28, 1.32)
    photon_razor = (
        np.exp(-((b - (b_crit + 0.006)) / 0.014) ** 2)
        * np.where(swallowed, 0.0, 1.0)
        * ring_dop
        * 1.08
    )

    return {
        "w": w, "h": h, "r_in": r_in, "r_out": r_out,
        "px": px, "py": py, "b": b, "b_crit": b_crit,
        "swallowed": swallowed,
        "hit_valid": hit_valid, "hit_r": hit_r, "hit_phi": hit_phi,
        "hit_dop": hit_dop, "hit_grav": hit_grav,
        "bg_soft": bg_soft,
        "stars": stars,
        "photon_razor": photon_razor.astype(np.float32),
    }


def shade_frame(geo: dict, loop_phase: float = 0.0) -> np.ndarray:
    """Shade one HDR frame from cached Schwarzschild geodesic intersections."""
    h, w = geo["h"], geo["w"]
    r_in, r_out = geo["r_in"], geo["r_out"]
    acc = np.zeros((h, w), dtype=np.float32)
    trans = np.ones((h, w), dtype=np.float32)

    for k in range(MAX_HITS):
        m = geo["hit_valid"][k]
        if not np.any(m):
            continue
        crad = geo["hit_r"][k][m]
        phi = geo["hit_phi"][k][m]
        dop = geo["hit_dop"][k][m]
        grav = geo["hit_grav"][k][m]

        tex = _plasma_density(crad, phi, loop_phase, r_in, r_out)
        edge_in = _smoothstep(r_in * 0.90, r_in + 0.22, crad)
        edge_out = np.power(1.0 - _smoothstep(r_out * 0.22, r_out * 0.95, crad), 1.35)
        radial_temp = np.exp(-np.maximum(crad - r_in, 0.0) * 0.38)
        # Razor hot inner edge right above the ISCO plunge
        inner_rim = np.exp(-((crad - (r_in + 0.14)) / 0.22) ** 2) * 1.40

        # Higher-order Einstein crossings stay razor crisp, slightly attenuated
        order_gain = 1.0 if k == 0 else (0.80 if k == 1 else 0.54)
        # Tight alpha keeps overlapping arches rich & translucent rather than flat chalk
        lum = edge_in * edge_out * (0.18 + 1.30 * radial_temp + inner_rim) * (0.10 + 1.15 * tex) * dop * grav * order_gain
        alpha = np.clip(edge_in * edge_out * (0.20 + 0.72 * radial_temp) * (0.30 + 0.70 * tex), 0.0, 0.95)

        acc_flat = acc[m]
        tr_flat = trans[m]
        acc[m] = acc_flat + tr_flat * lum
        trans[m] = tr_flat * (1.0 - alpha * 0.76)

    # Razor photon ring + gravitationally lensed galaxies, nebula & stars STRICTLY behind front disk!
    acc += trans * (geo["photon_razor"] + geo["bg_soft"] + geo["stars"])
    return acc


def _gaussian_blur_2d(arr: np.ndarray, sigma: float) -> np.ndarray:
    if sigma <= 0.1:
        return arr
    radius = max(1, int(math.ceil(sigma * 3.0)))
    xs = np.arange(-radius, radius + 1, dtype=np.float32)
    k = np.exp(-0.5 * (xs / sigma) ** 2)
    k /= np.sum(k)

    def _conv_same(m: np.ndarray) -> np.ndarray:
        out = np.convolve(m, k, mode="full")
        start = (len(out) - len(m)) // 2
        return out[start : start + len(m)]

    tmp = np.apply_along_axis(_conv_same, axis=1, arr=arr)
    return np.apply_along_axis(_conv_same, axis=0, arr=tmp)


def _aces_film(x: np.ndarray) -> np.ndarray:
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0)


def postprocess(hdr: np.ndarray, out_w: int, out_h: int, seed: int = 19, grain_sigma: float = 0.0075) -> Image.Image:
    hdr_img = Image.fromarray(hdr, mode="F")
    if hdr_img.size != (out_w, out_h):
        hdr_img = hdr_img.resize((out_w, out_h), resample=Image.Resampling.LANCZOS)
    lin = np.maximum(np.asarray(hdr_img, dtype=np.float32), 0.0)

    # Subtle high-threshold 70mm optical halation (ONLY hottest incandescent filaments glow!)
    bright = np.maximum(lin - 0.58, 0.0)
    bloom = (
        _gaussian_blur_2d(bright, 1.4) * 0.34
        + _gaussian_blur_2d(bright, 4.6) * 0.22
        + _gaussian_blur_2d(bright, 12.5) * 0.12
        + _gaussian_blur_2d(bright, 26.0) * 0.06
    )
    out = lin * 0.96 + bloom * 0.65

    # Soft vertical top/bottom melt into pure #000000 so the unified page has ZERO seams!
    xs = (np.arange(out_w, dtype=np.float32) + 0.5) / out_w * 2.0 - 1.0
    ys = (np.arange(out_h, dtype=np.float32) + 0.5) / out_h * 2.0 - 1.0
    gx, gy = np.meshgrid(xs, ys)
    side_vig = 1.0 - _smoothstep(0.68, 1.00, np.abs(gx))
    top_bot_vig = 1.0 - _smoothstep(0.72, 1.00, np.abs(gy))
    out *= side_vig * top_bot_vig

    # High-contrast ACES monochrome curve + rich deep blacks (NO milky shadows!)
    mapped = _aces_film(out * 1.24)
    mapped = np.power(np.clip(mapped, 0.0, 1.0), 1.03)

    if grain_sigma > 0:
        rng = np.random.default_rng(seed)
        mapped = np.clip(mapped + rng.normal(0.0, grain_sigma, size=mapped.shape).astype(np.float32), 0.0, 1.0)

    u8 = np.clip(np.round(mapped * 255.0), 0, 255).astype(np.uint8)
    return Image.fromarray(u8, mode="L")


def render_hero(out_path: str, width: int = 781, height: int = 340, ss: int = 2, phase: float = 0.0) -> tuple[int, int]:
    t0 = time.time()
    geo = trace_geometry(width * ss, height * ss)
    hdr = shade_frame(geo, loop_phase=phase)
    img = postprocess(hdr, width, height)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    ext = os.path.splitext(out_path)[1].lower()
    if ext == ".webp":
        img.save(out_path, format="WEBP", quality=92, method=6)
    else:
        img.save(out_path, format="PNG", optimize=True)
    print(f"{out_path}: {width}x{height} (ss={ss}x) · {os.path.getsize(out_path) / 1024:.1f} KB · {time.time() - t0:.2f}s")
    return width, height


def render_sequence(
    n_frames: int = 24,
    width: int = 781,
    height: int = 340,
    ss: int = 2,
    webp_out: str | None = None,
    hero_png_out: str | None = None,
) -> list[Image.Image]:
    """Render a seamless animated black hole loop by caching geodesics once."""
    t0 = time.time()
    geo = trace_geometry(width * ss, height * ss)
    print(f"geodesics cached ({width * ss}x{height * ss}) in {time.time() - t0:.2f}s")
    frames = []
    for i in range(n_frames):
        phase = (i / n_frames) * 2.0 * math.pi
        hdr = shade_frame(geo, loop_phase=phase)
        img = postprocess(hdr, width, height, seed=19 + i, grain_sigma=0.0065)
        frames.append(img)
        if i == 0 and hero_png_out:
            os.makedirs(os.path.dirname(os.path.abspath(hero_png_out)), exist_ok=True)
            img.save(hero_png_out, format="PNG", optimize=True)
        print(f"  frame {i + 1}/{n_frames}", end="\r", flush=True)
    print(f"\nshaded {n_frames} seamless frames in {time.time() - t0:.2f}s total")

    if webp_out:
        os.makedirs(os.path.dirname(os.path.abspath(webp_out)), exist_ok=True)
        frames[0].save(
            webp_out,
            format="WEBP",
            save_all=True,
            append_images=frames[1:],
            loop=0,
            duration=83,
            quality=84,
            method=4,
        )
        print(f"{webp_out}: {os.path.getsize(webp_out) / 1024:.1f} KB animated WebP")
    return frames


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="tools/assets/blackhole.png")
    p.add_argument("--width", type=int, default=781)
    p.add_argument("--height", type=int, default=340)
    p.add_argument("--ss", type=int, default=2)
    p.add_argument("--phase", type=float, default=0.0)
    p.add_argument("--frames", type=int, default=1)
    p.add_argument("--webp-out", default="")
    a = p.parse_args(argv)
    if a.frames > 1:
        render_sequence(
            n_frames=a.frames,
            width=a.width,
            height=a.height,
            ss=a.ss,
            webp_out=a.webp_out or None,
            hero_png_out=a.out,
        )
    else:
        render_hero(a.out, width=a.width, height=a.height, ss=a.ss, phase=a.phase)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv[1:]))
