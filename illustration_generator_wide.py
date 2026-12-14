"""
Sahne İllüstrasyon Üretici — Yatay (16:9) Sürüm
Uzun format (10dk) videolar için illustration_generator.py'nin 1920x1080
yatay kompozisyona uyarlanmış hali. Dikey (9:16) Shorts hattına dokunmaz —
tamamen ayrı bir modül, aynı görsel dil (kalın ana hat, yüzsüz karakterler,
atmosfer katmanları) ama geniş ekran için yeniden kurgulanmış sahneler.
"""
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

W, H = 1920, 1080
OUTLINE = (11, 10, 12)  # yumurta-stili: mürekkep çizgileri #0b0a0c, saf siyah değil
HEAD_SKIN = (240, 222, 196)


def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _lerp(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def _vgrad(draw, top, bottom, y0=0, y1=H):
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0))
        draw.line([(0, y), (W, y)], fill=_lerp(top, bottom, t))


def _vgrad_multi(draw, stops, y0=0, y1=H):
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0))
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if t <= p1 or i == len(stops) - 2:
                local_t = 0 if p1 == p0 else max(0, min(1, (t - p0) / (p1 - p0)))
                draw.line([(0, y), (W, y)], fill=_lerp(c0, c1, local_t))
                break


def _add_grain(img, amount=10):
    noise = Image.effect_noise((W, H), amount).convert("L")
    noisy = Image.merge("RGB", [noise, noise, noise])
    return Image.blend(img, noisy, 0.04)


def _add_vignette(img):
    vign = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vign)
    vd.ellipse([-W * 0.15, -H * 0.4, W * 1.15, H * 1.4], fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(260))
    # yumurta-stili kuralı: saf siyah yok, en koyu ton lacivert/mor
    dark = Image.new("RGB", (W, H), (11, 10, 20))
    return Image.composite(img, dark, vign)


def _cinematic_grade(img: Image.Image) -> Image.Image:
    """yumurta-stili ölçümlerine yakınlaştırma: kontrast (p95-p5 medyan ~0,62,
    aralık 0,57-0,81), sıcak ışık/soğuk gölge split-tone, saf siyah yok
    (taban lacivert/mor). Şablonların doğal parlaklık aralığı birbirinden çok
    farklı olduğu için sabit bir çarpan yerine, her sahnenin kendi p5/p95
    parlaklığını ölçüp hedef aralığa geren bir perde-germe (percentile
    stretch) kullanılıyor — böylece her şablon tutarlı bir kontrasta ulaşıyor."""
    arr = np.asarray(img).astype(np.float32) / 255.0
    lum = arr.mean(axis=2)
    p5_in, p95_in = np.percentile(lum, 5), np.percentile(lum, 95)
    target_low, target_high = 0.07, 0.80
    scale = (target_high - target_low) / max(1e-4, (p95_in - p5_in))
    arr = (arr - p5_in) * scale + target_low
    arr = np.clip(arr, 0.0, 1.0)

    # Sadece gölge tarafı soğuğa kaydırılır (rehber: "Gölgelerin rengi Lab b*
    # −9; eksi = maviye", "Gölge kahverengi değil"). Aydınlık tarafa SICAK
    # BASILMAZ — sahneler zaten sıcak renkli ve rehber "turuncu ışık turuncu
    # duvara vurmuyor", "tek renge boyanmış kare yok" diyor.
    lum2 = arr.mean(axis=2, keepdims=True)
    cool = np.array([0.08, 0.05, 0.18], dtype=np.float32)
    shadow_w = np.clip((0.5 - lum2) * 1.3, 0.0, 0.32)
    arr = arr * (1 - shadow_w) + cool * shadow_w

    floor = np.array([0.045, 0.040, 0.075], dtype=np.float32)
    arr = np.clip(arr, 0.0, 1.0)
    arr = floor + arr * (1 - floor)
    arr = np.clip(arr, 0.0, 1.0)

    out = Image.fromarray((arr * 255).astype(np.uint8), "RGB")
    return ImageEnhance.Color(out).enhance(1.12)


