#!/usr/bin/env python3
"""Hamster vs. Croissant: wordless rescue, pure-Python PNG, no text anywhere."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def blend(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            px[i:i+3] = bytes(c)
        else:
            for k in range(3):
                px[i+k] = (c[k] * a + px[i+k] * (255 - a)) // 255

def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=255, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int(cy-R), int(cy+R)+1):
        for x in range(int(cx-R), int(cx+R)+1):
            dx, dy = x-cx, y-cy
            u = (dx*cr + dy*sr)/rx
            v = (-dx*sr + dy*cr)/ry
            if u*u + v*v <= 1:
                blend(x, y, c, a)

def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)

def line(x0, y0, x1, y1, w, c, a=255):
    n = max(2, int(math.hypot(x1-x0, y1-y0)))
    for i in range(n+1):
        t = i/n
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, c, a)

def curve(pts, w, c, a=255):
    p = [pts[0]] + list(pts) + [pts[-1]]
    for s in range(len(p)-3):
        for i in range(24):
            t = i/24
            x = y = 0.0
            for k, coef in enumerate(((-t+2*t*t-t**3)/2, (2-5*t*t+3*t**3)/2,
                                      (t+4*t*t-3*t**3)/2, (-t*t+t**3)/2)):
                x += coef * p[s+k][0]; y += coef * p[s+k][1]
            circle(x, y, w/2, c, a)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            rect(int(xs[i]), y, int(xs[i+1])+1, y+1, c, a)

def croissant(cx, cy):
    # giant crescent: fat golden segments tapering to curled tips
    segs = [(-282, 104, 80, 112, -0.95), (-230, 32, 102, 138, -0.62),
            (-128, -24, 126, 162, -0.30), (0, -46, 140, 176, 0.0),
            (128, -24, 126, 162, 0.30), (230, 32, 102, 138, 0.62),
            (282, 104, 80, 112, 0.95)]
    for dx, dy, rx, ry, rot in segs:
        ellipse(cx+dx, cy+dy+14, rx, ry, (146, 82, 34), rot=rot)
    for dx, dy, rx, ry, rot in segs:
        ellipse(cx+dx, cy+dy, rx, ry, (216, 138, 58), rot=rot)
        ellipse(cx+dx-rx*0.22, cy+dy-ry*0.30, rx*0.58, ry*0.52, (240, 178, 92), 215, rot=rot)
        ellipse(cx+dx-rx*0.30, cy+dy-ry*0.42, rx*0.30, ry*0.26, (252, 210, 138), 200, rot=rot)
    for dx, dy, rx, ry, rot in segs[1:-1]:                      # baked layer ridges
        for t in (-0.45, 0.0, 0.45):
            curve([(cx+dx+rx*t-16, cy+dy-ry*0.78), (cx+dx+rx*t+22, cy+dy),
                   (cx+dx+rx*t-16, cy+dy+ry*0.78)], 9, (166, 98, 40), 150)

def hamster(cx, cy):
    FUR, CREAM, DARK = (238, 168, 96), (252, 236, 210), (92, 58, 40)
    ellipse(cx, cy+58, 118, 16, (90, 60, 44), 90)               # shadow
    ellipse(cx+6, cy, 104, 88, FUR, rot=-0.28)                  # body leaning into pull
    ellipse(cx-26, cy+30, 66, 54, CREAM, rot=-0.28)             # belly
    circle(cx-78, cy-62, 66, FUR)                               # head (leading, left)
    circle(cx-116, cy-118, 27, FUR); circle(cx-116, cy-118, 14, (246, 168, 168))
    circle(cx-40, cy-126, 25, FUR); circle(cx-40, cy-126, 13, (246, 168, 168))
    ellipse(cx-128, cy-34, 34, 27, CREAM)                       # muzzle
    circle(cx-156, cy-46, 10, (214, 96, 110))                   # nose
    curve([(cx-148, cy-24), (cx-128, cy-14), (cx-110, cy-24)], 6, DARK)
    rect(int(cx-140), int(cy-16), int(cx-124), int(cy+2), (255, 255, 255))  # buck teeth
    circle(cx-88, cy-78, 13, (40, 30, 30))                      # eye, squeezed with effort
    circle(cx-84, cy-83, 4, (255, 255, 255))
    line(cx-112, cy-102, cx-66, cy-92, 10, DARK)                # determined brow
    circle(cx-52, cy-38, 20, (246, 150, 140), 160)              # cheek
    poly([(cx-142, cy-104), (cx-18, cy-132), (cx-12, cy-104), (cx-136, cy-78)],
         (206, 54, 54))                                         # rescue headband
    poly([(cx-16, cy-118), (cx+52, cy-146), (cx+40, cy-104), (cx-12, cy-100)], (206, 54, 54))
    poly([(cx-14, cy-104), (cx+46, cy-92), (cx+24, cy-58), (cx-16, cy-84)], (178, 42, 46))
    ellipse(cx-58, cy+72, 44, 20, FUR, rot=0.5)                 # braced feet
    ellipse(cx+52, cy+78, 46, 20, FUR, rot=-0.25)
    for fx in (-92, -74, 78, 96):
        circle(cx+fx, cy+86, 8, (246, 190, 160))
    curve([(cx+96, cy+18), (cx+140, cy-6), (cx+150, cy-44)], 17, FUR)  # tail up
    ellipse(cx+34, cy-24, 40, 22, FUR, rot=0.65)                # arm gripping rope
    circle(cx+62, cy-2, 17, CREAM)

def draw():
    for y in range(H):                                          # cozy morning wall
        t = y/H
        rect(0, y, W, y+1, (int(250-38*t), int(226-52*t), int(188-54*t)))
    for i in range(8):                                          # tiles
        for j in range(4):
            rect(24+i*128, 24+j*104, 24+i*128+116, 24+j*104+92, (244, 232, 204), 110)
    rect(648, 56, 972, 392, (150, 104, 70))                     # window
    rect(672, 80, 948, 368, (176, 220, 240))
    circle(862, 156, 52, (255, 214, 96))
    circle(862, 156, 84, (255, 214, 96), 70)
    for cx, cy in ((736, 150), (790, 128), (724, 300)):
        ellipse(cx, cy, 62, 26, (255, 252, 246), 230)
        ellipse(cx+36, cy-16, 42, 22, (255, 252, 246), 230)
    rect(798, 80, 822, 368, (150, 104, 70)); rect(672, 212, 948, 236, (150, 104, 70))
    poly([(672, 368), (948, 368), (1024, 700), (560, 700)], (255, 226, 150), 52)  # sunbeam
    rect(64, 84, 420, 108, (150, 104, 70))                       # shelf + jars (scale cues)
    for x, c, h in ((110, (214, 96, 80), 96), (210, (96, 158, 120), 76), (300, (240, 190, 90), 112)):
        rect(x, 84-h, x+64, 84, c, 225)
        rect(x-4, 78-h, x+68, 88-h, (120, 82, 54))
        ellipse(x+32, 84-h+34, 20, 26, (255, 248, 232), 190)
    rect(0, 700, W, 1024, (168, 112, 72))                       # counter
    rect(0, 700, W, 738, (206, 150, 96))
    for i in range(7):
        rect(0, 772+i*38, W, 776+i*38, (146, 94, 58), 150)
    ellipse(720, 884, 300, 44, (90, 60, 44), 90)                # croissant shadow
    ellipse(826, 806, 198, 40, (238, 240, 244))                  # tipped plate it escaped from
    ellipse(826, 800, 198, 40, (252, 252, 250))
    ellipse(826, 800, 142, 26, (222, 228, 236))
    croissant(678, 606)
    # rope harness: croissant -> hamster, taut with strain, drawn over both
    line(430, 618, 316, 706, 15, (150, 104, 62))
    line(442, 688, 322, 730, 15, (150, 104, 62))
    for t in range(8):
        x, y = 424-t*15, 626+t*11
        line(x-9, y-9, x+9, y+9, 6, (112, 76, 44))
    hamster(238, 726)
    curve([(300, 664), (330, 706), (322, 756), (292, 786)], 14, (150, 104, 62))  # harness strap
    for sx, sy in ((128, 560), (192, 522), (268, 548)):          # sweat drops flying
        poly([(sx, sy-24), (sx+14, sy+10), (sx-14, sy+10)], (120, 196, 240), 230)
        circle(sx, sy+9, 14, (120, 196, 240), 230)
    for i, (x0, y0) in enumerate(((330, 820), (310, 868), (346, 910))):  # drag / motion lines
        line(x0, y0, x0+118, y0-8, 9, (255, 248, 232), 170)
    for i in range(16):                                         # crumb trail of the rescue
        circle(300+i*30+((i*37) % 17), 876+((i*53) % 44), 5+(i % 4), (206, 140, 70))
    ellipse(96, 902, 74, 20, (90, 60, 44), 80)
    poly([(52, 902), (140, 902), (128, 812), (64, 812)], (96, 158, 190))  # mug, towering
    ellipse(96, 812, 44, 13, (70, 48, 36))
    curve([(140, 832), (186, 848), (184, 884), (136, 892)], 13, (96, 158, 190))
    for dx, ph in ((-14, 0), (16, 2.4)):                        # mug steam, kept low
        pts = [(96+dx+7*math.sin(ph+t*3.2), 796-t*38) for t in (0, .25, .5, .75, 1.0)]
        for a, b in zip(pts, pts[1:]):
            line(a[0], a[1], b[0], b[1], 7, (255, 252, 246), 120)
    circle(612, 330, 26, (224, 84, 104), 235)                   # rescue-mission heart
    circle(660, 330, 26, (224, 84, 104), 235)
    poly([(588, 344), (684, 344), (636, 412)], (224, 84, 104), 235)
    circle(600, 320, 8, (255, 190, 200), 220)
    # destination: tiny hamster house doorway, clear of the hamster's face
    poly([(0, 700), (0, 572), (46, 572), (46, 700)], (146, 94, 58))
    ellipse(23, 652, 19, 34, (70, 46, 32))
    circle(23, 606, 8, (255, 206, 110))

def save(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)

if __name__ == "__main__":
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    save(os.path.join(out, "entry.png"))
