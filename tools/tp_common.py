"""Shared helpers for the TagPlus procedural texture generators."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def hexc(s):
    s = s.lstrip('#')
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64) / 255.0


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def ramp(t, stops):
    """Piecewise-linear colour ramp. stops = [(pos, '#hex' | rgb array), ...]."""
    pos = [p for p, _ in stops]
    cols = [hexc(c) if isinstance(c, str) else np.asarray(c) for _, c in stops]
    out = np.zeros(t.shape + (3,))
    for ch in range(3):
        out[..., ch] = np.interp(t, pos, [c[ch] for c in cols])
    return out


def value_noise(h, w, cell_y, cell_x, seed):
    r = np.random.default_rng(seed)
    gh = int(np.ceil(h / cell_y)) + 3
    gw = int(np.ceil(w / cell_x)) + 3
    g = r.random((gh, gw))
    ys = (np.arange(h) + 0.5) / cell_y
    xs = (np.arange(w) + 0.5) / cell_x
    y0 = np.floor(ys).astype(int)
    x0 = np.floor(xs).astype(int)
    fy = ys - y0
    fx = xs - x0
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    g00 = g[np.ix_(y0, x0)]
    g01 = g[np.ix_(y0, x0 + 1)]
    g10 = g[np.ix_(y0 + 1, x0)]
    g11 = g[np.ix_(y0 + 1, x0 + 1)]
    top = g00 * (1 - fx)[None, :] + g01 * fx[None, :]
    bot = g10 * (1 - fx)[None, :] + g11 * fx[None, :]
    return top * (1 - fy)[:, None] + bot * fy[:, None]


def fbm(h, w, cell_y, cell_x, seed, octaves=4):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += amp * value_noise(h, w, max(cell_y / (2 ** o), 1.0), max(cell_x / (2 ** o), 1.0), seed + o * 101)
        tot += amp
        amp *= 0.5
    return out / tot


def save_rgba(path, rgb, alpha):
    a = np.clip(alpha, 0, 1)
    img = np.dstack([np.clip(rgb, 0, 1), a])
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), 'RGBA').save(path, optimize=True)


def downsample(arr, f):
    """Box-filter downsample by integer factor on the first two axes (premultiplied for RGBA)."""
    h, w = arr.shape[:2]
    arr = arr.reshape(h // f, f, w // f, f, *arr.shape[2:])
    return arr.mean(axis=(1, 3))


def downsample_rgba(rgb, alpha, f):
    pm = rgb * alpha[..., None]
    pm = downsample(pm, f)
    a = downsample(alpha, f)
    out = np.where(a[..., None] > 1e-4, pm / np.maximum(a[..., None], 1e-4), 0.0)
    return out, a


def dilate_rgba(rgb, alpha, painted, iters=4):
    """Bleed colours of painted pixels into unpainted neighbours so mip/bilinear
    sampling at net edges never pulls in black or white."""
    rgb = rgb.copy()
    alpha = alpha.copy()
    painted = painted.copy()
    for _ in range(iters):
        k = np.ones((3, 3))
        cnt = ndi.convolve(painted.astype(float), k, mode='constant')
        grow = (~painted) & (cnt > 0)
        if not grow.any():
            break
        for ch in range(3):
            s = ndi.convolve(rgb[..., ch] * painted, k, mode='constant')
            rgb[..., ch][grow] = (s / np.maximum(cnt, 1))[grow]
        sa = ndi.convolve(alpha * painted, k, mode='constant')
        alpha[grow] = (sa / np.maximum(cnt, 1))[grow]
        painted = painted | grow
    return rgb, alpha, painted


def hash_cells(ix, iy, seed):
    v = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (seed * 83492791)
    return (v % 1000003) / 1000003.0


# ---------------------------------------------------------------- materials
# Each material takes a ctx dict: h, w, seed, X, Y, Z (normalised box coords per pixel),
# face name, and returns (rgb[h,w,3], alpha[h,w], spec[h,w]).

def m_fur(c, cols, stripe=None, stripe_freq=2.2, stripe_str=0.55, grain=0.35, belly=None):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    n1 = fbm(h, w, max(h / 3, 2), max(w / 4, 2), s, 4)
    n2 = fbm(h, w, h + 8, 1.3, s + 7, 3)
    n3 = value_noise(h, w, 1.0, 1.0, s + 13)
    t = 0.40 * n1 + 0.42 * n2 + grain * 0.4 * n3
    t = np.clip((t - 0.5) * 2.1 + 0.5, 0, 1)
    rgb = ramp(t, [(0, dk), (0.5, md), (1, lt)])
    if stripe:
        warp = (n1 - 0.5) * 1.2
        v = np.sin((c['Z'] * 2 + c['X'] * 0.6 + warp) * stripe_freq * np.pi)
        m = smoothstep(0.35, 0.85, v) * stripe_str
        rgb = rgb * (1 - m[..., None]) + hexc(stripe)[None, None, :] * m[..., None]
    if belly:
        m = smoothstep(0.25, 0.05, c['Y']) * (1 - 0.3 * n1)
        rgb = rgb * (1 - m[..., None]) + hexc(belly)[None, None, :] * m[..., None]
    return rgb, np.ones((h, w)), np.zeros((h, w)) + 0.04 * n3


def m_feather(c, cols, rows=None):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    rh = rows or max(3.0, h / 5.0)
    sw = max(3.0, w / 3.0)
    yy_i, xx_i = np.mgrid[0:h, 0:w]
    row = np.floor(yy_i / rh)
    xo = ((xx_i + (row % 2) * sw / 2) % sw) / sw * 2 - 1
    yy = (yy_i % rh) / rh
    tip = 0.62 + 0.38 * np.sqrt(np.clip(1 - xo * xo, 0, 1))
    shadow = smoothstep(tip - 0.35, tip, yy)
    rim = smoothstep(tip - 0.06, tip - 0.01, yy) * (1 - smoothstep(tip - 0.01, tip + 0.05, yy))
    cell = hash_cells(np.floor((xx_i + (row % 2) * sw / 2) / sw), row, s)
    nz = fbm(h, w, 2, 2, s + 3, 3)
    barb = value_noise(h, w, h + 4, 0.9, s + 5)
    t = np.clip(0.35 + 0.45 * cell + 0.3 * (nz - 0.5) + 0.25 * (barb - 0.5), 0, 1)
    rgb = ramp(t, [(0, dk), (0.5, md), (1, lt)])
    rachis = np.exp(-(xo / 0.12) ** 2) * (1 - yy) * 0.28
    rgb = rgb * (1 - 0.45 * shadow[..., None]) * (1 - rachis[..., None]) + rim[..., None] * 0.14
    return rgb, np.ones((h, w)), 0.1 * (1 - shadow)


def m_scale(c, cols, cell=5.0, spec=0.5):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    sy = cell * 0.866
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    r0 = np.round(yy / sy)
    best = np.full((h, w), 1e9)
    bix = np.zeros((h, w))
    biy = np.zeros((h, w))
    for dr in (-1, 0, 1):
        r = r0 + dr
        off = (r % 2) * cell / 2
        cx = np.round((xx - off) / cell) * cell + off
        cy = r * sy
        d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 1.15) ** 2)
        m = d < best
        best = np.where(m, d, best)
        bix = np.where(m, np.round((cx - off) / cell), bix)
        biy = np.where(m, r, biy)
    d = np.clip(best / (cell * 0.58), 0, 1.2)
    var = hash_cells(bix, biy, s)
    nz = fbm(h, w, 3, 3, s + 9, 3)
    t = np.clip(0.30 + 0.35 * var + 0.35 * (nz - 0.5) + 0.35 * np.clip(1 - d, 0, 1) ** 1.4, 0, 1)
    rgb = ramp(t, [(0, dk), (0.5, md), (1, lt)])
    rim = smoothstep(0.62, 1.0, d)
    rgb = rgb * (1 - 0.65 * rim[..., None])
    sp = (np.clip(1 - d * 1.6, 0, 1) ** 3) * spec
    return rgb, np.ones((h, w)), sp


def m_ecto(c, cols, a_top=0.8, a_bot=0.35):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    n = fbm(h, w, h / 2 + 2, w / 2 + 2, s, 4)
    wisp = fbm(h, w, h + 6, 2.0, s + 5, 3)
    t = np.clip(0.55 * n + 0.45 * wisp, 0, 1)
    t = np.clip((t - 0.5) * 1.8 + 0.5, 0, 1)
    core = smoothstep(0.1, 0.9, c['Y'])
    rgb = ramp(np.clip(0.25 + 0.55 * t + 0.25 * core, 0, 1), [(0, dk), (0.5, md), (1, lt)])
    alpha = a_bot + (a_top - a_bot) * c['Y']
    alpha = np.clip(alpha * (0.78 + 0.45 * t), 0.12, 0.96)
    return rgb, alpha, 0.2 * t


def m_slime(c, cols, a=0.72, bubbles=True):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    n = fbm(h, w, h / 2 + 2, w / 2 + 2, s, 4)
    rgb = ramp(np.clip(0.3 + 0.6 * n, 0, 1), [(0, dk), (0.5, md), (1, lt)])
    sp = np.zeros((h, w))
    if bubbles:
        r = np.random.default_rng(s + 77)
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        for _ in range(max(1, (h * w) // 70)):
            cx, cy, rad = r.random() * w, r.random() * h, 0.8 + r.random() * 1.6
            d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rad
            ring = np.exp(-((d - 0.85) / 0.22) ** 2)
            hi = np.exp(-(((xx - cx + rad * 0.35) ** 2 + (yy - cy + rad * 0.35) ** 2) / (rad * 0.28) ** 2))
            rgb = rgb * (1 - 0.35 * ring[..., None])
            sp += 0.9 * hi
    alpha = np.clip(a + 0.2 * (n - 0.5) + 0.12 * c['Y'], 0.3, 0.95)
    return rgb, alpha, np.clip(sp, 0, 1)


def m_stone(c, cols, moss='#5d7a3a', crack=True, rust=None):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    n = fbm(h, w, max(h / 3, 2), max(w / 3, 2), s, 5)
    pit = value_noise(h, w, 1, 1, s + 3)
    t = np.clip(0.55 * n + 0.2 * pit + 0.15, 0, 1)
    rgb = ramp(t, [(0, dk), (0.5, md), (1, lt)])
    if crack:
        cr = fbm(h, w, max(h / 3, 2), max(w / 3, 2), s + 40, 3)
        line = np.exp(-((cr - 0.5) / 0.028) ** 2)
        rgb = rgb * (1 - 0.6 * line[..., None])
    if moss:
        mm = smoothstep(0.62, 0.78, fbm(h, w, max(h / 3, 2), max(w / 3, 2), s + 90, 4)) * smoothstep(0.1, 0.9, 1 - c['Y'] * 0.6)
        rgb = rgb * (1 - 0.8 * mm[..., None]) + hexc(moss) * (0.8 * mm[..., None]) * (0.7 + 0.5 * pit[..., None])
    if rust:
        rr = smoothstep(0.58, 0.75, fbm(h, w, 3, 3, s + 120, 4))
        rgb = rgb * (1 - 0.55 * rr[..., None]) + hexc(rust) * (0.55 * rr[..., None])
    return rgb, np.ones((h, w)), 0.08 * (1 - n)


def m_skin(c, cols, speckle='#7a2f55', sheen=0.35):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    n = fbm(h, w, max(h / 2, 2), max(w / 2, 2), s, 4)
    rgb = ramp(np.clip(0.35 + 0.5 * n + 0.2 * c['Y'], 0, 1), [(0, dk), (0.5, md), (1, lt)])
    sp = value_noise(h, w, 1, 1, s + 8)
    dots = smoothstep(0.86, 0.95, sp)
    rgb = rgb * (1 - 0.5 * dots[..., None]) + hexc(speckle) * 0.5 * dots[..., None]
    s2 = np.clip(smoothstep(0.55, 0.9, n) * sheen, 0, 1)
    return rgb, np.ones((h, w)), s2


def m_creeper(c, cols):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    a = value_noise(h, w, 3, 3, s)
    b = fbm(h, w, 2, 2, s + 17, 3)
    t = np.clip(0.6 * a + 0.4 * b, 0, 1)
    t = smoothstep(0.25, 0.75, t)
    rgb = ramp(t, [(0, dk), (0.5, md), (1, lt)])
    fine = value_noise(h, w, 1, 1, s + 5)
    rgb = rgb * (0.9 + 0.2 * fine[..., None])
    return rgb, np.ones((h, w)), 0.06 * fine


def m_bee(c, yellow='#f2b705', dark='#241a12', bands=3):
    h, w, s = c['h'], c['w'], c['seed']
    n = fbm(h, w, 3, 3, s, 3)
    fz = value_noise(h, w, 2, 1, s + 4)
    zz = c['Z'] * bands * 2 * np.pi + (n - 0.5) * 1.4
    band = smoothstep(-0.15, 0.2, np.sin(zz) + (fz - 0.5) * 0.7)
    y_ = ramp(np.clip(0.4 + 0.55 * fz + 0.2 * (n - 0.5), 0, 1), [(0, '#a87800'), (0.5, yellow), (1, '#ffe38a')])
    d_ = ramp(np.clip(0.2 + 0.7 * fz, 0, 1), [(0, '#0a0705'), (0.5, dark), (1, '#4a3828')])
    rgb = y_ * band[..., None] + d_ * (1 - band[..., None])
    return rgb, np.ones((h, w)), 0.06 * fz


def m_membrane(c, cols, a=0.92):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    n = fbm(h, w, 4, 4, s, 3)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    ang = (xx / max(w, 1)) * 5 + (n - 0.5) * 0.8
    vein = np.exp(-((np.sin(ang * np.pi * 2 * 0.9 + yy * 0.05)) / 0.16) ** 2) * (0.4 + 0.6 * (1 - yy / max(h, 1)))
    t = np.clip(0.35 + 0.5 * n - 0.35 * vein, 0, 1)
    rgb = ramp(t, [(0, dk), (0.5, md), (1, lt)])
    return rgb, np.full((h, w), a) - 0.08 * vein, 0.12 * n


def m_glow(c, cols, a=0.88):
    h, w, s = c['h'], c['w'], c['seed']
    dk, md, lt = [hexc(x) for x in cols]
    n = fbm(h, w, 3, 3, s, 4)
    sp = smoothstep(0.82, 0.95, value_noise(h, w, 1, 1, s + 2))
    rgb = ramp(np.clip(0.35 + 0.5 * n + 0.25 * c['Y'], 0, 1), [(0, dk), (0.5, md), (1, lt)])
    rgb = rgb + 0.35 * sp[..., None]
    return rgb, np.full((h, w), a) * (0.88 + 0.12 * n), 0.4 * sp + 0.1 * n


def m_flat(c, color, noise=0.12):
    h, w, s = c['h'], c['w'], c['seed']
    n = fbm(h, w, 2, 2, s, 3)
    rgb = np.broadcast_to(hexc(color), (h, w, 3)) * (1 - noise + noise * 2 * n[..., None])
    return rgb, np.ones((h, w)), 0.1 * n


MATERIALS = {
    'fur': m_fur, 'feather': m_feather, 'scale': m_scale, 'ecto': m_ecto, 'slime': m_slime,
    'stone': m_stone, 'skin': m_skin, 'creeper': m_creeper, 'bee': m_bee, 'membrane': m_membrane,
    'glow': m_glow, 'flat': m_flat,
}