def _soft_layer(draw_fn, blur=40):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return layer.filter(ImageFilter.GaussianBlur(blur))


def _composite(img, layer):
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def _glow(img, cx, cy, radius, color, strength=160, blur=90):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for r in range(radius, 0, -max(4, radius // 24)):
        a = int(strength * (1 - r / radius) ** 2)
        ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (a,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return _composite(img, layer)


def _haze_hills(img, color, base_y, rnd, count=6, blur=50):
    def draw_fn(ld):
        for _ in range(count):
            cx = rnd.uniform(-150, W + 150)
            cw = rnd.uniform(420, 820)
            ch = rnd.uniform(90, 190)
            a = rnd.randint(55, 100)
            ld.ellipse([cx - cw / 2, base_y - ch, cx + cw / 2, base_y + ch], fill=color + (a,))
    return _composite(img, _soft_layer(draw_fn, blur))


def _stars(draw, rnd, count, y_max):
    for _ in range(count):
        x, y = rnd.uniform(0, W), rnd.uniform(0, y_max)
        r = rnd.uniform(0.8, 2.6)
        b = rnd.randint(170, 255)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 25)))


def _smoke(img, color, cx, base_y, rnd, columns=4, blur=55):
    def draw_fn(ld):
        for i in range(columns):
            x = cx + rnd.uniform(-140, 140) * (i + 1) / columns
            for j in range(5):
                y = base_y - j * 90 - rnd.uniform(0, 40)
                r = 60 + j * 24
                a = max(10, 90 - j * 16)
                ld.ellipse([x - r, y - r, x + r, y + r], fill=color + (a,))
    return _composite(img, _soft_layer(draw_fn, blur))


def _bird(draw, x, y, scale, color):
    draw.line([(x - scale, y), (x, y - scale * 0.6), (x + scale, y)],
              fill=color, width=max(2, int(scale * 0.18)))


def _poly(draw, pts, fill, width=6):
    draw.polygon(pts, fill=fill, outline=OUTLINE, width=width)


def _rect(draw, box, fill, width=6):
    draw.rectangle(box, fill=fill, outline=OUTLINE, width=width)


def _ellip(draw, box, fill, width=6):
    draw.ellipse(box, fill=fill, outline=OUTLINE, width=width)


def _flag(draw, x, top_y, height, color, rnd):
    draw.line([(x, top_y), (x, top_y + height)], fill=color, width=4)
    fw, fh = 50, 32
    wave = rnd.uniform(6, 14)
    draw.polygon([
        (x, top_y + 4), (x + fw, top_y + 6 - wave),
        (x + fw * 0.6, top_y + fh / 2), (x + fw, top_y + fh - wave),
        (x, top_y + fh),
    ], fill=color)


def _character(draw, x, base_y, height, cloth, rnd, with_spear=False):
    head_r = height * 0.11
    body_h = height * 0.46
    leg_h = height * 0.4
    stride = head_r * rnd.uniform(0.7, 1.4)
    shoulder_y = base_y - leg_h
    top_y = shoulder_y - body_h
    lw = max(4, int(head_r * 0.55))
    draw.line([(x - head_r * 0.5 - stride, base_y), (x - head_r * 0.5, shoulder_y)], fill=cloth, width=lw)
    draw.line([(x + head_r * 0.5 + stride, base_y), (x + head_r * 0.5, shoulder_y)], fill=cloth, width=lw)
    _poly(draw, [
        (x - head_r * 1.6, shoulder_y), (x + head_r * 1.6, shoulder_y),
        (x + head_r, top_y), (x - head_r, top_y),
    ], cloth, width=max(4, int(head_r * 0.4)))
    _ellip(draw, [x - head_r, top_y - head_r * 2.1, x + head_r, top_y + head_r * 0.1], HEAD_SKIN, width=max(4, int(head_r * 0.35)))
    if with_spear and rnd.random() < 0.7:
        spear_h = height * rnd.uniform(1.1, 1.4)
        sx = x + head_r * 1.5
        draw.line([(sx, base_y + 14), (sx, top_y - spear_h * 0.55)], fill=OUTLINE, width=5)
        _poly(draw, [(sx - 6, top_y - spear_h * 0.55), (sx + 6, top_y - spear_h * 0.55),
                     (sx, top_y - spear_h * 0.55 - 20)], (150, 150, 155), width=2)


