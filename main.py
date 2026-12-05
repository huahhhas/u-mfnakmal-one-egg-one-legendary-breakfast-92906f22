#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — procedural PNG entry.

Pure Python stdlib (zlib + struct). Draws a top-down breakfast plate scene:
a glossy sunny-side-up egg as hero on a cream plate, golden toast, tomato,
herbs and butter on a warm wooden table in morning light. Writes one image
to $MAKEFUN_OUTPUT_DIR/entry.png, exactly 1024x1024, under 1 MiB.
Deterministic: no randomness, no time, no network.
"""
import os
import struct
import zlib
import math

W = 1024
H = 1024


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else int(v)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = [bytearray(w * 3) for _ in range(h)]

    def set(self, x, y, r, g, b):
        if 0 <= x < self.w and 0 <= y < self.h:
            row = self.px[y]
            i = x * 3
            row[i] = clamp(r)
            row[i + 1] = clamp(g)
            row[i + 2] = clamp(b)

    def blend(self, x, y, r, g, b, a):
        """Blend colour (r,g,b) over pixel (x,y) with alpha a in 0..1."""
        if a <= 0:
            return
        if a >= 1:
            self.set(x, y, r, g, b)
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            row = self.px[y]
            i = x * 3
            row[i] = clamp(row[i] + (r - row[i]) * a)
            row[i + 1] = clamp(row[i + 1] + (g - row[i + 1]) * a)
            row[i + 2] = clamp(row[i + 2] + (b - row[i + 2]) * a)

    def get(self, x, y):
        row = self.px[y]
        i = x * 3
        return row[i], row[i + 1], row[i + 2]


# ---------------------------------------------------------------- shapes

def disc(c, cx, cy, r, color, alpha=1.0, soft=0.0):
    """Filled disc; soft>0 feathered edge in pixels."""
    x0 = max(0, int(cx - r - soft - 1))
    x1 = min(c.w - 1, int(cx + r + soft + 1))
    y0 = max(0, int(cy - r - soft - 1))
    y1 = min(c.h - 1, int(cy + r + soft + 1))
    rr = r * r
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            d2 = dx * dx + dy * dy
            if d2 <= rr:
                a = alpha
                if soft > 0:
                    d = math.sqrt(d2)
                    if d > r - soft:
                        a *= max(0.0, (r - d) / soft)
                c.blend(x, y, color[0], color[1], color[2], a)


def ellipse(c, cx, cy, rx, ry, color, alpha=1.0, soft=0.0, rot=0.0):
    x0 = max(0, int(cx - rx - soft - 2))
    x1 = min(c.w - 1, int(cx + rx + soft + 2))
    y0 = max(0, int(cy - ry - soft - 2))
    y1 = min(c.h - 1, int(cy + ry + soft + 2))
    co = math.cos(rot)
    si = math.sin(rot)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - cx
            dy = y - cy
            u = dx * co + dy * si
            v = -dx * si + dy * co
            q = (u / rx) ** 2 + (v / ry) ** 2
            if q <= 1.0:
                a = alpha
                if soft > 0:
                    d = math.sqrt(q)
                    if d > 1.0 - soft / max(rx, ry):
                        a *= max(0.0, (1.0 - d) / (soft / max(rx, ry)))
                c.blend(x, y, color[0], color[1], color[2], a)


def ring(c, cx, cy, r0, r1, color, alpha=1.0):
    x0 = max(0, int(cx - r1 - 1))
    x1 = min(c.w - 1, int(cx + r1 + 1))
    y0 = max(0, int(cy - r1 - 1))
    y1 = min(c.h - 1, int(cy + r1 + 1))
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            d = math.sqrt(dx * dx + dy * dy)
            if r0 <= d <= r1:
                c.blend(x, y, color[0], color[1], color[2], alpha)


def rrect(c, cx, cy, hw, hh, rad, color, alpha=1.0, rot=0.0):
    """Rounded rectangle centred at (cx,cy), half sizes hw/hh, rotation rot."""
    co = math.cos(-rot)
    si = math.sin(-rot)
    ext = max(hw, hh)
    x0 = max(0, int(cx - ext - 2))
    x1 = min(c.w - 1, int(cx + ext + 2))
    y0 = max(0, int(cy - ext - 2))
    y1 = min(c.h - 1, int(cy + ext + 2))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - cx
            dy = y - cy
            u = dx * co - dy * si
            v = dx * si + dy * co
            qx = max(abs(u) - (hw - rad), 0.0)
            qy = max(abs(v) - (hh - rad), 0.0)
            if qx * qx + qy * qy <= rad * rad and abs(u) <= hw and abs(v) <= hh:
                c.blend(x, y, color[0], color[1], color[2], alpha)


def blob(c, cx, cy, rbase, color, wobble, alpha=1.0, soft=2.0):
    """Wobbly organic disc: radius modulated by angle."""
    x0 = max(0, int(cx - rbase * 1.25))
    x1 = min(c.w - 1, int(cx + rbase * 1.25))
    y0 = max(0, int(cy - rbase * 1.25))
    y1 = min(c.h - 1, int(cy + rbase * 1.25))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - cx
            dy = y - cy
            d = math.sqrt(dx * dx + dy * dy)
            ang = math.atan2(dy, dx)
            rr = rbase * (1.0 + wobble[0] * math.sin(3 * ang + wobble[1])
                          + wobble[2] * math.sin(5 * ang + wobble[3])
                          + wobble[4] * math.sin(2 * ang + wobble[5]))
            if d <= rr:
                a = alpha
                if soft > 0 and d > rr - soft:
                    a *= max(0.0, (rr - d) / soft)
                c.blend(x, y, color[0], color[1], color[2], a)


def line(c, x0, y0, x1, y1, color, width=1, alpha=1.0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    hw = width / 2.0
    for i in range(steps + 1):
        t = i / max(steps, 1)
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        for yy in range(int(y - hw), int(y + hw) + 2):
            for xx in range(int(x - hw), int(x + hw) + 2):
                if (xx - x) ** 2 + (yy - y) ** 2 <= hw * hw + 0.5:
                    c.blend(xx, yy, color[0], color[1], color[2], alpha)


# ---------------------------------------------------------------- scene

def draw_background(c):
    # Warm wooden table: horizontal planks + grain + morning light.
    for y in range(H):
        plank = (y // 168) % 2
        base_r = 138 + plank * 6
        base_g = 88 + plank * 4
        base_b = 50 + plank * 3
        for x in range(W):
            grain = math.sin(x * 0.008 + 2.2 * math.sin(y * 0.018 + x * 0.002))
            grain += 0.4 * math.sin(x * 0.03 + y * 0.07)
            # warm light from top-left
            lx = (x / W)
            ly = (y / H)
            light = 1.0 + 0.28 * math.exp(-((lx - 0.15) ** 2 + (ly - 0.10) ** 2) / 0.35)
            # vignette
            vx = (x - W / 2) / (W / 2)
            vy = (y - H / 2) / (H / 2)
            vig = 1.0 - 0.16 * max(0.0, vx * vx + vy * vy - 0.55)
            g = grain * 5.0
            r = clamp((base_r + g) * light * vig)
            gg = clamp((base_g + g * 0.8) * light * vig)
            b = clamp((base_b + g * 0.6) * light * vig)
            c.set(x, y, r, gg, b)
    # plank seams
    for y in range(0, H, 168):
        for x in range(W):
            c.blend(x, y, 60, 36, 18, 0.55)
            c.blend(x, y + 1, 190, 130, 80, 0.25)


def draw_plate_shadow(c):
    # soft drop shadow under the plate
    for k in range(6, 0, -1):
        ellipse(c, 530 + k * 3, 540 + k * 4, 372, 360, (52, 28, 10),
                alpha=0.05, soft=14)


def draw_plate(c):
    cx, cy = 512, 512
    disc(c, cx, cy, 356, (238, 228, 208), soft=3)          # outer rim
    disc(c, cx, cy, 348, (250, 243, 228), soft=2)          # rim face
    ring(c, cx, cy, 330, 334, (214, 200, 174), alpha=0.9)  # rim groove
    ring(c, cx, cy, 300, 303, (228, 216, 192), alpha=0.7)  # inner line
    disc(c, cx, cy, 300, (252, 246, 232), soft=2)          # plate well
    # light sheen top-left of the rim
    ellipse(c, 400, 380, 130, 46, (255, 255, 250), alpha=0.20, rot=-0.6, soft=18)
    ellipse(c, 640, 640, 120, 40, (210, 190, 160), alpha=0.15, rot=-0.6, soft=18)


def draw_toast(c, cx, cy, rot, scale=1.0):
    hw, hh = int(118 * scale), int(104 * scale)
    # crust
    rrect(c, cx, cy, hw, hh, 34, (168, 104, 34), rot=rot)
    # crumb
    rrect(c, cx, cy, int(hw * 0.88), int(hh * 0.86), 28, (242, 199, 120), rot=rot)
    # toasted patches (darker golden blotches)
    co = math.cos(rot)
    si = math.sin(rot)
    for (ox, oy, rr, col) in [
            (-34, -30, 26, (214, 150, 62)),
            (30, 22, 30, (206, 142, 55)),
            (8, -44, 18, (222, 162, 70)),
            (-52, 34, 20, (210, 146, 58)),
            (52, -8, 16, (218, 156, 66))]:
        px = cx + ox * co - oy * si
        py = cy + ox * si + oy * co
        disc(c, px, py, rr * scale, col, alpha=0.55, soft=10)
    # butter pat melting on top
    bx = cx + (-10 * co - (-18) * si)
    by = cy + (-10 * si + (-18) * co)
    rrect(c, bx, by, 26, 18, 6, (255, 226, 110), rot=rot)
    ellipse(c, bx - 6, by - 5, 12, 6, (255, 246, 190), alpha=0.8, rot=rot, soft=3)
    # butter drizzle
    line(c, bx + 8, by + 16, bx + 26, by + 30, (250, 214, 90), width=5, alpha=0.8)


def draw_egg(c):
    # sunny-side-up egg white: organic blob, shaded toward the rim
    blob(c, 512, 500, 168, (255, 253, 244), (0.05, 0.7, 0.03, 2.1, 0.02, 4.0),
         alpha=1.0, soft=4)
    # faint golden cooked edge where white meets the pan
    ring(c, 512, 500, 158, 166, (240, 214, 160), alpha=0.5)
    # slight shadow under the white's rim for lift
    ring(c, 512, 500, 164, 170, (190, 170, 130), alpha=0.22)
    # yolk: glossy dome, radial gradient painted in rings
    yx, yy = 522, 488
    for r in range(86, 0, -1):
        t = r / 86.0
        rr = clamp(255 - 18 * t)
        gg = clamp(196 - 62 * t)
        bb = clamp(58 - 34 * t)
        disc(c, yx, yy, r, (rr, gg, bb))
    # yolk rim: deeper orange ring
    ring(c, yx, yy, 78, 86, (232, 132, 12), alpha=0.85)
    # glossy highlight on the yolk
    ellipse(c, yx - 26, yy - 30, 30, 16, (255, 244, 190), alpha=0.85, rot=-0.5, soft=8)
    ellipse(c, yx + 18, yy + 26, 16, 9, (255, 232, 150), alpha=0.45, rot=0.4, soft=6)
    # light sheen across the white
    ellipse(c, 440, 420, 90, 34, (255, 255, 255), alpha=0.22, rot=-0.5, soft=16)
    # chive strips across the white
    for (x0, y0, x1, y1) in [(430, 560, 470, 548), (600, 570, 640, 560),
                             (392, 500, 428, 492), (600, 430, 636, 442)]:
        line(c, x0, y0, x1, y1, (74, 140, 52), width=4, alpha=0.9)
    # salt + pepper specks on the yolk
    for (x, y, col) in [(500, 462, (255, 255, 255)), (548, 470, (255, 255, 255)),
                        (536, 512, (60, 40, 20)), (508, 506, (60, 40, 20)),
                        (560, 500, (255, 255, 255))]:
        disc(c, x, y, 2, col, alpha=0.9)


def draw_tomato(c, cx, cy, r, rot=0.0):
    # tomato wedge: red flesh, paler centre, seeds
    disc(c, cx, cy, r, (206, 52, 38), soft=3)
    disc(c, cx, cy, int(r * 0.78), (228, 84, 58), soft=3)
    disc(c, cx, cy, int(r * 0.45), (240, 120, 84), soft=4)
    for ang in (0.3, 1.6, 2.9, 4.2, 5.5):
        sx = cx + int(math.cos(ang + rot) * r * 0.42)
        sy = cy + int(math.sin(ang + rot) * r * 0.42)
        ellipse(c, sx, sy, 8, 5, (250, 190, 130), alpha=0.9, rot=ang, soft=2)
    ellipse(c, cx - r * 0.3, cy - r * 0.35, int(r * 0.4), int(r * 0.22),
            (255, 170, 130), alpha=0.35, rot=-0.6, soft=6)


def draw_herb(c, x, y, s, rot):
    # small parsley leaf cluster
    for da in (-0.7, 0.0, 0.7):
        ellipse(c, x + math.cos(rot + da) * s * 0.7,
                y + math.sin(rot + da) * s * 0.7, s, s * 0.55,
                (58, 128, 44), alpha=0.95, rot=rot + da, soft=2)
    line(c, x, y, x - math.cos(rot) * s, y - math.sin(rot) * s,
         (46, 100, 36), width=2, alpha=0.9)


def draw_fork(c):
    # simple steel fork resting on the table, right of the plate
    x0, y0 = 920, 300
    # soft shadow to the lower right
    for i in range(4):
        line(c, x0 + 4 + i * 11, y0 + 6, x0 + 4 + i * 11, y0 + 70,
             (52, 30, 12), width=5, alpha=0.35)
    rrect(c, x0 + 20, y0 + 134, 13, 68, 7, (52, 30, 12), alpha=0.35)
    # tines: metallic with darker edges
    for i in range(4):
        line(c, x0 + i * 11, y0, x0 + i * 11, y0 + 62, (150, 154, 160), width=4)
        line(c, x0 + i * 11 - 2, y0, x0 + i * 11 - 2, y0 + 62,
             (110, 114, 120), width=1, alpha=0.8)
    ellipse(c, x0 + 16, y0 + 68, 20, 13, (168, 172, 178), soft=3)
    ellipse(c, x0 + 12, y0 + 64, 10, 6, (215, 218, 224), alpha=0.8, soft=3)
    # handle: steel with a bright centre stripe
    rrect(c, x0 + 16, y0 + 132, 11, 66, 6, (158, 162, 168))
    rrect(c, x0 + 13, y0 + 132, 4, 64, 3, (214, 217, 222))


def draw_steam(c):
    # faint wisps of steam rising off the yolk only
    for (x0, amp, ph) in [(500, 10, 0.0), (530, 12, 1.4), (556, 9, 2.6)]:
        prev = None
        for yy in range(400, 300, -6):
            t = (400 - yy) / 100.0
            xx = x0 + amp * math.sin(t * 5.0 + ph) * (0.4 + t)
            if prev is not None:
                line(c, prev[0], prev[1], xx, yy, (255, 255, 255),
                     width=5, alpha=0.07 * (1.0 - t * 0.6))
            prev = (xx, yy)


# ------------------------------------------------------------- tiny font
# 5x7 bitmap font for the caption (uppercase, digits, a few marks).
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '·': ["00000", "00000", "00100", "00000", "00000", "00000", "00000"],
}


def draw_text(c, text, cx, y, scale, color, alpha=1.0):
    wch = 6 * scale
    total = len(text) * wch - scale
    x = cx - total // 2
    for ch in text:
        glyph = FONT.get(ch)
        if glyph:
            for r_i, row in enumerate(glyph):
                for c_i, bit in enumerate(row):
                    if bit == '1':
                        for dy in range(scale):
                            for dx in range(scale):
                                c.blend(x + c_i * scale + dx,
                                        y + r_i * scale + dy,
                                        color[0], color[1], color[2], alpha)
        x += wch


# ---------------------------------------------------------------- render

def render():
    c = Canvas(W, H)
    draw_background(c)
    draw_plate_shadow(c)
    draw_plate(c)
    # toast tucked at the top-left of the plate, egg hero centre
    draw_toast(c, 352, 330, -0.28)
    draw_toast(c, 420, 300, 0.22, scale=0.92)
    draw_egg(c)
    # tomato wedges on the right of the plate
    draw_tomato(c, 700, 610, 56, rot=0.4)
    draw_tomato(c, 716, 508, 48, rot=1.8)
    # herbs scattered on the plate and the egg
    draw_herb(c, 640, 660, 13, 0.5)
    draw_herb(c, 380, 640, 11, 2.2)
    draw_herb(c, 640, 400, 10, 1.2)
    draw_herb(c, 470, 640, 9, 2.8)
    draw_herb(c, 590, 330, 9, 0.2)
    # fork on the table, right of the plate
    draw_fork(c)
    # a few cherry tomatoes loose on the table, bottom-left
    draw_tomato(c, 130, 880, 40, rot=0.9)
    draw_tomato(c, 210, 920, 32, rot=2.4)
    draw_herb(c, 165, 830, 12, 0.9)
    # steam over the egg
    draw_steam(c)
    # caption ribbon at the bottom, addressed to the viewer
    rrect(c, 512, 972, 330, 22, 11, (250, 240, 220), alpha=0.88)
    draw_text(c, "ONE EGG · ONE LEGENDARY BREAKFAST", 512, 960, 3,
              (74, 44, 20), alpha=0.95)
    return c


# ---------------------------------------------------------------- PNG

def encode_png(c):
    raw = bytearray()
    prev = bytearray(W * 3)
    for y in range(H):
        row = c.px[y]
        # filter 2 (Up) for every row after the first; filter 0 for row 0
        if y == 0:
            raw.append(0)
            raw.extend(row)
        else:
            raw.append(2)
            for i in range(W * 3):
                raw.append((row[i] - prev[i]) & 0xFF)
        prev = row
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    return png


def self_check(out_path):
    """Gate: the written file must be a whole 1024x1024 PNG under 1 MiB."""
    with open(out_path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("self-check failed: not a PNG")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != (W, H):
        raise SystemExit(f"self-check failed: dimensions {w}x{h}, want 1024x1024")
    if len(data) > 1048576:
        raise SystemExit(f"self-check failed: {len(data)} bytes exceeds 1 MiB")
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    out_path = os.path.join(out_dir, "entry.png")
    canvas = render()
    data = encode_png(canvas)
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)
    n = self_check(out_path)
    print(f"wrote {out_path} ({n} bytes, 1024x1024, self-check passed)")


if __name__ == "__main__":
    main()
