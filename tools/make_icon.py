#!/usr/bin/env python3
"""Generate nokk.ico: a flat red N on black, several sizes (DIB for <=128, PNG for 256).

Run from the project folder:  python3 tools/make_icon.py nokk.ico
"""
import struct
import sys
import zlib

BG = (11, 11, 11, 255)
EDGE = (200, 16, 46, 255)
RED = (200, 16, 46, 255)
RED_HI = (224, 27, 54, 255)
SIZES = [16, 24, 32, 48, 64, 128, 256]


def tile_kind(px, py, n, radius):
    """0 = transparent, 1 = fill, 2 = border pixel (rounded square tile)."""
    if px < 0 or py < 0 or px >= n or py >= n:
        return 0
    cx = min(max(px, radius), n - radius)
    cy = min(max(py, radius), n - radius)
    dx = px - cx
    dy = py - cy
    d2 = dx * dx + dy * dy
    if d2 > radius * radius:
        return 0
    if d2 > (radius - 1.6) ** 2:
        return 2
    return 1


def sample(u, v):
    """Color at normalized (u, v) in [0, 1] of the 256-point design space."""
    kind = tile_kind(u * 256.0, v * 256.0, 256, 44.0)
    if kind == 0:
        return (0, 0, 0, 0)
    if kind == 2:
        return EDGE
    x0, x1 = 72.0, 184.0
    y0, y1 = 58.0, 198.0
    stem = 34.0
    x = u * 256.0
    y = v * 256.0
    if y0 <= y <= y1:
        if x0 <= x <= x0 + stem or x1 - stem <= x <= x1:
            return RED
    t = (y - y0) / (y1 - y0)
    if 0.0 <= t <= 1.0:
        cx = (x0 + stem * 0.5) + t * ((x1 - stem * 0.5) - (x0 + stem * 0.5))
        if abs(x - cx) <= stem * 0.5:
            return RED_HI if x > cx else RED
    return BG


def render(size):
    ss = 4
    out = bytearray(size * size * 4)
    for py in range(size):
        for px in range(size):
            r = g = b = a = 0.0
            for sy in range(ss):
                for sx in range(ss):
                    u = (px + (sx + 0.5) / ss) / size
                    v = (py + (sy + 0.5) / ss) / size
                    c = sample(u, v)
                    af = c[3] / 255.0
                    r += c[0] * af
                    g += c[1] * af
                    b += c[2] * af
                    a += c[3]
            base = (py * size + px) * 4
            if a <= 0.0:
                continue
            div = a / 255.0
            out[base] = int(round(r / div))
            out[base + 1] = int(round(g / div))
            out[base + 2] = int(round(b / div))
            out[base + 3] = 255
    return out


def dib(rgba, size):
    # BITMAPINFOHEADER (height doubled) + BGRA bottom-up rows + empty AND mask.
    hdr = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, size * size * 4, 0, 0, 0, 0)
    pixels = bytearray()
    for y in range(size - 1, -1, -1):
        for x in range(size):
            i = (y * size + x) * 4
            r, g, b, a = rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]
            pixels += bytes((b, g, r, a))
    mask_stride = ((size + 31) // 32) * 4
    return hdr + bytes(pixels) + bytes(mask_stride * size)


def png(rgba, size):
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        raw += rgba[y * size * 4:(y + 1) * size * 4]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main(out_path):
    images = []
    for size in SIZES:
        rgba = render(size)
        data = png(rgba, size) if size >= 256 else dib(rgba, size)
        images.append((size, data))
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = bytearray()
    payload = bytearray()
    for size, data in images:
        wh = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", wh, wh, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
        payload += data
    with open(out_path, "wb") as f:
        f.write(header + entries + payload)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "nokk.ico")