def _camel(draw, x, base_y, scale, color):
    leg_h = scale * 0.7
    lw = max(4, int(scale * 0.1))
    for lx in (-scale * 0.4, -scale * 0.1, scale * 0.15, scale * 0.42):
        draw.line([(x + lx, base_y), (x + lx, base_y - leg_h)], fill=color, width=lw)
    body_y = base_y - leg_h
    _ellip(draw, [x - scale * 0.55, body_y - scale * 0.35, x + scale * 0.1, body_y + scale * 0.05], color, width=4)
    _poly(draw, [(x - scale * 0.05, body_y - scale * 0.1), (x + scale * 0.12, body_y - scale * 0.55),
                 (x + scale * 0.25, body_y - scale * 0.1)], color, width=3)
    draw.line([(x + scale * 0.3, body_y - scale * 0.2), (x + scale * 0.5, body_y - scale * 0.6)], fill=color, width=lw)
    _ellip(draw, [x + scale * 0.42, body_y - scale * 0.72, x + scale * 0.58, body_y - scale * 0.56], color, width=3)


# ── Şablonlar (16:9) ────────────────────────────────────────────────

def scene_castle(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (14, 8, 24)), (0.4, (60, 30, 45)), (0.58, (140, 80, 55)), (1.0, (10, 6, 10))], 0, int(H * 0.68))
    _vgrad(d, (90, 50, 40), (8, 5, 10), int(H * 0.58), H)
    moon = _lerp(accent, (255, 245, 215), 0.55)
    img = _glow(img, int(W * 0.18), int(H * 0.26), 280, moon, strength=150, blur=100)
    d = ImageDraw.Draw(img)
    d.ellipse([W * 0.18 - 80, H * 0.26 - 80, W * 0.18 + 80, H * 0.26 + 80], fill=moon)
    _stars(d, rnd, 50, int(H * 0.45))
    img = _haze_hills(img, (70, 40, 50), int(H * 0.64), rnd, count=7, blur=55)
    d = ImageDraw.Draw(img)
    base_y = int(H * 0.66)
    towers = [(0.1, 0.12, 0.18), (0.28, 0.08, 0.11), (0.45, 0.16, 0.24), (0.62, 0.09, 0.13),
              (0.78, 0.14, 0.2), (0.93, 0.1, 0.15)]
    silh = (8, 5, 12)
    window = _lerp(accent, (255, 210, 110), 0.6)
    for cx, w, h in towers:
        x = int(W * cx); tw = int(W * w); th = int(H * h)
        _rect(d, [x - tw // 2, base_y - th, x + tw // 2, base_y + 40], silh, width=7)
        _poly(d, [(x - tw // 2 - 10, base_y - th), (x + tw // 2 + 10, base_y - th),
                   (x, base_y - th - int(th * 0.4))], silh, width=6)
        for wy in range(base_y - th + 25, base_y + 20, 45):
            if rnd.random() < 0.5:
                d.rectangle([x - 6, wy, x + 6, wy + 14], fill=window)
    _flag(d, int(W * 0.45), base_y - int(H * towers[2][2]) - int(H * towers[2][2] * 0.4) - 60, 55,
          _lerp(accent, (255, 255, 255), 0.2), rnd)
    for i in range(5):
        _bird(d, rnd.uniform(W * 0.05, W * 0.95), rnd.uniform(H * 0.12, H * 0.32), 10, (20, 15, 20))
    d.rectangle([0, base_y + 20, W, H], fill=silh)
    cloths = [(170, 60, 55), (70, 90, 130), (190, 150, 70), (90, 120, 80)]
    gate_x = int(W * towers[2][0])
    for i in range(4):
        _character(d, gate_x - 100 + i * 65 + rnd.uniform(-8, 8), base_y + 30, 90 - i * 5, rnd.choice(cloths), rnd)
    return img


def scene_army(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (30, 14, 10)), (0.45, (90, 45, 20)), (1.0, (10, 6, 6))], 0, int(H * 0.5))
    _vgrad(d, (50, 25, 12), (10, 6, 6), int(H * 0.45), H)
    img = _glow(img, int(W * 0.82), int(H * 0.14), 300, _lerp(accent, (255, 210, 140), 0.4), strength=130, blur=100)
    img = _haze_hills(img, (60, 30, 20), int(H * 0.46), rnd, count=5, blur=60)
    d = ImageDraw.Draw(img)
    silh = (6, 4, 4)
    base_y = int(H * 0.72)
    cloths = [(130, 40, 35), (60, 70, 100), (120, 100, 60), (80, 90, 70), (100, 60, 90)]
    n = 30
    for i in range(n):
        x = int(W * (i / (n - 1)) + rnd.uniform(-10, 10))
        scale = rnd.uniform(0.75, 1.05)
        _character(d, x, base_y + rnd.uniform(-6, 6), 170 * scale, rnd.choice(cloths), rnd, with_spear=True)
        if i == n // 2:
            _flag(d, x + 20, base_y - 270, 55, _lerp(accent, (255, 230, 200), 0.3), rnd)
    d.rectangle([0, base_y + 14, W, H], fill=silh)
    return img


def scene_ship(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (8, 16, 32)), (0.5, (70, 70, 90)), (1.0, (150, 110, 65))], 0, int(H * 0.46))
    _vgrad(d, (60, 70, 70), (5, 12, 22), int(H * 0.46), H)
    sun = _lerp(accent, (255, 225, 160), 0.5)
    img = _glow(img, int(W * 0.5), int(H * 0.42), 280, sun, strength=150, blur=100)
    d = ImageDraw.Draw(img)
    silh = (4, 6, 10)
    base_y = int(H * 0.5)
    for row in range(5):
        y = base_y + row * 70
        pts = [(0, y)]
        for x in range(0, W + 80, 80):
            yy = y + (18 if (x // 80) % 2 == 0 else -8) + row * 4
            pts.append((x, yy))
        pts += [(W, H), (0, H)]
        shade = _lerp((5, 12, 22), (0, 0, 0), row * 0.16)
        d.polygon(pts, fill=shade)
    cx = int(W * 0.45); hull_y = base_y - 10
    _poly(d, [(cx - 190, hull_y), (cx + 190, hull_y), (cx + 135, hull_y + 70), (cx - 135, hull_y + 70)], silh, width=7)
    d.line([(cx, hull_y), (cx, hull_y - 290)], fill=silh, width=8)
    _poly(d, [(cx, hull_y - 290), (cx, hull_y - 60), (cx + 160, hull_y - 70)], silh, width=6)
    _poly(d, [(cx, hull_y - 250), (cx, hull_y - 60), (cx - 140, hull_y - 80)], silh, width=6)
    _flag(d, cx, hull_y - 290, 50, _lerp(accent, (255, 255, 255), 0.25), rnd)
    for i in range(4):
        _bird(d, rnd.uniform(W * 0.05, W * 0.95), rnd.uniform(H * 0.1, H * 0.25), 9, (10, 10, 15))
    return img


def scene_crown(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (12, 6, 20)), (0.5, (45, 15, 35)), (1.0, (18, 8, 16))], 0, H)
    cx, cy = int(W * 0.5), int(H * 0.46)
    gold = _lerp(accent, (255, 230, 150), 0.5)
    img = _glow(img, cx, cy, 420, gold, strength=130, blur=110)
    d = ImageDraw.Draw(img)
    import math
    for i in range(16):
        ang = math.radians(i * (360 / 16))
        x1, y1 = cx + 190 * math.cos(ang), cy + 190 * math.sin(ang)
        x2, y2 = cx + 560 * math.cos(ang), cy + 560 * math.sin(ang)
        d.line([(x1, y1), (x2, y2)], fill=_lerp(gold, (18, 8, 16), 0.75), width=3)
    pts = [(cx - 200, cy + 120), (cx - 200, cy - 10), (cx - 120, cy + 40), (cx - 60, cy - 120),
           (cx, cy + 10), (cx + 60, cy - 120), (cx + 120, cy + 40), (cx + 200, cy - 10), (cx + 200, cy + 120)]
    _poly(d, pts, gold, width=7)
    highlight = _lerp(gold, (255, 255, 255), 0.5)
    d.line([(cx - 190, cy + 20), (cx - 70, cy - 90)], fill=highlight, width=6)
    _rect(d, [cx - 200, cy + 120, cx + 200, cy + 170], gold, width=6)
    for px, py in [(cx - 200, cy - 10), (cx - 60, cy - 120), (cx + 60, cy - 120), (cx + 200, cy - 10)]:
        gem = _lerp(accent, (255, 80, 80), 0.5)
        _ellip(d, [px - 16, py - 16, px + 16, py + 16], gem, width=3)
        d.ellipse([px - 6, py - 10, px + 2, py - 2], fill=(255, 220, 220))
    return img


