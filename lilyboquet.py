# Install pygame, "npm install pygame" in vs code before commiting
import math
import random
import numpy as np
import pygame

R_ = random.Random(5)
rnd = R_.random
rd = lambda x: int(math.floor(x + 0.5))


# ---------------------------------------------------------------- vector helpers
def norm(v):
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return (v[0] / l, v[1] / l, v[2] / l)

def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)

def mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)

def rv():
    return (rnd() - .5, rnd() - .5, rnd() - .5)


# ---------------------------------------------------------------- point cloud
pts = []  # (x, y, z, char, r, g, b)

def put(p, ch, c, j=0.06):
    k = 1 - j + rnd() * j * 2
    pts.append((p[0], p[1], p[2], ch, c[0] * k, c[1] * k, c[2] * k))

B = (0, -1.8, 0)
CT = (0, -0.2, 0)

def dome(phi, th, R):
    return (CT[0] + R * math.sin(phi) * math.cos(th),
            CT[1] + R * math.cos(phi),
            CT[2] + R * math.sin(phi) * math.sin(th))

def stem_pt(P, C, t):
    a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
    return (a * B[0] + b * C[0] + c * P[0], a * B[1] + b * C[1] + c * P[1], a * B[2] + b * C[2] + c * P[2])

def stem(P):
    C = (P[0] * 0.12, -0.9, P[2] * 0.12)
    for k in range(81):
        t = k / 80
        put(stem_pt(P, C, t), '|', mix((40, 120, 55), (100, 180, 80), t))

def lily(P, d, L):
    d = norm(d)
    u = norm(cross(d, (1, 0, 0) if abs(d[1]) > 0.9 else (0, 1, 0)))
    v = cross(d, u)
    for i in range(6):
        a = i * math.pi / 3 + 0.25
        outer = i % 2 == 0
        rad = tuple(u[j] * math.cos(a) + v[j] * math.sin(a) for j in range(3))
        N = 30
        Wd = (0.3 if outer else 0.26) * L / 0.6
        e0, e1 = (0.95, -0.4) if outer else (1.1, -0.05)
        pos = P
        for k in range(N + 1):
            t = k / N
            e = e0 + (e1 - e0) * t ** 0.9
            dr = norm(tuple(rad[j] * math.cos(e) + d[j] * math.sin(e) for j in range(3)))
            side = norm(cross(dr, rad))
            nrm = norm(cross(dr, side))
            w = Wd * math.sin(math.pi * t ** 0.65) * (1 - 0.2 * t)
            steps = max(1, rd(w * 26))
            for s in range(-steps, steps + 1):
                ss = s / steps
                ap = abs(ss)
                q = add(add(pos, side, ss * w), nrm, ss * ss * w * 0.5)
                col = mix(mix((255, 40, 130), (255, 95, 165), min(1, t * 1.5)), (255, 175, 210), t ** 2)
                col = mix(col, (255, 245, 248), ap ** 2.5 * 0.95)
                ch = 'O' if ap > 0.8 else ('0' if ap > 0.3 else '@')
                if t < 0.22:
                    col = mix((225, 235, 70), col, t / 0.22)
                    ch = '#'
                elif 0.25 < t < 0.6 and ap < 0.7 and rnd() < 0.14:
                    col = (130, 10, 65)
                    ch = '*'
                put(q, ch, col, 0.05)
            pos = add(pos, dr, L / N)
    for i in range(7):
        a = i * math.pi * 2 / 7
        rad = tuple(u[j] * math.cos(a) + v[j] * math.sin(a) for j in range(3))
        pist = i == 6
        ln = 0.8 if pist else 0.7
        sp = 0.04 if pist else 0.16
        for k in range(9):
            t = k / 8
            put(add(add(P, d, L * ln * t), rad, L * sp * t * t), '|', (240, 200, 220) if pist else (255, 240, 180))
        tip = add(add(P, d, L * ln), rad, L * sp)
        c1 = (230, 130, 180) if pist else (255, 140, 30)
        c2 = (230, 130, 180) if pist else (255, 110, 20)
        put(tip, '@', c1)
        put(add(tip, d, 0.03), '@', c2)

def bud(P, d, L):
    d = norm(d)
    u = norm(cross(d, (1, 0, 0) if abs(d[1]) > 0.9 else (0, 1, 0)))
    v = cross(d, u)
    for k in range(25):
        t = k / 24
        r = 0.17 * math.sin(math.pi * t ** 0.7) * L / 0.5
        n = max(1, rd(r * 70))
        c = add(P, d, L * t)
        for j in range(n):
            a = j * math.pi * 2 / n
            q = tuple(c[i] + u[i] * math.cos(a) * r + v[i] * math.sin(a) * r for i in range(3))
            put(q, '0', mix((200, 235, 90), (255, 200, 215), t ** 2))

