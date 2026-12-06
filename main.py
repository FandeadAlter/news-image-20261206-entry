"""Draw Sunday 6 December 2026 world news as one front-page PNG.

Standard library only: a tiny rasteriser, a stroke font, and a PNG encoder.
Deterministic: no clock, no randomness, no network, no external assets.
Writes /output/entry.png (./output/entry.png when /output is unavailable).
"""
import os
import struct
import zlib

W = H = 1024

# palette
PAPER = (247, 243, 233)
INK = (18, 20, 26)
NAVY = (13, 34, 64)
RED = (196, 30, 42)
YELLOW = (250, 197, 66)
TEAL = (0, 128, 128)
WHITE = (255, 255, 255)
GREY = (84, 88, 96)
SKY = (126, 184, 221)
SEA = (16, 92, 140)
ORANGE = (232, 116, 32)

# Stroke glyphs on a 4x6 grid (x right, y down). Uppercase only.
G = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)],
          [(3, 3), (4, 4.5), (3, 6), (0, 6)]],
    "C": [[(4, 1), (2.6, 0), (1.2, 0), (0, 1.8), (0, 4.2), (1.2, 6), (2.6, 6), (4, 5)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (2.4, 0), (4, 2), (4, 4), (2.4, 6), (0, 6)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (2.6, 0), (1.2, 0), (0, 1.8), (0, 4.2), (1.2, 6), (2.6, 6),
           (4, 5), (4, 3.2), (2.6, 3.2)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(0.6, 0), (3.4, 0)], [(0.6, 6), (3.4, 6)]],
    "J": [[(4, 0), (4, 4.8), (3, 6), (1.2, 6), (0, 5)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0.4, 3)], [(1.4, 2.2), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1.2, 0), (2.8, 0), (4, 1.8), (4, 4.2), (2.8, 6), (1.2, 6),
           (0, 4.2), (0, 1.8), (1.2, 0)]],
    "P": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)]],
    "Q": [[(1.2, 0), (2.8, 0), (4, 1.8), (4, 4.2), (2.8, 6), (1.2, 6),
           (0, 4.2), (0, 1.8), (1.2, 0)], [(2.6, 4.4), (4, 6)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)], [(2, 3), (4, 6)]],
    "S": [[(4, 1), (2.6, 0), (1.2, 0), (0, 1.4), (0.8, 2.8), (3.2, 3.2),
           (4, 4.6), (2.8, 6), (1.2, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 4.6), (1.2, 6), (2.8, 6), (4, 4.6), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 2.2), (3, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1.2, 0), (2.8, 0), (4, 1.8), (4, 4.2), (2.8, 6), (1.2, 6),
           (0, 4.2), (0, 1.8), (1.2, 0)], [(3.2, 1), (0.8, 5)]],
    "1": [[(1, 1.2), (2.4, 0), (2.4, 6)], [(0.8, 6), (3.6, 6)]],
    "2": [[(0, 1.2), (1.2, 0), (2.8, 0), (4, 1.4), (0, 6), (4, 6)]],
    "3": [[(0, 1), (1.4, 0), (3, 0), (4, 1.5), (2.8, 3), (1.6, 3)],
          [(2.8, 3), (4, 4.5), (3, 6), (1.2, 6), (0, 5)]],
    "4": [[(2.8, 6), (2.8, 0), (0, 4.2), (4, 4.2)]],
    "5": [[(4, 0), (0.4, 0), (0, 2.8), (2.8, 2.8), (4, 4.2), (3, 6),
           (1.2, 6), (0, 5)]],
    "6": [[(3.6, 1), (2.2, 0), (0.8, 1.6), (0, 4), (1.2, 6), (2.8, 6),
           (4, 4.8), (3.4, 3.2), (1.6, 3), (0.2, 3.8)]],
    "7": [[(0, 0), (4, 0), (1.6, 6)]],
    "8": [[(1.4, 0), (2.6, 0), (3.6, 1.2), (2.6, 3), (1.4, 3), (0.4, 1.2),
           (1.4, 0)], [(1.4, 3), (2.6, 3), (4, 4.6), (2.8, 6), (1.2, 6),
           (0, 4.6), (1.4, 3)]],
    "9": [[(0.4, 5), (1.8, 6), (3.2, 4.4), (4, 2), (2.8, 0), (1.2, 0),
           (0, 1.2), (0.6, 2.8), (2.4, 3), (3.8, 2.2)]],
    ".": [[(2, 5.8), (2, 6)]],
    ",": [[(2.2, 5.2), (1.8, 6.2)]],
    ":": [[(2, 1.6), (2, 2)], [(2, 4.6), (2, 5)]],
    ";": [[(2, 1.6), (2, 2)], [(2.2, 4.6), (1.8, 6)]],
    "'": [[(2.2, 0), (1.8, 1.2)]],
    "-": [[(0.6, 3), (3.4, 3)]],
    "/": [[(3.6, 0), (0.4, 6)]],
    "$": [[(4, 1), (2.6, 0), (1.2, 0), (0, 1.4), (0.8, 2.8), (3.2, 3.2),
           (4, 4.6), (2.8, 6), (1.2, 6), (0, 5)], [(2, -0.4), (2, 6.4)]],
    "%": [[(0.4, 0), (1.6, 0), (1.6, 1.6), (0.4, 1.6), (0.4, 0)],
          [(3.6, 0), (0.4, 6)],
          [(2.4, 4.4), (3.6, 4.4), (3.6, 6), (2.4, 6), (2.4, 4.4)]],
    "!": [[(2, 0), (2, 4.2)], [(2, 5.6), (2, 6)]],
    "?": [[(0, 1.2), (1.2, 0), (2.8, 0), (4, 1.4), (2, 3), (2, 4.2)],
          [(2, 5.6), (2, 6)]],
    "(": [[(3, 0), (1.4, 1.6), (1.4, 4.4), (3, 6)]],
    ")": [[(1, 0), (2.6, 1.6), (2.6, 4.4), (1, 6)]],
    "+": [[(2, 1.4), (2, 4.6)], [(0.6, 3), (3.4, 3)]],
    "&": [[(3.6, 5.6), (1, 3), (0.6, 1.4), (1.6, 0), (2.8, 0.8), (1.2, 3.4),
           (3.4, 6)], [(2.4, 4.4), (4, 6)]],
}