def scene_temple(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (40, 30, 55)), (0.45, (150, 95, 60)), (1.0, (230, 170, 100))], 0, int(H * 0.62))
    _vgrad(d, (90, 60, 35), (20, 15, 10), int(H * 0.5), H)
    sun = _lerp(accent, (255, 225, 170), 0.55)
    img = _glow(img, int(W * 0.5), int(H * 0.6), 280, sun, strength=160, blur=100)
    img = _haze_hills(img, (170, 120, 80), int(H * 0.64), rnd, count=6, blur=50)
    d = ImageDraw.Draw(img)
    silh = (35, 22, 16)
    lit = _lerp(silh, (255, 210, 140), 0.25)
    base_y = int(H * 0.7)
    d.rectangle([W * 0.04, base_y, W * 0.96, base_y + 36], fill=silh)
    n = 11
    for i in range(n):
        x = int(W * 0.08 + i * (W * 0.84 / (n - 1)))
        col = lit if i % 2 == 0 else silh
        d.rectangle([x - 20, base_y - 260, x + 20, base_y], fill=col)
        d.ellipse([x - 26, base_y - 280, x + 26, base_y - 242], fill=col)
    d.polygon([(W * 0.02, base_y - 260), (W * 0.98, base_y - 260), (W, base_y - 300), (0, base_y - 300)], fill=silh)
    for i in range(4):
        _bird(d, rnd.uniform(W * 0.05, W * 0.95), rnd.uniform(H * 0.1, H * 0.3), 9, (60, 40, 30))
    cloths = [(160, 55, 50), (60, 85, 125)]
    _character(d, W * 0.2, base_y + 30, 95, cloths[0], rnd)
    _character(d, W * 0.82, base_y + 30, 95, cloths[1], rnd)
    return img