def leaf(P, direction, ln, wid):
    d = norm(direction)
    pos = P
    n = rd(ln * 45)
    for k in range(n + 1):
        s = k / n
        w = wid * math.sin(math.pi * s ** 0.6)
        side = norm(cross(d, (0, 1, 0)))
        cnt = max(1, rd(w * 30))
        for m in range(-cnt, cnt + 1):
            vv = m / cnt
            q = add(add(pos, side, vv * w), (0, 1, 0), -abs(vv) * w * 0.35)
            if m == 0:
                put(q, '|', (140, 210, 100))
            else:
                put(q, '%', mix((25, 110, 45), (60, 160, 70), s * 0.6))
        d = norm(add(d, (0, -1, 0), 0.035))
        pos = add(pos, d, ln / n)

def disc(c, a1, b1, R, ca, cb):
    r = 0.012
    while r <= R:
        m = max(5, rd(r * 95))
        for j in range(m):
            an = j / m * 6.283
            x, y = math.cos(an) * r, math.sin(an) * r * 0.9
            q = tuple(c[i] + a1[i] * x + b1[i] * y for i in range(3))
            put(q, 'O', mix(ca, cb, r / R), 0.06)
        r += 0.013

def euc(P, direction, ln):
    d = norm(direction)
    side = norm(cross(d, (0, 1, 0.2)))
    n = rd(ln * 40)
    for k in range(n + 1):
        t = k / n
        q = add(add(P, d, ln * t), (0, -1, 0), 0.25 * t * t)
        put(q, '.', (120, 140, 110))
        if k % 5 == 2:
            for sg in (-1, 1):
                c = add(q, side, sg * 0.1)
                nn = norm((rnd() - .5, rnd() - .2, rnd() - .5))
                a1 = norm(cross(nn, (0.3, 1, 0.2)))
                b1 = cross(nn, a1)
                disc(c, a1, b1, 0.1 + 0.04 * (1 - t), (175, 220, 195), (105, 160, 135))

def statice(P):
    toward = norm((-P[0], -0.3, -P[2]))
    for k in range(13):
        put(add(P, toward, k * 0.04), '.', (80, 140, 70))
    for _ in range(3):
        c = add(P, rv(), 0.2)
        for _ in range(22):
            put(add(c, rv(), 0.16), '*', (210, 50, 140) if rnd() < 0.7 else (240, 120, 180), 0.1)

def sheet(a0, ln, hw, top, c1, c2, twist):
    NU = rd(70 * ln)
    for k in range(1, NU + 1):
        u = k / NU
        wv = hw * min(u / 0.45, (1 - u) / 0.55)
        cnt = max(1, rd(wv * 30))
        ang = a0 + twist * u
        rr = 0.1 + 1.8 * ln * u
        yy = -1.15 + top * u ** 1.6
        c = mix(c1, c2, u)
        for j in range(-cnt, cnt + 1):
            vv = j / cnt
            f = 0.85 + 0.15 * math.sin(vv * 4 + a0 * 2) + (0.1 if abs(vv) > 0.9 else 0)
            x = math.cos(ang) * rr - math.sin(ang) * vv * wv
            z = math.sin(ang) * rr + math.cos(ang) * vv * wv
            y = yy + 0.3 * vv * vv * wv + 0.03 * math.sin(vv * 8 + a0 * 3) * u
            ch = '/' if abs(vv) < 0.07 else ('#' if f > 1 else ('%' if f > 0.9 else '='))
            put((x, y, z), ch, (c[0] * f, c[1] * f, c[2] * f), 0.03)


