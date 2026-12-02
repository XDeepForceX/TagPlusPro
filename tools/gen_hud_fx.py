"""HUD frame, heart, ping bars and nametag-effect particle sprites."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from tp_common import *

SS = 4  # supersample factor


def _norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _shade(h, light=(-0.45, -0.6, 0.66), k=7.0):
    dy, dx = np.gradient(h)
    n = _norm(np.dstack([-dx * k, -dy * k, np.ones_like(h)]))
    L = _norm(np.array(light))
    diff = np.clip((n * L).sum(-1), 0, 1)
    Hh = _norm(L + np.array([0, 0, 1.0]))
    spec = np.clip((n * Hh).sum(-1), 0, 1)
    return n, diff, spec


# ---------------------------------------------------------------- nametag frame
def make_frame(out):
    N = 128 * SS
    yy, xx = np.mgrid[0:N, 0:N] / SS
    cx = cy = 64.0
    hb, R = 61.0, 27.0
    qx = np.abs(xx - cx) - (hb - R)
    qy = np.abs(yy - cy) - (hb - R)
    sdf = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - R
    cover = smoothstep(0.6, -0.6, sdf)
    depth = -sdf
    # --- brushed metal rim
    gy, gx = np.gradient(sdf)
    lit = np.clip(-0.62 * gx - 0.78 * gy, -1, 1)
    brushed = value_noise(N, N, 1.0 * SS, 46.0 * SS, 3) * 0.5 + value_noise(N, N, 1.0, 9.0 * SS, 4) * 0.5
    rim_w = 8.0
    bev = smoothstep(0, rim_w, depth)
    metal = 0.42 + 0.30 * lit * (1 - bev * 0.4) + 0.14 * (brushed - 0.5) + 0.22 * np.exp(-((depth - 2.4) / 1.3) ** 2) * (0.5 + 0.5 * lit)
    steel = np.dstack([metal * 0.93, metal * 0.97, metal * 1.05])
    steel += (np.exp(-((depth - 1.1) / 0.55) ** 2) * 0.28 * (0.6 + 0.4 * lit))[..., None]
    steel -= (np.exp(-((depth - rim_w) / 0.9) ** 2) * 0.38)[..., None]
    # --- glass interior
    inner = smoothstep(rim_w - 0.4, rim_w + 0.6, depth)
    gy_ = np.clip((yy - 8) / 112, 0, 1)
    glass = np.dstack([0.035 + 0.05 * (1 - gy_), 0.065 + 0.07 * (1 - gy_), 0.11 + 0.10 * (1 - gy_)])
    top_gloss = smoothstep(62, 14, yy) * smoothstep(8, 22, depth) * 0.22
    streak = np.exp(-(((xx - 20) * 0.7 + (yy - 20) * 0.7 - (xx * 0.0)) / 9.0) ** 2) * 0.0
    diag = np.exp(-(((xx + yy * 0.55) - 70) / 7.5) ** 2) * smoothstep(6, 18, depth) * smoothstep(75, 30, yy) * 0.12
    glow_bot = smoothstep(0.55, 1.0, gy_) * smoothstep(6, 14, depth) * 0.14
    glass = glass + (top_gloss + diag)[..., None] + glow_bot[..., None] * np.array([0.1, 0.55, 0.9])
    glass_a = 0.58 + 0.18 * gy_
    rgb = steel * (1 - inner[..., None]) + glass * inner[..., None]
    alpha = (1 - inner) * 1.0 + inner * glass_a
    alpha = alpha * cover
    shadow = smoothstep(2.2, 0.0, sdf) * (sdf > 0) * 0.30
    alpha = np.maximum(alpha, shadow)
    rgb = np.where((alpha > 0)[..., None], rgb, 0)
    rgb, alpha = downsample_rgba(np.clip(rgb, 0, 1), alpha, SS)
    save_rgba(out, rgb, alpha)


# ---------------------------------------------------------------- heart
def _heart_mask(N, scale=0.372, cy=0.53):
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    x = (xx - N / 2) / (N * scale)
    y = -(yy - N * cy) / (N * scale)
    f = (x * x + y * y - 1) ** 3 - x * x * y ** 3
    return f <= 0


def make_heart(out, empty=False):
    N = 64 * SS * 2
    mask = _heart_mask(N)
    soft = ndi.gaussian_filter(mask.astype(float), 1.2)
    dist = ndi.distance_transform_edt(mask)
    hmap = (dist / dist.max()) ** 0.55
    hmap = ndi.gaussian_filter(hmap, 9.0)
    n, diff, spec = _shade(hmap, k=40.0)
    t = np.clip(hmap * 1.35, 0, 1)
    if not empty:
        base = ramp(t, [(0.0, '#3a030c'), (0.18, '#7d0618'), (0.55, '#c8101f'), (1.0, '#f23a45')])
        rgb = base * (0.34 + 0.78 * diff[..., None])
        rgb += (np.clip((spec - 0.86) / 0.14, 0, 1) ** 2.4 * 0.8)[..., None]
        yy, xx = np.mgrid[0:N, 0:N] / N
        win = np.exp(-(((xx - 0.34) / 0.07) ** 2 + ((yy - 0.31) / 0.045) ** 2))
        win2 = np.exp(-(((xx - 0.66) / 0.025) ** 2 + ((yy - 0.62) / 0.02) ** 2)) * 0.35
        rgb = rgb + (win * 0.85 + win2)[..., None]
        sss = np.exp(-((1 - t) / 0.35) ** 2) * 0.12
        rgb += sss[..., None] * np.array([0.9, 0.1, 0.1])
        rgb *= (0.55 + 0.45 * smoothstep(0, 5, dist))[..., None]
        alpha = soft
    else:
        base = ramp(t, [(0.0, '#16090b'), (0.4, '#2b1317'), (1.0, '#47262c')])
        rgb = base * (0.5 + 0.7 * diff[..., None])
        rgb += (np.clip((spec - 0.85) / 0.15, 0, 1) ** 2 * 0.5)[..., None]
        rim = np.exp(-((dist - 3.0) / 2.0) ** 2) * 0.55
        rgb += rim[..., None] * np.array([0.55, 0.12, 0.15])
        alpha = soft * (0.55 + 0.25 * t)
    rgb = np.clip(rgb, 0, 1) * (alpha > 0)[..., None]
    rgb, alpha = downsample_rgba(rgb, alpha, SS * 2)
    save_rgba(out, rgb, alpha)


# ---------------------------------------------------------------- ping bars
BAR_X0, BAR_STEP, BAR_W = 6, 14, 10


def make_ping(out, lit=True):
    N = 64 * SS
    yy, xx = np.mgrid[0:N, 0:N] / SS
    rgb = np.zeros((N, N, 3))
    alpha = np.zeros((N, N))
    for i in range(4):
        x0 = BAR_X0 + i * BAR_STEP
        hgt = 14 + i * 12
        top = 58 - hgt
        xc = x0 + BAR_W / 2
        r = 4.2
        qx = np.abs(xx - xc) - (BAR_W / 2 - r)
        qy = np.abs(yy - (top + 58) / 2) - ((58 - top) / 2 - r)
        sdf = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r
        cov = smoothstep(0.5, -0.5, sdf)
        nx = np.clip((xx - xc) / (BAR_W / 2), -1, 1)
        nz = np.sqrt(np.clip(1 - nx * nx * 0.75, 0, 1))
        L = np.array([-0.5, -0.4, 0.77])
        L = L / np.linalg.norm(L)
        diff = np.clip(nx * 0.87 * L[0] + nz * L[2], 0, 1)
        vgrad = np.clip((yy - top) / (58 - top + 1e-6), 0, 1)
        if lit:
            base = 0.62 + 0.38 * diff - 0.12 * vgrad
            col = np.dstack([base, base * 0.99, base * 0.98])
            gloss = np.exp(-(((xx - (xc - 2.3)) / 1.1) ** 2)) * smoothstep(top + 2, top + 5, yy) * smoothstep(58 - 6, 58 - 22, yy) * 0.55
            cap = np.exp(-(((yy - (top + 2.2)) / 1.0) ** 2)) * (np.abs(nx) < 0.8) * 0.35
            col = col + (gloss + cap)[..., None]
            col -= (np.exp(-((sdf + 0.7) / 0.7) ** 2) * 0.22)[..., None]
            a = cov
        else:
            base = 0.16 + 0.12 * diff
            col = np.dstack([base * 0.95, base, base * 1.1])
            col += (np.exp(-(((xx - (xc - 2.3)) / 1.0) ** 2)) * 0.10 * smoothstep(top + 2, top + 6, yy))[..., None]
            a = cov * 0.62
        m = cov > rgb.shape[0] * 0 + 1e-3
        rgb = np.where(m[..., None], col, rgb)
        alpha = np.maximum(alpha, a)
    rgb, alpha = downsample_rgba(np.clip(rgb, 0, 1), alpha, SS)
    save_rgba(out, rgb, alpha)


# ---------------------------------------------------------------- flames
def _flame(seed, pal, ember_glow=0.22):
    N = 64 * SS
    yy, xx = np.mgrid[0:N, 0:N] / N
    x = (xx - 0.5) * 2
    y = (0.94 - yy) / 0.88  # 0 = base, 1 = tip
    nz = fbm(N, N, N / 5, N / 5, seed, 4)
    rgb = np.zeros((N, N, 3))
    alpha = np.zeros((N, N))
    layers = [
        (pal[0], 1.0, 1.00, [(-0.32, 0.55, 0.9), (0.30, 0.72, -0.8), (0.0, 1.0, 0.4)]),
        (pal[1], 0.78, 0.84, [(-0.18, 0.62, -0.7), (0.20, 0.78, 0.9)]),
        (pal[2], 0.55, 0.64, [(0.0, 0.8, 0.5)]),
        (pal[3], 0.30, 0.40, [(0.0, 0.85, -0.3)]),
    ]
    for li, (col, wscale, hscale, tongues) in enumerate(layers):
        cov = np.zeros((N, N))
        for ti, (off, hh, sway) in enumerate(tongues):
            yn = np.clip(y / (hscale * hh), 0, 1.0)
            inside = (y >= 0) & (y <= hscale * hh)
            half = 0.34 * wscale * np.sin(np.pi * np.clip(yn, 0, 1) ** 0.62) * (1 - yn) ** 0.3
            cxl = off * wscale + sway * 0.12 * np.sin(yn * 3.1 + ti) * yn
            xw = x + (nz - 0.5) * 0.30 * yn
            edge = 0.045 + 0.05 * yn
            m = smoothstep(half + edge, half - edge, np.abs(xw - cxl)) * inside
            cov = np.maximum(cov, m)
        grad = np.clip(1 - np.clip(y, 0, 1) ** 2.2 * 0.75, 0, 1)
        c = np.broadcast_to(hexc(col), (N, N, 3)) * (0.78 + 0.34 * grad[..., None])
        a = cov * (1 - 0.55 * np.clip(y, 0, 1) ** 3.2)
        rgb = rgb * (1 - a[..., None]) + c * a[..., None]
        alpha = alpha + a * (1 - alpha)
    gx_, gy_ = x, (yy - 0.62) * 1.6
    glow = np.exp(-(gx_ ** 2 + gy_ ** 2) / 0.22) * ember_glow
    gc = hexc(pal[1])
    rgb = np.where(alpha[..., None] > 0.02, rgb, 0) + (gc * glow[..., None]) * (1 - alpha[..., None])
    alpha = np.clip(alpha + glow * (1 - alpha), 0, 1)
    return rgb, alpha


def make_flame(out, seed, pal, ember_glow=0.22):
    rgb, a = _flame(seed, pal, ember_glow)
    rgb, a = downsample_rgba(np.clip(rgb, 0, 1), a, SS)
    save_rgba(out, rgb, a)


def make_ember(out, seed=21, pal=('#ff3b0a', '#ff8a1c', '#ffd35a', '#fff6c8')):
    N = 64 * SS
    yy, xx = np.mgrid[0:N, 0:N] / N
    dx, dy = xx - 0.5, yy - 0.5
    ang = np.arctan2(dy, dx)
    r = np.sqrt(dx * dx + dy * dy)
    nz = fbm(N, N, N / 6, N / 6, seed, 4)
    wob = 0.19 + 0.05 * (nz - 0.5) * 2 + 0.015 * np.sin(ang * 5 + seed)
    body = smoothstep(wob + 0.03, wob - 0.025, r)
    t = np.clip(1 - r / wob, 0, 1) ** 0.8
    cracks = np.exp(-((fbm(N, N, N / 8, N / 8, seed + 5, 3) - 0.5) / 0.05) ** 2)
    t = np.clip(t * (0.75 + 0.5 * nz) + cracks * 0.25, 0, 1)
    col = ramp(t, [(0.0, pal[0]), (0.35, pal[1]), (0.7, pal[2]), (1.0, pal[3])])
    glow = np.exp(-(r / 0.30) ** 2) * 0.55
    rgb = col * body[..., None] + hexc(pal[1]) * (glow * (1 - body))[..., None]
    alpha = np.clip(body + glow * (1 - body) * 0.9, 0, 1)
    rgb, alpha = downsample_rgba(np.clip(rgb, 0, 1), alpha, SS)
    save_rgba(out, rgb, alpha)


# ---------------------------------------------------------------- water
def make_droplet(out):
    N = 64 * SS
    yy, xx = np.mgrid[0:N, 0:N] / N
    rad, ccy = 0.255, 0.64
    cone_top = 0.09
    half = np.where(yy < ccy, rad * np.clip((yy - cone_top) / (ccy - cone_top), 0, 1) ** 1.55,
                    np.sqrt(np.clip(rad ** 2 - (yy - ccy) ** 2, 0, None)))
    half = np.where(yy < cone_top, 0, half)
    d = np.abs(xx - 0.5)
    mask = smoothstep(half + 0.004, half - 0.004, d) * (yy > cone_top)
    dist = ndi.distance_transform_edt(mask > 0.5)
    h = ndi.gaussian_filter((dist / dist.max()) ** 0.6, 3.0)
    n, diff, spec = _shade(h, k=22.0)
    fres = (1 - n[..., 2]) ** 1.6
    base = np.broadcast_to(hexc('#2f8fd8'), (N, N, 3))
    inner_dark = (1 - h) * 0.0
    caustic = np.exp(-(((xx - 0.57) / 0.10) ** 2 + ((yy - 0.74) / 0.07) ** 2)) * 0.8
    shade_tl = np.exp(-(((xx - 0.42) / 0.12) ** 2 + ((yy - 0.58) / 0.12) ** 2)) * 0.25
    rgb = base * (0.55 + 0.5 * diff[..., None]) + fres[..., None] * hexc('#a8ecff') * 0.8
    rgb += caustic[..., None] * hexc('#d6f8ff') - shade_tl[..., None] * 0.35
    hi = np.exp(-(((xx - 0.42) / 0.045) ** 2 + ((yy - 0.55) / 0.07) ** 2)) * 1.0
    hi2 = np.exp(-(((xx - 0.60) / 0.02) ** 2 + ((yy - 0.72) / 0.018) ** 2)) * 0.7
    rgb += (hi + hi2)[..., None]
    alpha = mask * np.clip(0.34 + 0.55 * fres + 0.45 * caustic + 0.6 * (hi + hi2), 0, 1)
    rgb = np.clip(rgb, 0, 1) * (mask > 0)[..., None]
    rgb, alpha = downsample_rgba(rgb, alpha, SS)
    save_rgba(out, rgb, alpha)


def make_bubble(out):
    N = 64 * SS
    yy, xx = np.mgrid[0:N, 0:N] / N
    dx, dy = xx - 0.5, yy - 0.5
    r = np.sqrt(dx * dx + dy * dy)
    R = 0.40
    mask = smoothstep(R + 0.006, R - 0.006, r)
    q = np.clip(r / R, 0, 1)
    nz = np.sqrt(np.clip(1 - q * q, 0, 1))
    fres = (1 - nz) ** 2.4
    ang = np.arctan2(dy, dx)
    film = 0.5 + 0.5 * np.cos(2 * np.pi * ((q * 1.1 + 0.15 * np.sin(ang * 2))[..., None] + np.array([0, 0.33, 0.66])[None, None, :]))
    base = np.broadcast_to(hexc('#8fd8ff'), (N, N, 3))
    rgb = base * 0.5 + film * 0.5
    rgb = rgb * (0.5 + 0.5 * fres[..., None]) + fres[..., None] * 0.35
    arc = np.exp(-((np.sqrt((dx + 0.12) ** 2 + (dy + 0.12) ** 2) - 0.255) / 0.014) ** 2) * ((dx < -0.02) & (dy < -0.02) & (dx + dy < -0.1))
    dot = np.exp(-(((dx - 0.17) / 0.028) ** 2 + ((dy - 0.19) / 0.020) ** 2)) * 0.55
    rgb = rgb + (arc * 0.95 + dot)[..., None]
    alpha = mask * np.clip(0.07 + 0.80 * fres + 0.95 * arc + 0.8 * dot, 0, 1)
    rgb, alpha = downsample_rgba(np.clip(rgb, 0, 1), alpha, SS)
    save_rgba(out, rgb, alpha)


# ---------------------------------------------------------------- lightning
def _bolt(rng, p0, p1, depth, disp):
    pts = [p0, p1]
    for _ in range(depth):
        new = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            mid = (a + b) / 2
            d = b - a
            nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
            mid = mid + nrm * rng.normal(0, disp)
            new += [mid, b]
        pts = new
        disp *= 0.55
    return pts


def make_lightning(out, seed=5):
    rng = np.random.default_rng(seed)
    N = 64 * SS
    yy, xx = np.mgrid[0:N, 0:N] / SS
    main = _bolt(rng, np.array([38.0, 3.0]), np.array([25.0, 61.0]), 5, 8.0)
    segs = list(zip(main[:-1], main[1:]))
    widths = [1.0] * len(segs)
    for frac, ang, ln in [(0.30, 0.9, 20.0), (0.58, -0.8, 22.0), (0.78, 0.7, 13.0)]:
        i = int(frac * (len(main) - 1))
        a = main[i]
        dirv = main[min(i + 6, len(main) - 1)] - main[i]
        dirv = dirv / np.linalg.norm(dirv)
        c, s = np.cos(ang), np.sin(ang)
        d2 = np.array([c * dirv[0] - s * dirv[1], s * dirv[0] + c * dirv[1]])
        br = _bolt(rng, a, a + d2 * ln, 4, 4.0)
        for p, q in zip(br[:-1], br[1:]):
            segs.append((p, q))
            widths.append(0.55)
    dmin = np.full((N, N), 1e9)
    wmin = np.ones((N, N))
    for (p, q), wd in zip(segs, widths):
        pq = q - p
        L2 = float(pq @ pq) + 1e-9
        t = np.clip(((xx - p[0]) * pq[0] + (yy - p[1]) * pq[1]) / L2, 0, 1)
        d = np.sqrt((xx - (p[0] + t * pq[0])) ** 2 + (yy - (p[1] + t * pq[1])) ** 2)
        m = d < dmin
        dmin = np.where(m, d, dmin)
        wmin = np.where(m, wd, wmin)
    core = np.exp(-(dmin / (0.75 * wmin)) ** 2)
    mid = np.exp(-(dmin / (2.0 * wmin)) ** 2)
    glow = np.exp(-(dmin / 5.5) ** 2)
    rgb = hexc('#5a3cff') * glow[..., None] * 0.9 + hexc('#8fc4ff') * mid[..., None] * 0.9
    rgb = rgb * (1 - core[..., None]) + hexc('#ffffff') * core[..., None]
    alpha = np.clip(core + mid * 0.75 + glow * 0.40, 0, 1)
    rgb, alpha = downsample_rgba(np.clip(rgb, 0, 1), alpha, SS)
    save_rgba(out, rgb, alpha)


# ---------------------------------------------------------------- magic
def make_magic(out, seed=9):
    N = 64 * SS
    yy, xx = np.mgrid[0:N, 0:N] / N
    dx, dy = xx - 0.5, yy - 0.5
    r = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    nz = fbm(N, N, N / 5, N / 5, seed, 4)
    ring_r = 0.33 + 0.02 * np.sin(ang * 3 + 1.0) + 0.02 * (nz - 0.5)
    ring = np.exp(-((r - ring_r) / 0.022) ** 2)
    ring_soft = np.exp(-((r - ring_r) / 0.075) ** 2)
    arms = 0.5 + 0.5 * np.cos(3 * ang - r * 16 + (nz - 0.5) * 2.2)
    arms = (arms ** 2.2) * np.exp(-((r - 0.24) / 0.15) ** 2)
    core = np.exp(-(r / 0.10) ** 2)
    hal = np.exp(-(r / 0.30) ** 2) * 0.35
    t = np.clip(0.30 * ring_soft + 0.55 * arms + 0.8 * ring * 0.8 + core, 0, 1)
    col = ramp(t, [(0.0, '#4b14b8'), (0.35, '#8a3dff'), (0.65, '#d86bff'), (1.0, '#ffffff')])

    def star(cx, cy, s):
        ex, ey = np.abs(xx - cx), np.abs(yy - cy)
        return np.exp(-(ex * ey) / (s * 0.0009)) * np.exp(-(ex * ex + ey * ey) / (s * s * 0.012))

    sp = star(0.5, 0.5, 1.0) * 0.9 + star(0.82, 0.26, 0.5) * 0.8 + star(0.2, 0.70, 0.45) * 0.7 + star(0.7, 0.8, 0.35) * 0.6
    rgb = col + sp[..., None]
    alpha = np.clip(0.55 * ring_soft + 0.9 * ring + 0.65 * arms + 0.8 * core + hal + sp, 0, 1)
    rgb, alpha = downsample_rgba(np.clip(rgb, 0, 1), alpha, SS)
    save_rgba(out, rgb, alpha)


def generate(root):
    hud = os.path.join(root, 'hud')
    fx = os.path.join(root, 'fx')
    os.makedirs(hud, exist_ok=True)
    os.makedirs(fx, exist_ok=True)
    make_frame(os.path.join(hud, 'nametag_frame.png'))
    make_heart(os.path.join(hud, 'heart.png'))
    make_heart(os.path.join(hud, 'heart_empty.png'), empty=True)
    make_ping(os.path.join(hud, 'ping_bars.png'), True)
    make_ping(os.path.join(hud, 'ping_bars_off.png'), False)
    fire = ('#c4220a', '#ff7a14', '#ffc23d', '#fff2b8')
    soul = ('#0a6a8a', '#19c5e6', '#7ff0ff', '#eaffff')
    make_flame(os.path.join(fx, 'fire_flame.png'), 11, fire)
    make_ember(os.path.join(fx, 'fire_ember.png'))
    make_flame(os.path.join(fx, 'soul_fire.png'), 37, soul, 0.26)
    make_droplet(os.path.join(fx, 'water_droplet.png'))
    make_bubble(os.path.join(fx, 'water_bubble.png'))
    make_lightning(os.path.join(fx, 'lightning_arc.png'))
    make_magic(os.path.join(fx, 'magic_aura.png'))