def scene_desert(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (255, 200, 120)), (0.4, (255, 150, 90)), (1.0, (120, 70, 45))], 0, int(H * 0.52))
    sun = _lerp(accent, (255, 245, 210), 0.6)
    img = _glow(img, int(W * 0.5), int(H * 0.34), 280, sun, strength=170, blur=90)
    d = ImageDraw.Draw(img)
    d.ellipse([W * 0.5 - 85, H * 0.34 - 85, W * 0.5 + 85, H * 0.34 + 85], fill=sun)
    img = _haze_hills(img, (200, 130, 80), int(H * 0.5), rnd, count=7, blur=65)
    d = ImageDraw.Draw(img)
    base_y = int(H * 0.56)
    _vgrad(d, (190, 120, 70), (60, 35, 22), base_y, H)
    for row, dy in enumerate(range(0, H - base_y, 80)):
        y = base_y + dy
        shade = _lerp((160, 100, 60), (40, 22, 14), row * 0.22)
        d.polygon([(0, y + 25), (W * 0.3, y), (W * 0.7, y + 35), (W, y + 8), (W, H), (0, H)], fill=shade)
    cam_color = (30, 18, 14)
    for i, x in enumerate([W * 0.2, W * 0.35, W * 0.5, W * 0.63, W * 0.78]):
        _camel(d, x, base_y + 35 + i * 3, 100 - i * 4, cam_color)
    return img