def build_scene():
    # leaves (backdrop)
    for i in range(10):
        p = dome(0.9 + rnd() * 0.5, i * 0.63 + rnd() * 0.3, 0.9)
        o = norm((p[0], 0.1, p[2]))
        leaf(p, add(o, (0, 0.35, 0)), 0.95, 0.17)
    # lilies
    L = [(0, 0)] + [(0.8, 0.4 + k * math.pi / 2) for k in range(4)] + [(1.3, 2.2), (1.3, 5.3)]
    for i, (ph, th) in enumerate(L):
        p = dome(ph, th, 1.2)
        n = norm((p[0] - CT[0], p[1] - CT[1], p[2] - CT[2]))
        d = norm((0.12, 1, 0.1)) if i == 0 else norm(add(add(n, (0, 0.75, 0)), rv(), 0.15))
        stem(p)
        lily(p, d, 1.0)
    # buds
    for ph, th in [(0.45, 2.5), (1.0, 0.0), (1.0, 3.7), (1.35, 5.2)]:
        p = dome(ph, th, 1.35)
        d = add(norm((p[0] - CT[0], p[1] - CT[1], p[2] - CT[2])), (0, 0.3, 0))
        stem(p)
        bud(p, d, 0.8)
    # eucalyptus + statice filler
    for i in range(6):
        p = dome(0.8 + rnd() * 0.5, i * 1.05 + rnd() * 0.4, 1.15)
        o = norm((p[0], 0.1, p[2]))
        euc(p, add(add(o, (0, 0.5, 0)), (rnd() - .5, 0, rnd() - .5), 0.4), 0.85)
    for _ in range(18):
        statice(dome(0.3 + rnd() * 1.1, rnd() * 6.283, 1.3 + rnd() * 0.1))

    # wrapping paper sheets
    for i in range(7):
        sheet((i + 0.5) * math.pi * 2 / 7, 0.75, 0.6, 1.1, (170, 100, 105), (200, 130, 130), 0.2)
    for i in range(9):
        odd = i % 2
        sheet(i * math.pi * 2 / 9, 0.95 + 0.12 * (i % 3) / 2, 0.85, 1.7 + (i % 3) * 0.2,
              (224, 160, 160) if odd else (232, 178, 170),
              (242, 190, 186) if odd else (248, 208, 196), 0.22)

    # mesh skirt
    for a in range(260):
        ang = a / 260 * math.pi * 2
        hem = -1.95 - 0.06 * abs(math.sin(ang * 3.5))
        n = rd((-1.25 - hem) * 60)
        for m in range(n + 1):
            h = m / n
            y = -1.25 + (hem + 1.25) * h
            r = (0.26 + h * 0.5) * (1 + 0.08 * math.sin(ang * 7) * h)
            if math.cos(ang * 18) + math.cos(h * 26 + ang * 9) > 0.2:
                continue
            put((math.cos(ang) * r, y, math.sin(ang) * r), 'o',
                (215, 170, 190) if rnd() < 0.5 else (240, 190, 210), 0.06)

    # ribbon band + bow
    rc, rc2 = (255, 150, 200), (255, 200, 225)
    for y in (-1.28, -1.31, -1.34):
        for k in range(160):
            a = k / 160 * math.pi * 2
            put((math.cos(a) * 0.3, y, math.sin(a) * 0.3), '8', rc)
    rn = lambda y: 0.26 + max(0, -1.25 - y) / 0.7 * 0.5
    bz, by = 0.4, -1.31
    for s in (-1, 1):
        for sc in (1, 0.8, 0.6, 0.4):
            t = 0.0
            while t < 6.283:
                x = s * (0.34 + 0.28 * math.cos(t) * sc)
                y = by + 0.14 * math.sin(t) * sc + 0.04 * s * math.cos(t)
                put((x, y, bz + 0.03 + (1 - sc) * 0.03), '8' if sc == 1 else 'o', rc if sc == 1 else rc2)
                t += 0.09
        for k in range(14):
            y = -1.38 - k * 0.045
            x = s * (0.05 + k * 0.02) + math.sin(k * 0.5) * 0.03 * s
            for w in range(-2, 3):
                put((x + w * 0.014, y, rn(y) + 0.05), '8', rc if w % 2 else rc2)
    for _ in range(10):
        put(((rnd() - .5) * 0.08, by + (rnd() - .5) * 0.07, bz + 0.07), '@', (255, 120, 180))


