"""Armor durability crack overlays: armor_crack_1.png .. armor_crack_9.png (64x64, RGBA).

The overlay is drawn by the client on a BipedEntityModel with the vanilla 64x32 box-UV layout
(head 0,0 8x8x8; body 16,16 8x12x4; arm 40,16 4x12x4; leg 0,16 4x12x4), so cracks are painted
inside exactly those face rectangles.  Cracks, dents, scratches and chipped edges accumulate
cumulatively from stage 1 (hairline) to stage 9 (badly battered).
"""
import os
import numpy as np
from tp_common import *
from gen_pets import face_rects

SSC = 8
PARTS = {'head': (0, 0, 8, 8, 8), 'body': (16, 16, 8, 12, 4), 'arm': (40, 16, 4, 12, 4), 'leg': (0, 16, 4, 12, 4)}
LD = np.array([-0.707, -0.707])  # direction towards the light (top-left)


def comp(rgb, a, srgb, sa):
    oa = sa + a * (1 - sa)
    orgb = (srgb * sa[..., None] + rgb * (a * (1 - sa))[..., None]) / np.maximum(oa, 1e-6)[..., None]
    return orgb, oa


def walk(rng, start, length, ang0, jitter=0.55, step=0.9):
    pts = [np.array(start, float)]
    ang = ang0
    n = max(2, int(length / step))
    for _ in range(n):
        ang += rng.normal(0, jitter)
        pts.append(pts[-1] + step * np.array([np.cos(ang), np.sin(ang)]))
    return pts


def make_elements(rng, w, h):
    area = w * h
    els = []
    n_cr = max(1, int(round(area / 50)))
    for i in range(n_cr):
        birth = 1 + int((i + rng.random()) * 8.0 / n_cr)
        if rng.random() < 0.55:
            side = rng.integers(4)
            if side == 0:
                s = (rng.random() * w, 0.2)
            elif side == 1:
                s = (rng.random() * w, h - 0.2)
            elif side == 2:
                s = (0.2, rng.random() * h)
            else:
                s = (w - 0.2, rng.random() * h)
            ctr = np.array([w / 2, h / 2])
            ang0 = np.arctan2(ctr[1] - s[1], ctr[0] - s[0]) + rng.normal(0, 0.5)
        else:
            s = (rng.random() * w, rng.random() * h)
            ang0 = rng.random() * 2 * np.pi
        L = rng.uniform(5, 12) * min(1.5, max(w, h) / 8.0)
        main = walk(rng, s, L, ang0)
        branches = []
        for bi in range(2, len(main) - 1):
            if rng.random() < 0.22:
                a = ang0 + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1)
                branches.append((bi / (len(main) - 1), walk(rng, main[bi], rng.uniform(2.5, 5.5), a, 0.45)))
        els.append(('crack', birth, main, branches))
    n_d = max(1, int(round(area / 85)))
    for i in range(n_d):
        els.append(('dent', 2 + int((i + rng.random()) * 8.0 / n_d), (rng.random() * w, rng.random() * h), rng.uniform(1.2, 2.8)))
    n_s = max(2, int(round(area / 38)))
    for i in range(n_s):
        a = rng.random() * 2 * np.pi
        p = np.array([rng.random() * w, rng.random() * h])
        L = rng.uniform(4, 11)
        els.append(('scratch', 1 + int((i + rng.random()) * 8.0 / n_s), p, p + L * np.array([np.cos(a), np.sin(a)]), rng.normal(0, 0.12)))
    n_c = max(1, int(round(2 * (w + h) / 15)))
    for i in range(n_c):
        side = rng.integers(4)
        if side == 0:
            c = (rng.random() * w, 0.0)
        elif side == 1:
            c = (rng.random() * w, h)
        elif side == 2:
            c = (0.0, rng.random() * h)
        else:
            c = (w, rng.random() * h)
        els.append(('chip', 3 + int((i + rng.random()) * 7.0 / n_c), c, rng.uniform(1.1, 2.3), rng.random() * 6.28))
    return els


def seg_dist(xs, ys, segs):
    dmin = np.full(xs.shape, 1e9)
    wf = np.ones(xs.shape)
    for p, q, w_ in segs:
        pq = q - p
        L2 = float(pq @ pq) + 1e-9
        t = np.clip(((xs - p[0]) * pq[0] + (ys - p[1]) * pq[1]) / L2, 0, 1)
        d = np.sqrt((xs - (p[0] + t * pq[0])) ** 2 + (ys - (p[1] + t * pq[1])) ** 2)
        m = d < dmin
        dmin = np.where(m, d, dmin)
        wf = np.where(m, w_, wf)
    return dmin, wf


def polyline_segs(pts, frac, w0=1.0, w1=0.45):
    n = len(pts) - 1
    shown = int(np.ceil(np.clip(frac, 0, 1) * n))
    segs = []
    for i in range(shown):
        t = i / max(n - 1, 1)
        segs.append((pts[i], pts[i + 1], w0 + (w1 - w0) * t))
    return segs