def scene_scroll(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad(d, (30, 20, 14), (65, 42, 24), 0, H)
    candle_glow = _lerp(accent, (255, 200, 120), 0.6)
    img = _glow(img, int(W * 0.84), int(H * 0.26), 300, candle_glow, strength=140, blur=100)
    d = ImageDraw.Draw(img)
    parchment = _lerp((225, 205, 160), accent, 0.08)
    cx, cy = int(W * 0.45), int(H * 0.52)
    d.rounded_rectangle([cx - 340, cy - 200, cx + 340, cy + 200], radius=24, fill=parchment, outline=OUTLINE, width=6)
    shadow = _lerp(parchment, (0, 0, 0), 0.12)
    for i in range(6):
        y = cy - 150 + i * 50
        d.line([(cx - 280, y), (cx + 280, y)], fill=shadow, width=3)
    seal = _lerp(accent, (180, 30, 30), 0.55)
    _ellip(d, [cx + 160, cy + 100, cx + 240, cy + 180], seal, width=4)
    d.ellipse([cx + 178, cy + 118, cx + 222, cy + 162], fill="#5a1414")
    candle_x, candle_y = int(W * 0.85), int(H * 0.3)
    _rect(d, [candle_x - 14, candle_y, candle_x + 14, candle_y + 80], (235, 225, 200), width=4)
    _poly(d, [(candle_x - 3, candle_y - 22), (candle_x + 3, candle_y - 22), (candle_x, candle_y - 44)], (255, 200, 90), width=2)
    return img


def scene_fire(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (15, 8, 10)), (0.55, (60, 20, 12)), (1.0, (15, 6, 4))], 0, int(H * 0.58))
    _vgrad(d, (40, 15, 10), (8, 4, 4), int(H * 0.5), H)
    fire = _lerp(accent, (255, 120, 30), 0.65)
    img = _glow(img, int(W * 0.22), int(H * 0.6), 280, fire, strength=200, blur=75)
    img = _glow(img, int(W * 0.55), int(H * 0.64), 240, fire, strength=180, blur=75)
    img = _glow(img, int(W * 0.82), int(H * 0.6), 220, fire, strength=170, blur=75)
    img = _smoke(img, (40, 35, 35), int(W * 0.5), int(H * 0.45), rnd, columns=5, blur=60)
    d = ImageDraw.Draw(img)
    silh = (10, 6, 6)
    base_y = int(H * 0.6)
    buildings = [(0.08, 0.14, 0.2), (0.25, 0.1, 0.14), (0.4, 0.16, 0.26), (0.55, 0.1, 0.16),
                 (0.7, 0.14, 0.22), (0.85, 0.09, 0.14), (0.97, 0.08, 0.1)]
    for cx, w, h in buildings:
        x = int(W * cx); bw = int(W * w); bh = int(H * h)
        _rect(d, [x - bw // 2, base_y - bh, x + bw // 2, base_y + 30], silh, width=6)
    rnd2 = random.Random(3)
    for _ in range(24):
        fx = rnd2.uniform(W * 0.1, W * 0.9)
        fh = rnd2.uniform(30, 85)
        flame = _lerp(fire, (255, 220, 120), rnd2.uniform(0, 0.4))
        _poly(d, [(fx - 10, base_y + 20), (fx + 10, base_y + 20), (fx, base_y + 20 - fh)], flame, width=2)
    d.rectangle([0, base_y + 20, W, H], fill=silh)
    cloths = [(90, 55, 50), (70, 65, 95), (120, 95, 60)]
    for i, cx2 in enumerate([W * 0.15, W * 0.4, W * 0.65, W * 0.88]):
        _character(d, cx2 + rnd.uniform(-15, 15), base_y + 28, 85, cloths[i % len(cloths)], rnd)
    return img


def scene_abstract(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    bg1, bg2 = (10, 10, 20), (30, 15, 10)
    _vgrad(d, bg1, bg2, 0, H)
    cx, cy = int(W * 0.5), int(H * 0.5)
    for radius in range(520, 0, -20):
        ratio = 1 - radius / 520
        col = _lerp(bg2, accent, ratio * 0.55)
        d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=col)
    import math
    for i in range(40):
        ang = math.radians(i * 9 + rnd.uniform(-3, 3))
        r1, r2 = 280, rnd.uniform(560, 760)
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        x2, y2 = cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)
        d.line([(x1, y1), (x2, y2)], fill=_lerp(accent, bg1, 0.5), width=2)
    for _ in range(50):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = rnd.uniform(1, 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=_lerp(accent, (255, 255, 255), 0.6))
    return img


TEMPLATES = {
    "castle":   scene_castle,
    "army":     scene_army,
    "ship":     scene_ship,
    "crown":    scene_crown,
    "temple":   scene_temple,
    "desert":   scene_desert,
    "scroll":   scene_scroll,
    "fire":     scene_fire,
    "abstract": scene_abstract,
}

KEYWORDS = {
    "castle":   ["castle", "fortress", "wall", "siege", "gate", "palace", "citadel"],
    "army":     ["army", "soldier", "battle", "war", "march", "troops", "warrior", "spear", "sword", "combat"],
    "ship":     ["ship", "sea", "ocean", "naval", "fleet", "sail", "voyage", "harbor", "boat"],
    "crown":    ["king", "queen", "emperor", "sultan", "throne", "crown", "royal", "ruler", "dynasty"],
    "temple":   ["temple", "ancient", "rome", "greek", "column", "ruins", "civilization", "empire"],
    "desert":   ["desert", "caravan", "camel", "dune", "sahara", "trade route", "silk road", "oasis"],
    "scroll":   ["treaty", "document", "scroll", "map", "letter", "diplomacy", "agreement", "decree", "law",
                 "manuscript", "charter"],
    "fire":     ["fire", "burn", "destruction", "ruin", "flame", "smoke", "sack", "raid", "plunder"],
}


def pick_template(visual_desc: str, seg_idx: int = 0) -> str:
    text = (visual_desc or "").lower()
    for key, words in KEYWORDS.items():
        if any(w in text for w in words):
            return key
    order = list(TEMPLATES.keys())
    return order[seg_idx % len(order)]


def generate_illustration_wide(visual_desc: str, accent_hex: str, seg_idx: int = 0) -> Image.Image:
    """Segment açıklamasına göre 1920x1080 (16:9) bir illüstrasyon sahnesi üretir."""
    accent = hex_to_rgb(accent_hex)
    key = pick_template(visual_desc, seg_idx)
    rnd = random.Random(hash((visual_desc or "", seg_idx, "wide")) & 0xFFFFFFFF)
    img = TEMPLATES[key](accent, rnd)
    img = _cinematic_grade(img)
    img = _add_vignette(img)
    img = _add_grain(img)
    return img