# ---------------------------------------------------------------- app
def main(max_frames=None):
    print("Building bouquet...")
    build_scene()
    chars = sorted({p[3] for p in pts})
    cidx = {c: i for i, c in enumerate(chars)}
    arr = np.array([(p[0], p[1], p[2], cidx[p[3]], p[4], p[5], p[6]) for p in pts], dtype=np.float32)
    PX, PY, PZ = arr[:, 0], arr[:, 1], arr[:, 2]
    CH = arr[:, 3].astype(np.int32)
    COL = arr[:, 4:7]
    print(len(pts), "points")

    sparks = []
    for _ in range(80):
        r, a = 2.1 + rnd() * 1.6, rnd() * 6.283
        sparks.append((math.cos(a) * r, (rnd() - 0.4) * 4, math.sin(a) * r, '.+*'[int(rnd() * 3)], rnd() * 6.28))

    pygame.init()
    screen = pygame.display.set_mode((1000, 820), pygame.RESIZABLE)
    pygame.display.set_caption("ASCII Lily Bouquet")
    clock = pygame.time.Clock()

    state = {"size": None, "font": None, "cache": {}}
    BG = (12, 16, 32)
    cam = 8.0
    tilt = 0.42
    theta, vel = 0.0, 0.01
    paused, drag_x = False, None

    def layout(W, H):
        fs = int(max(9, min(16, min(W, H * 0.8) / 54)))
        f = pygame.font.SysFont("consolas,couriernew,courier,dejavusansmono,menlo,monospace", fs)
        cw, chh = f.size("M")
        state.update(size=(W, H), font=f, cache={}, cw=cw, chh=chh,
                     cols=W // cw, rows=H // chh, U=min(H / 5.5, W / 4.9))

    def glyph(ch, r, g, b):
        key = (ch, r, g, b)
        s = state["cache"].get(key)
        if s is None:
            s = state["font"].render(ch, True, (r, g, b))
            state["cache"][key] = s
        return s

    frames = 0
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.key == pygame.K_UP:
                    tilt = min(1.2, tilt + 0.05)
                elif e.key == pygame.K_DOWN:
                    tilt = max(0.0, tilt - 0.05)
                elif e.key == pygame.K_RIGHT:
                    vel += 0.003
                elif e.key == pygame.K_LEFT:
                    vel -= 0.003
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                drag_x = e.pos[0]
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                drag_x = None
            elif e.type == pygame.MOUSEMOTION and drag_x is not None:
                theta += (e.pos[0] - drag_x) * 0.01
                drag_x = e.pos[0]

        W, H = screen.get_size()
        if state["size"] != (W, H):
            layout(W, H)
        cw, chh, cols, rows, U = state["cw"], state["chh"], state["cols"], state["rows"], state["U"]
        if cols < 10 or rows < 10:
            clock.tick(30)
            continue
        if not paused and drag_x is None:
            theta += vel

        cs, sn = math.cos(theta), math.sin(theta)
        ct, st = math.cos(tilt), math.sin(tilt)
        X = PX * cs + PZ * sn
        Z = -PX * sn + PZ * cs
        Y = PY * ct - Z * st
        Z = PY * st + Z * ct
        p = cam / (cam - Z)
        sx = cols / 2 + X * p * U / cw
        sy = rows / 2 - (Y - 0.1) * p * U / chh
        c = np.floor(sx + 0.5).astype(np.int32)
        r = np.floor(sy + 0.5).astype(np.int32)
        idx = np.nonzero((c >= 0) & (c < cols) & (r >= 0) & (r < rows))[0]
        cell = r[idx] * cols + c[idx]
        order = np.lexsort((Z[idx], cell))
        cs_ = cell[order]
        last = np.ones(len(order), dtype=bool)
        last[:-1] = cs_[1:] != cs_[:-1]
        win = idx[order[last]]

        sh = np.clip(0.95 + Z[win] * 0.1, 0.78, 1.1)
        col = np.clip(COL[win] * sh[:, None], 0, 255).astype(np.int32)
        col = ((col >> 3) << 3).tolist()
        wc, wr, wch = c[win].tolist(), r[win].tolist(), CH[win].tolist()
        ox = (W - cols * cw) // 2

        screen.fill(BG)
        blit = screen.blit
        occupied = set()
        for i in range(len(wc)):
            cr = col[i]
            blit(glyph(chars[wch[i]], cr[0], cr[1], cr[2]), (ox + wc[i] * cw, wr[i] * chh))
            occupied.add((wc[i], wr[i]))

        t_ms = pygame.time.get_ticks()
        for i, (x, y, z, ch, ph) in enumerate(sparks):
            if math.sin(t_ms * 0.003 + ph) < 0.1:
                continue
            X_ = x * cs + z * sn
            Z_ = -x * sn + z * cs
            Y_ = y * ct - Z_ * st
            Z_ = y * st + Z_ * ct
            pp = cam / (cam - Z_)
            cc = rd(cols / 2 + X_ * pp * U / cw)
            rr_ = rd(rows / 2 - (Y_ - 0.1) * pp * U / chh)
            if 0 <= cc < cols and 0 <= rr_ < rows and (cc, rr_) not in occupied:
                clr = (152, 168, 232) if i % 3 else (255, 200, 232)
                blit(glyph(ch, *clr), (ox + cc * cw, rr_ * chh))

        pygame.display.flip()
        clock.tick(30)
        frames += 1
        if max_frames and frames >= max_frames:
            break
    pygame.quit()


if __name__ == "__main__":
    main()
