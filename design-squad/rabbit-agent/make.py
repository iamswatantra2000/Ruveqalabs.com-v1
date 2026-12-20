"""Round 3: a soft 3D rabbit holding the root-cause sphere, on a see-through background.

Sculpted from smoothly blended shapes and lit by ray marching, so no 3D program is needed:
    cd backend && uv run --no-sync python ../design-squad/rabbit-agent/make.py still
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
F = np.float32
FUR, INNER, EYE, NOSE, BALL, MOUTH = range(6)


def v(*x):
    return np.array(x, F)


def length(p):
    return np.sqrt((p * p).sum(-1))


def ellipsoid(p, c, r):
    q = p - v(*c)
    k0, k1 = length(q / v(*r)), length(q / v(*[x * x for x in r]))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def soft(x, k=0.03):
    """A mirror without a crease down the middle."""
    return np.sqrt(x * x + k * k) - k


def capsule(p, a, b, r):
    a, b = v(*a), v(*b)
    pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return length(pa - h[:, None] * ba) - r


def blend(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def turn(p, c, deg, axis=2):
    """Turn the space around point c."""
    a = np.radians(deg)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    q = p - v(*c)
    out = q.copy()
    out[:, i] = np.cos(a) * q[:, i] + np.sin(a) * q[:, j]
    out[:, j] = -np.sin(a) * q[:, i] + np.cos(a) * q[:, j]
    return out + v(*c)


def pose(t):
    """t runs 0 to 1 and loops."""
    w = 2 * np.pi * t
    bump = lambda at, wide: np.exp(-(((t - at + 0.5) % 1 - 0.5) / wide) ** 2)
    return {
        "tilt": 4.5 * np.sin(w), "nod": 2.0 * np.sin(w + 1), "breathe": 0.012 * np.sin(2 * w),
        "left": 7 * bump(0.30, 0.035) - 5 * bump(0.37, 0.035) + 2 * np.sin(w), "right": -8 * bump(0.62, 0.035) + 5 * bump(0.69, 0.035) + 2 * np.sin(w + 2),
        "shut": max(bump(0.18, 0.022), bump(0.80, 0.022)), "ball": 0.018 * np.sin(2 * w + 1),
    }


def ear(h, side, deg, fold):
    """An ear as a flattened capsule; `fold` bends its tip outwards."""
    q = turn(h, (side * 0.23, 0.50, -0.03), deg)
    q = q.copy()
    up = np.clip(q[:, 1] - 0.92, 0, None)
    q[:, 0] -= side * fold * up * up
    q[:, 1] += abs(fold) * 0.28 * up * up
    outer = ellipsoid(q, (side * 0.26, 0.93, -0.04), (0.175, 0.50, 0.11))
    dent = (length((q - v(side * 0.26, 0.91, 0.085)) / v(0.092, 0.35, 0.075)) - 1) * 0.075
    return outer, dent


def scene(p, s, parts=False):
    p = p.copy()
    h = turn(turn(p, (0, -0.25, 0), s["tilt"]), (0, -0.25, 0), s["nod"], 0)
    side = h.copy()
    side[:, 0] = soft(h[:, 0])
    fur = ellipsoid(h, (0, 0.12, 0), (0.60, 0.515, 0.50))
    fur = blend(fur, ellipsoid(side, (0.27, -0.06, 0.20), (0.29, 0.24, 0.27)), 0.16)
    fur = blend(fur, ellipsoid(side, (0.072, -0.035, 0.475), (0.105, 0.085, 0.09)), 0.07)
    inner = None
    for sd, deg, fold in ((-1, 9 + s["left"], 0.15), (1, -19 + s["right"], 0.85)):
        outer, dent = ear(h, sd, deg, fold)
        carved = -blend(-outer, dent, 0.05)
        fur = blend(fur, carved, 0.07)
        inner = dent if inner is None else np.minimum(inner, dent)
    b = p - v(0, s["breathe"], 0)
    sb = b.copy()
    sb[:, 0] = soft(b[:, 0], 0.05)
    body = ellipsoid(b, (0, -0.76, -0.03), (0.43, 0.42, 0.37))
    body = blend(body, ellipsoid(sb, (0.235, -1.06, 0.20), (0.165, 0.105, 0.235)), 0.07)
    body = blend(body, capsule(sb, (0.31, -0.55, 0.12), (0.185, -0.69, 0.39), 0.092), 0.06)
    if not s.get("head"):
        fur = blend(fur, body, 0.06)
    eye = ellipsoid(side, (0.215, 0.105, 0.415), (0.098, 0.132 * (1 - 0.88 * s["shut"]), 0.085))
    nose = ellipsoid(h, (0, 0.045, 0.555), (0.052, 0.036, 0.034))
    ball = length(p - v(0, -0.655 + s["ball"], 0.475)) - 0.165
    if s.get("head"):
        ball = np.full_like(ball, 9)
    d = np.minimum(np.minimum(fur, eye), np.minimum(nose, ball))
    if not parts:
        return d
    mat = np.argmin(np.stack([fur, np.full_like(fur, 9), eye, nose, ball]), 0)
    mat[(mat == FUR) & (inner < 0.022)] = INNER
    # The mouth is drawn on: two small curves under the nose.
    x, y = np.abs(h[:, 0]), h[:, 1]
    curve = np.abs(np.hypot(x - 0.047, y + 0.048) - 0.047) < 0.0085
    stem = (x < 0.0085) & (y < 0.02) & (y > -0.052)
    mat[(mat == FUR) & (h[:, 2] > 0.4) & ((curve & (y < -0.048)) | stem)] = MOUTH
    cheek = np.exp(-(((side[:, 0] - 0.385) / 0.085) ** 2 + ((h[:, 1] + 0.065) / 0.058) ** 2)) * (h[:, 2] > 0.1)
    return d, mat, cheek, h


def march(o, r, s, far, steps):
    t = np.zeros(len(o), F)
    live = np.arange(len(o))
    hit = np.zeros(len(o), bool)
    for _ in range(steps):
        d = scene(o[live] + r[live] * t[live, None], s)
        t[live] += d * 0.82
        done = d < 0.0012
        hit[live[done]] = True
        live = live[~done & (t[live] < far)]
        if not len(live):
            break
    return t, hit


def norm(x):
    return x / np.maximum(length(x), 1e-6)[:, None]


def srgb(hexa):
    c = np.array([int(hexa[i : i + 2], 16) / 255 for i in (1, 3, 5)], F)
    return c**2.2


WHOLE, HEAD = (0.0, 0.07, 1.42), (0.03, 0.56, 1.02)


def render(size, t=0.0, smooth=2, view=WHOLE, coat="#f4f7ff", ears="#9db9ff"):
    s = pose(t)
    s["head"] = view == HEAD
    n = size * smooth
    cx, cy, half = view
    g = (np.arange(n, dtype=F) + 0.5) / n * 2 - 1
    X, Y = np.meshgrid(g, -g)
    spot = np.stack([X.ravel() * half + cx, Y.ravel() * half + cy, np.zeros(n * n, F)], 1).astype(F)
    eye = v(0, 0.25, 7.5)
    r = norm(spot - eye)
    o = eye + r * 5.6
    dist, hit = march(o, r, s, 3.4, 90)
    idx = np.where(hit)[0]
    p, r = o[idx] + r[idx] * dist[idx, None], r[idx]
    e = 0.0015
    k = [v(1, -1, -1), v(-1, -1, 1), v(-1, 1, -1), v(1, 1, 1)]
    nrm = norm(sum(q * scene(p + q * e, s)[:, None] for q in k))
    _, mat, cheek, h = scene(p, s, True)

    base = np.broadcast_to(srgb(coat), p.shape).copy()
    base[mat == INNER] = srgb(ears)
    base[mat == EYE] = srgb("#0a1433")
    low_eye = np.clip((0.10 - h[:, 1]) / 0.12, 0, 1)[:, None]
    base[mat == EYE] = (base * (1 - low_eye) + srgb("#2f52b8") * low_eye)[mat == EYE]
    base[mat == NOSE] = srgb("#3667da")
    base[mat == MOUTH] = srgb("#41508a")
    fur = mat == FUR
    base[fur] = base[fur] * (1 - 0.55 * cheek[fur, None]) + srgb("#ff9fb6") * 0.55 * cheek[fur, None]
    mix = np.clip(0.5 - (nrm[:, 0] * -0.5 + nrm[:, 1] * 0.6) * 0.6, 0, 1)[:, None]
    ball = mat == BALL
    base[ball] = (srgb("#4b81fb") * (1 - mix) + srgb("#7a45f0") * mix)[ball]

    key = norm(v(-0.55, 0.85, 0.95)[None])[0]
    dif = nrm @ key
    shade = np.ones(len(p), F)
    q = p + nrm * 0.02
    tt = np.full(len(p), 0.03, F)
    for _ in range(26):
        d = scene(q + key * tt[:, None], s)
        shade = np.minimum(shade, np.clip(0.5 + 7 * d / tt, 0, 1))
        tt += np.clip(d, 0.02, 0.16)
    shade = shade * shade * (3 - 2 * shade)
    ao = np.zeros(len(p), F)
    for i, a in enumerate((0.03, 0.08, 0.16, 0.28)):
        ao += (a - scene(p + nrm * a, s)) * 0.75**i
    ao = np.clip(1 - 1.5 * ao, 0.25, 1)
    wrap = np.clip((dif + 0.35) / 1.35, 0, 1)
    sky = 0.5 + 0.5 * nrm[:, 1]
    rim = np.clip(1 + (r * nrm).sum(1), 0, 1) ** 3
    light = wrap[:, None] * (0.35 + 0.65 * shade[:, None]) * v(1.0, 0.965, 0.92) * 0.70
    light = light + (sky * ao)[:, None] * v(0.19, 0.25, 0.42) + ((1 - sky) * ao)[:, None] * v(0.14, 0.17, 0.42)
    col = base * light
    col = col * (1 - np.where(fur, 0.75, 0.2)[:, None] * rim[:, None]) + (rim * ao)[:, None] * v(0.06, 0.14, 0.50) * 0.6
    glow = np.exp(-((length(p - v(0, -0.655, 0.475)) - 0.165) / 0.085))
    col += (glow * (fur & (not s["head"])))[:, None] * srgb("#5b6cff") * 0.42
    half_way = norm(key - r)
    spec = np.clip((nrm * half_way).sum(1), 0, 1)
    shiny = np.isin(mat, (EYE, NOSE, BALL))
    col += np.where(shiny, (spec**90 * 1.0 + spec**14 * 0.10) * np.where(mat == EYE, 0.05, 1), spec**22 * 0.05)[:, None]
    # A second, softer window in the eyes and the ball keeps them alive.
    low = norm(norm(v(0.5, -0.45, 1.0)[None]) - r)
    col += (np.where(shiny, np.clip((nrm * low).sum(1), 0, 1) ** 60 * 0.28, 0))[:, None] * v(0.6, 0.75, 1)
    for ex, ey, er, power in ((0.212, 0.150, 0.034, 1.0), (0.276, 0.056, 0.017, 0.75)):
        x = np.where(h[:, 0] < 0, 0.502 + h[:, 0], h[:, 0] - 0.018)  # both lights sit on the same side of each eye
        dot = np.clip((er - np.hypot(x - ex, h[:, 1] - ey)) / 0.006, 0, 1) * (mat == EYE) * power * (1 - s["shut"])
        col = col * (1 - dot[:, None]) + dot[:, None] * 1.6
    col = np.clip(col, 0, None)
    col = np.clip(col * (2.51 * col + 0.6) / (col * (2.2 * col + 0.75) + 0.14) * 0.98, 0, 1) ** (1 / 2.2)

    img = np.zeros((n * n, 4), F)
    img[idx, :3], img[idx, 3] = col, 1
    img = img.reshape(size, smooth, size, smooth, 4).sum((1, 3))
    a = img[..., 3:]
    img[..., :3] /= np.maximum(a, 1)
    img[..., 3:] = a / smooth**2
    return Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGBA")


FRAMES, SIZE = 48, 320


def frame(i):
    return render(SIZE, i / FRAMES)


if __name__ == "__main__":
    out = HERE / "v3"
    out.mkdir(exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "still"
    if what == "still":
        render(640).save(out / "rabbit.png")
        render(512, view=HEAD).save(out / "rabbit-head.png")
        render(256, view=HEAD, coat="#5f8dff", ears="#c9d9ff").save(out / "rabbit-head-blue.png")
    else:
        with ProcessPoolExecutor(4) as pool:
            frames = list(pool.map(frame, range(FRAMES)))
        frames[0].save(out / "rabbit-animated.webp", save_all=True, append_images=frames[1:], duration=100, loop=0, quality=88, method=4, disposal=2)