def render_rect(els, w, h, stage):
    S = SSC
    xs = (np.arange(w * S) + 0.5) / S
    ys = (np.arange(h * S) + 0.5) / S
    X, Y = np.meshgrid(xs, ys)
    rgb = np.zeros(X.shape + (3,))
    a = np.zeros(X.shape)
    crack_segs = []
    hl_segs = []
    for el in els:
        kind, birth = el[0], el[1]
        if birth > stage:
            continue
        g = np.clip((stage - birth + 1) / 5.0, 0, 1)
        if kind == 'crack':
            crack_segs += polyline_segs(el[2], g)
            for at, br in el[3]:
                crack_segs += polyline_segs(br, (g - at) / max(1 - at, 1e-3), 0.7, 0.3)
    if crack_segs:
        d, wf = seg_dist(X, Y, crack_segs)
        halo = np.exp(-(d / (1.3 * wf)) ** 2) * 0.22
        rgb, a = comp(rgb, a, np.broadcast_to(hexc('#1a1412'), rgb.shape), halo)
        core = np.exp(-(d / (0.33 * wf)) ** 2)
        shifted = [(p + 0.7, q + 0.7, ww) for p, q, ww in crack_segs]
        d2, wf2 = seg_dist(X, Y, shifted)
        lip = np.exp(-(d2 / (0.30 * wf2)) ** 2) * (1 - core) * 0.55
        rgb, a = comp(rgb, a, np.broadcast_to(hexc('#d4dadf'), rgb.shape), lip)
        rgb, a = comp(rgb, a, np.broadcast_to(hexc('#080707'), rgb.shape), core * 0.94)
    for el in els:
        kind, birth = el[0], el[1]
        if birth > stage:
            continue
        g = np.clip((stage - birth + 1) / 4.0, 0, 1)
        if kind == 'dent':
            (cx, cy), r = el[2], el[3] * (0.6 + 0.4 * g)
            dx, dy = (X - cx) / r, (Y - cy) / r
            q = np.sqrt(dx * dx + dy * dy)
            inside = smoothstep(1.08, 0.88, q)
            pdot = (dx * LD[0] + dy * LD[1]) / (q + 1e-6)
            s = -q * pdot
            dark = np.clip(-s, 0, 1) * 0.60 * inside * g + (1 - q).clip(0, 1) * 0.16 * inside * g
            bright = np.clip(s, 0, 1) * 0.34 * inside * g
            ring = np.exp(-((q - 0.95) / 0.10) ** 2) * 0.22 * g
            rgb, a = comp(rgb, a, np.broadcast_to(hexc('#0c0b0b'), rgb.shape), np.clip(dark + ring * 0.5, 0, 1))
            rgb, a = comp(rgb, a, np.broadcast_to(hexc('#d2d9de'), rgb.shape), bright)
        elif kind == 'scratch':
            p, qv, bend = el[2], el[3], el[4]
            mid = (p + qv) / 2 + np.array([-(qv - p)[1], (qv - p)[0]]) * bend
            segs = [(p, mid, 1.0), (mid, qv, 1.0)]
            seg_len = np.hypot(*(qv - p))
            frac = g
            if frac < 1:
                endp = p + (qv - p) * frac
                segs = [(p, p + (endp - p) / 2, 1.0), (p + (endp - p) / 2, endp, 1.0)]
            d, _ = seg_dist(X, Y, segs)
            core = np.exp(-(d / 0.30) ** 2) * 0.50
            segs2 = [(s0 + 0.45, s1 + 0.45, ww) for s0, s1, ww in segs]
            d2, _ = seg_dist(X, Y, segs2)
            sh = np.exp(-(d2 / 0.28) ** 2) * 0.32
            rgb, a = comp(rgb, a, np.broadcast_to(hexc('#0c0b0b'), rgb.shape), sh)
            rgb, a = comp(rgb, a, np.broadcast_to(hexc('#dfe4e8'), rgb.shape), core)
        elif kind == 'chip':
            (cx, cy), r, ph = el[2], el[3] * (0.55 + 0.45 * g), el[4]
            dx, dy = X - cx, Y - cy
            ang = np.arctan2(dy, dx)
            rw = r * (1 + 0.28 * np.sin(ang * 3 + ph) + 0.15 * np.sin(ang * 7 + ph * 2))
            q = np.sqrt(dx * dx + dy * dy) / rw
            body = smoothstep(0.95, 0.78, q) * 0.85
            toward_dark = (dx * LD[0] + dy * LD[1]) / (np.sqrt(dx * dx + dy * dy) + 1e-6)
            rim = np.exp(-((q - 0.96) / 0.10) ** 2) * np.clip(-toward_dark, 0, 1) * 0.55
            rgb, a = comp(rgb, a, np.broadcast_to(hexc('#0a0908'), rgb.shape), body)
            rgb, a = comp(rgb, a, np.broadcast_to(hexc('#cfd6db'), rgb.shape), rim)
    return downsample_rgba(rgb, a, S)


def generate(root):
    out_dir = os.path.join(root, 'armor')
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(1337)
    elements = {}
    for pname, (u, v, w, h, d) in PARTS.items():
        for fname, (fx, fy, fw, fh) in face_rects(u, v, w, h, d).items():
            elements[(pname, fname)] = make_elements(rng, fw, fh)
    for stage in range(1, 10):
        rgb = np.full((64, 64, 3), 0.10)
        alpha = np.zeros((64, 64))
        painted = np.zeros((64, 64), bool)
        for pname, (u, v, w, h, d) in PARTS.items():
            for fname, (fx, fy, fw, fh) in face_rects(u, v, w, h, d).items():
                r, a = render_rect(elements[(pname, fname)], fw, fh, stage)
                r = np.where(a[..., None] > 0, r, 0.10)
                rgb[fy:fy + fh, fx:fx + fw] = r
                alpha[fy:fy + fh, fx:fx + fw] = a * (0.62 + 0.38 * stage / 9.0)
                painted[fy:fy + fh, fx:fx + fw] = True
        rgb, _, _ = dilate_rgba(rgb, alpha, painted, 3)  # colour only; alpha stays untouched
        save_rgba(os.path.join(out_dir, 'armor_crack_%d.png' % stage), rgb, alpha)