class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(PAPER) * (W * H))

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(W, int(x1)), min(H, int(y1))
        row = bytes(c) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def disc(self, cx, cy, r, c):
        r = max(1, int(round(r)))
        for y in range(int(cy) - r, int(cy) + r + 1):
            for x in range(int(cx) - r, int(cx) + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c, thick=3):
        steps = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for i in range(steps + 1):
            t = i / steps
            self.disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self.rect(a, y, b + 1, y + 1, c)

    def text_w(self, s, h):
        unit = h / 6.0
        return sum((3.2 if ch == " " else 4.6) * unit * 0.78 for ch in s.upper())

    def text(self, x, y, s, h, c, thick=None, align="left"):
        s = s.upper()
        if align == "center":
            x -= self.text_w(s, h) / 2
        elif align == "right":
            x -= self.text_w(s, h)
        unit = h / 6.0
        thick = thick or max(2.0, h / 7.2)
        cx = x
        for ch in s:
            if ch == " ":
                cx += 3.2 * unit * 0.78
                continue
            for stroke in G.get(ch, []):
                pts = [(cx + gx * unit * 0.78, y + gy * unit) for gx, gy in stroke]
                if len(pts) == 1:
                    self.disc(pts[0][0], pts[0][1], thick / 2, c)
                for a, b in zip(pts, pts[1:]):
                    self.line(a[0], a[1], b[0], b[1], c, thick)
            cx += 4.6 * unit * 0.78
        return cx

    def wrap(self, x, y, s, h, c, max_w, leading=1.28, align="left"):
        words, lines, cur = s.upper().split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if cur and self.text_w(trial, h) > max_w:
                lines.append(cur)
                cur = wd
            else:
                cur = trial
        if cur:
            lines.append(cur)
        for i, ln in enumerate(lines):
            self.text(x, y + i * h * leading, ln, h, c, align=align)
        return y + len(lines) * h * leading

    def png(self):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(kind, data):
            return (struct.pack(">I", len(data)) + kind + data +
                    struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def draw():
    cv = Canvas()
    # masthead
    cv.rect(0, 0, W, 112, INK)
    cv.text(36, 26, "THE WORLD TODAY", 62, WHITE)
    cv.text(988, 30, "ONE DAY", 30, YELLOW, align="right")
    cv.text(988, 66, "ONE PAGE", 30, YELLOW, align="right")
    cv.rect(0, 112, W, 166, RED)
    cv.text(512, 124, "SUNDAY 6 DECEMBER 2026 - WORLD NEWS", 36, WHITE, align="center")

    # lead story: Hormuz
    cv.rect(24, 182, 1000, 512, NAVY)
    cv.text(52, 202, "LEAD STORY - STRAIT OF HORMUZ", 24, YELLOW)
    cv.text(52, 234, "HORMUZ", 88, WHITE)
    cv.text(52, 328, "ON EDGE", 88, YELLOW)
    cv.wrap(52, 430, "US F-16 down near strait, pilot rescued; "
                     "Iran holds firm on reopening terms.",
            23, WHITE, 545)
    # illustration: sky, sun, jet, tanker, sea
    cv.rect(618, 206, 976, 488, SKY)
    cv.disc(908, 258, 34, YELLOW)
    cv.rect(618, 392, 976, 488, SEA)
    for i in range(6):  # waves
        y = 408 + i * 14
        for x in range(632 + (i % 2) * 26, 960, 52):
            cv.line(x, y, x + 26, y, WHITE, 3)
    # tanker
    cv.poly([(660, 392), (930, 392), (896, 428), (694, 428)], INK)
    cv.rect(700, 362, 760, 392, RED)
    cv.rect(780, 348, 884, 392, (70, 76, 88))
    for x in range(796, 880, 20):
        cv.rect(x, 360, x + 10, 376, YELLOW)
    cv.rect(858, 318, 872, 348, INK)
    # jet silhouette
    cv.poly([(842, 272), (730, 292), (664, 292), (700, 272), (724, 250),
             (742, 274), (800, 262)], INK)          # fuselage + tail
    cv.poly([(748, 290), (700, 332), (668, 332), (712, 288)], INK)  # wing
    cv.line(664, 296, 626, 312, WHITE, 4)          # contrail

    cards = [
        ("PAKISTAN", RED, "MINE SIEGE ENDS",
         "8 hostages killed at Reko Diq mine; all 7 gunmen dead."),
        ("CHINA", ORANGE, "TUNNEL FIRE KILLS 26",
         "Truck blaze traps vehicles in Fujian expressway tunnel."),
        ("UNITED STATES", NAVY, "FORT HOOD EXECUTION",
         "Nidal Hasan executed by firing squad; first since 1961."),
        ("UKRAINE", TEAL, "ATTACKS KILL 12+",
         "Russian strikes hit Kyiv and Kaniv dam, officials say."),
        ("GAZA", (90, 120, 40), "Camps flood".upper(),
         "Heavy rain swamps tents of 1.4 million displaced people."),
        ("MARKETS", (120, 70, 160), "BITCOIN BELOW $41K",
         "Halved in a month as AI encryption fears shake crypto."),
    ]
    x0, y0, cw, chh, gap = 24, 528, 320, 196, 8
    for i, (kicker, colour, head, body) in enumerate(cards):
        x = x0 + (i % 3) * (cw + gap)
        y = y0 + (i // 3) * (chh + gap)
        cv.rect(x, y, x + cw, y + chh, WHITE)
        cv.rect(x, y, x + cw, y + 10, colour)
        cv.text(x + 16, y + 20, kicker, 20, colour)
        ny = cv.wrap(x + 16, y + 48, head, 31, INK, cw - 32, leading=1.18)
        cv.wrap(x + 16, ny + 6, body, 21, GREY, cw - 32, leading=1.25)

    # footer ticker
    cv.rect(0, 944, W, 1024, INK)
    cv.wrap(36, 958, "ALSO: Gambians vote on Barrow third term - Trump names "
                     "Mike Waltz press secretary - MI6 chief warns on AI risks",
            22, WHITE, 952, leading=1.25)
    return cv.png()


def main():
    out_dir = "/output" if os.path.isdir("/output") or os.access("/", os.W_OK) else "output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(draw())


if __name__ == "__main__":
    main()
