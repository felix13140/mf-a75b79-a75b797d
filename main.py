import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, color):
        self.buf = bytearray(bytes(color) * (W * H))

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, min(x0, x1)), min(W, max(x0, x1))
        y0, y1 = max(0, min(y0, y1)), min(H, max(y0, y1))
        row = bytes(color) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.buf[i:i + len(row)] = row

    def ellipse(self, x0, y0, x1, y1, color):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
        for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            span = rx * (1 - dy * dy) ** 0.5
            self.rect(int(cx - span), y, int(cx + span) + 1, y + 1, color)

    def poly(self, points, color):
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            for i, (x1, y1) in enumerate(points):
                x2, y2 = points[(i + 1) % len(points)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                self.rect(a, y, b + 1, y + 1, color)

    def save(self, path):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw.extend(self.buf[y * stride:(y + 1) * stride])

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as handle:
            handle.write(png)


def draw():
    c = Canvas((248, 236, 214))
    c.rect(0, 700, W, H, (176, 122, 74))
    c.rect(80, 430, 940, 760, (120, 72, 42))
    c.ellipse(250, 500, 770, 700, (232, 214, 170))
    c.poly([(300, 560), (470, 470), (520, 620), (340, 650)], (196, 64, 48))
    c.ellipse(560, 540, 700, 640, (214, 168, 72))
    c.rect(610, 500, 650, 560, (90, 150, 70))
    c.ellipse(180, 250, 470, 560, (214, 164, 92))
    c.ellipse(150, 300, 230, 430, (168, 112, 58))
    c.ellipse(400, 300, 490, 440, (168, 112, 58))
    c.ellipse(250, 360, 300, 410, (40, 28, 22))
    c.ellipse(350, 360, 400, 410, (40, 28, 22))
    c.ellipse(262, 368, 282, 388, (255, 255, 255))
    c.ellipse(362, 368, 382, 388, (255, 255, 255))
    c.ellipse(300, 430, 350, 470, (60, 36, 28))
    c.poly([(455, 455), (560, 430), (500, 500)], (214, 164, 92))
    c.ellipse(700, 180, 860, 250, (255, 248, 230))
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
