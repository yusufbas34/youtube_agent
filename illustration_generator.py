"""
Sahne İllüstrasyon Üretici
Stok görsel/video aramasının yerini alır — tamamen yerelde, PIL ile
çizilen düz-tasarım (flat illustration) sahneler üretir. Dış API
gerektirmez, dolayısıyla "alakasız görsel geldi" / "görsel gelmiyor"
sorunlarının kök nedenini (stok arama güvenilmezliği) ortadan kaldırır.

v2: çok-durak gradyanlar, atmosfer katmanları (sis/bulut/toz, ay/güneş
parıltısı, yıldızlar), daha ayrıntılı insan/hayvan siluetleri, bayrak
ve duman efektleriyle sahnelere derinlik ve gerçekçilik katar.

v3: kalın siyah ana hat (ink outline) ve yüzsüz/yuvarlak başlı, renkli
kıyafetli basit insan figürleriyle "düz-vektör çizgi film" hissi verir
(referans: AI üretimi anlatı tarzı YouTube tarih kanalları).
"""
import random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


def hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _lerp(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


# Çizgi film / flat-vector hissi için kalın siyah ana hat (ink outline)
OUTLINE = (18, 15, 14)


def _poly(draw, pts, fill, width=6):
    draw.polygon(pts, fill=fill, outline=OUTLINE, width=width)


def _rect(draw, box, fill, width=6):
    draw.rectangle(box, fill=fill, outline=OUTLINE, width=width)


def _ellip(draw, box, fill, width=6):
    draw.ellipse(box, fill=fill, outline=OUTLINE, width=width)


def _vgrad(draw, top, bottom, y0=0, y1=H):
    """İki durak arası düz gradyan."""
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0))
        draw.line([(0, y), (W, y)], fill=_lerp(top, bottom, t))


def _vgrad_multi(draw, stops, y0=0, y1=H):
    """Çok durak gradyan: stops = [(0.0, renk), (0.4, renk), (1.0, renk), ...]"""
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
    vd.ellipse([-W * 0.3, -H * 0.2, W * 1.3, H * 1.1], fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(img, dark, vign)


# ── Atmosfer / ışık katmanları ─────────────────────────────────────

def _soft_layer(draw_fn, blur=40):
    """Yarı saydam şekilleri ayrı katmanda çizip blurlar; derinlik hissi verir."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return layer.filter(ImageFilter.GaussianBlur(blur))


def _composite(img, layer):
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def _glow(img, cx, cy, radius, color, strength=160, blur=90):
    """Güneş/ay/ışık parıltısı — radyal yumuşak ışık."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for r in range(radius, 0, -max(4, radius // 24)):
        a = int(strength * (1 - r / radius) ** 2)
        ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (a,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return _composite(img, layer)


def _haze_hills(img, color, base_y, rnd, count=6, blur=45):
    """Ufukta sisli/puslu tepeler — atmosferik perspektif."""
    def draw_fn(ld):
        for _ in range(count):
            cx = rnd.uniform(-100, W + 100)
            cw = rnd.uniform(320, 640)
            ch = rnd.uniform(90, 200)
            a = rnd.randint(55, 100)
            ld.ellipse([cx - cw / 2, base_y - ch, cx + cw / 2, base_y + ch], fill=color + (a,))
    return _composite(img, _soft_layer(draw_fn, blur))


def _clouds(img, color, y_max, rnd, count=5, blur=55):
    def draw_fn(ld):
        for _ in range(count):
            cx = rnd.uniform(0, W)
            cy = rnd.uniform(H * 0.04, y_max)
            cw = rnd.uniform(260, 520)
            ch = cw * rnd.uniform(0.18, 0.3)
            a = rnd.randint(40, 90)
            ld.ellipse([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], fill=color + (a,))
    return _composite(img, _soft_layer(draw_fn, blur))


def _stars(draw, rnd, count, y_max):
    for _ in range(count):
        x, y = rnd.uniform(0, W), rnd.uniform(0, y_max)
        r = rnd.uniform(0.8, 2.6)
        b = rnd.randint(170, 255)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 25)))


def _smoke(img, color, cx, base_y, rnd, columns=3, blur=50):
    def draw_fn(ld):
        for i in range(columns):
            x = cx + rnd.uniform(-90, 90) * (i + 1) / columns
            for j in range(5):
                y = base_y - j * 90 - rnd.uniform(0, 40)
                r = 60 + j * 22
                a = max(10, 90 - j * 16)
                ld.ellipse([x - r, y - r, x + r, y + r], fill=color + (a,))
    return _composite(img, _soft_layer(draw_fn, blur))


def _bird(draw, x, y, scale, color):
    draw.line([(x - scale, y), (x, y - scale * 0.6), (x + scale, y)],
              fill=color, width=max(2, int(scale * 0.18)))


def _flag(draw, x, top_y, height, color, rnd):
    """Kule/gemi direğine takılan, dalgalanan bayrak."""
    draw.line([(x, top_y), (x, top_y + height)], fill=color, width=4)
    fw, fh = 46, 30
    wave = rnd.uniform(6, 14)
    draw.polygon([
        (x, top_y + 4), (x + fw, top_y + 6 - wave),
        (x + fw * 0.6, top_y + fh / 2), (x + fw, top_y + fh - wave),
        (x, top_y + fh),
    ], fill=color)


HEAD_SKIN = (240, 222, 196)


def _character(draw, x, base_y, height, cloth_color, rnd, with_spear=False, hat=None):
    """Yüzsüz, yuvarlak başlı, kalın ana hatlı basit insan figürü
    (düz-vektör çizgi film tarzı — referans: yazlık sinema sahneleri)."""
    head_r = height * 0.11
    body_h = height * 0.46
    leg_h = height * 0.40
    stride = head_r * rnd.uniform(0.7, 1.4)
    shoulder_y = base_y - leg_h
    top_y = shoulder_y - body_h
    lw = max(4, int(head_r * 0.55))
    draw.line([(x - head_r * 0.5 - stride, base_y), (x - head_r * 0.5, shoulder_y)],
              fill=OUTLINE, width=lw + 2)
    draw.line([(x + head_r * 0.5 + stride, base_y), (x + head_r * 0.5, shoulder_y)],
              fill=OUTLINE, width=lw + 2)
    draw.line([(x - head_r * 0.5 - stride, base_y), (x - head_r * 0.5, shoulder_y)],
              fill=cloth_color, width=lw)
    draw.line([(x + head_r * 0.5 + stride, base_y), (x + head_r * 0.5, shoulder_y)],
              fill=cloth_color, width=lw)
    _poly(draw, [
        (x - head_r * 1.6, shoulder_y), (x + head_r * 1.6, shoulder_y),
        (x + head_r * 1.0, top_y), (x - head_r * 1.0, top_y),
    ], cloth_color, width=max(4, int(head_r * 0.4)))
    _ellip(draw, [x - head_r, top_y - head_r * 2.1, x + head_r, top_y + head_r * 0.1],
           HEAD_SKIN, width=max(4, int(head_r * 0.35)))
    if hat:
        hat_y = top_y - head_r * 1.9
        _poly(draw, [(x - head_r * 1.1, hat_y + head_r * 0.7), (x + head_r * 1.1, hat_y + head_r * 0.7),
                      (x + head_r * 0.7, hat_y), (x - head_r * 0.7, hat_y)], hat, width=3)
    if with_spear and rnd.random() < 0.7:
        spear_h = height * rnd.uniform(1.1, 1.4)
        sx = x + head_r * 1.5
        draw.line([(sx, base_y + 14), (sx, top_y - spear_h * 0.55)], fill=OUTLINE, width=5)
        _poly(draw, [(sx - 6, top_y - spear_h * 0.55), (sx + 6, top_y - spear_h * 0.55),
                      (sx, top_y - spear_h * 0.55 - 20)], (150, 150, 155), width=2)


def _camel(draw, x, base_y, scale, color):
    """Basit kervan/deve siluet."""
    leg_h = scale * 0.7
    lw = max(4, int(scale * 0.1))
    for lx in (-scale * 0.4, -scale * 0.1, scale * 0.15, scale * 0.42):
        draw.line([(x + lx, base_y), (x + lx, base_y - leg_h)], fill=OUTLINE, width=lw + 2)
        draw.line([(x + lx, base_y), (x + lx, base_y - leg_h)], fill=color, width=lw)
    body_y = base_y - leg_h
    _ellip(draw, [x - scale * 0.55, body_y - scale * 0.35, x + scale * 0.1, body_y + scale * 0.05],
           color, width=4)
    _poly(draw, [(x - scale * 0.05, body_y - scale * 0.1), (x + scale * 0.12, body_y - scale * 0.55),
                  (x + scale * 0.25, body_y - scale * 0.1)], color, width=3)
    draw.line([(x + scale * 0.3, body_y - scale * 0.2), (x + scale * 0.5, body_y - scale * 0.6)],
               fill=OUTLINE, width=lw + 2)
    draw.line([(x + scale * 0.3, body_y - scale * 0.2), (x + scale * 0.5, body_y - scale * 0.6)],
               fill=color, width=lw)
    _ellip(draw, [x + scale * 0.42, body_y - scale * 0.72, x + scale * 0.58, body_y - scale * 0.56],
           color, width=3)


# ── Şablonlar ────────────────────────────────────────────────────

def scene_castle(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [
        (0.0, (14, 8, 24)), (0.45, (60, 30, 45)), (0.62, (140, 80, 55)), (1.0, (10, 6, 10)),
    ], 0, int(H * 0.64))
    _vgrad(d, (90, 50, 40), (8, 5, 10), int(H * 0.55), H)
    moon = _lerp(accent, (255, 245, 215), 0.55)
    img = _glow(img, int(W * 0.5), int(H * 0.26), 340, moon, strength=150, blur=110)
    d = ImageDraw.Draw(img)
    d.ellipse([W * 0.5 - 95, H * 0.26 - 95, W * 0.5 + 95, H * 0.26 + 95], fill=moon)
    _stars(d, rnd, 45, int(H * 0.4))
    img = _haze_hills(img, (70, 40, 50), int(H * 0.60), rnd, count=5, blur=50)
    d = ImageDraw.Draw(img)
    base_y = int(H * 0.62)
    towers = [(0.08, 0.20, 0.16), (0.30, 0.12, 0.10), (0.50, 0.26, 0.20),
              (0.70, 0.14, 0.11), (0.92, 0.22, 0.17)]
    silh = (8, 5, 12)
    window = _lerp(accent, (255, 210, 110), 0.6)
    for cx, w, h in towers:
        x = int(W * cx); tw = int(W * w); th = int(H * h)
        _rect(d, [x - tw // 2, base_y - th, x + tw // 2, base_y + 40], silh, width=7)
        _poly(d, [(x - tw // 2 - 10, base_y - th), (x + tw // 2 + 10, base_y - th),
                    (x, base_y - th - int(th * 0.35))], silh, width=6)
        for wy in range(base_y - th + 30, base_y + 20, 55):
            if rnd.random() < 0.5:
                d.rectangle([x - 6, wy, x + 6, wy + 16], fill=window)
    _flag(d, int(W * 0.5), base_y - int(H * towers[2][2]) - int(H * towers[2][2] * 0.35) - 70, 60,
          _lerp(accent, (255, 255, 255), 0.2), rnd)
    for i in range(4):
        _bird(d, rnd.uniform(W * 0.1, W * 0.9), rnd.uniform(H * 0.12, H * 0.3), 10, (20, 15, 20))
    d.rectangle([0, base_y + 20, W, H], fill=silh)
    cloth_choices = [(170, 60, 55), (70, 90, 130), (190, 150, 70), (90, 120, 80)]
    gate_x = int(W * towers[2][0])
    for i in range(4):
        cx2 = gate_x - 90 + i * 60 + rnd.uniform(-8, 8)
        _character(d, cx2, base_y + 32, 95 - i * 6, rnd.choice(cloth_choices), rnd)
    return img


def scene_army(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [
        (0.0, (30, 14, 10)), (0.5, (90, 45, 20)), (1.0, (10, 6, 6)),
    ], 0, int(H * 0.55))
    _vgrad(d, (50, 25, 12), (10, 6, 6), int(H * 0.5), H)
    img = _glow(img, int(W * 0.78), int(H * 0.16), 260, _lerp(accent, (255, 210, 140), 0.4), strength=130, blur=90)
    img = _haze_hills(img, (60, 30, 20), int(H * 0.52), rnd, count=4, blur=55)
    img = _haze_hills(img, (160, 110, 70), int(H * 0.70), rnd, count=10, blur=35)
    d = ImageDraw.Draw(img)
    silh = (6, 4, 4)
    base_y = int(H * 0.74)
    flag_color = _lerp(accent, (255, 230, 200), 0.3)
    cloth_choices = [(130, 40, 35), (60, 70, 100), (120, 100, 60), (80, 90, 70), (100, 60, 90)]
    for i in range(22):
        x = int(W * (i / 21) + rnd.uniform(-16, 16))
        scale = rnd.uniform(0.85, 1.15)
        _character(d, x, base_y + rnd.uniform(-6, 6), 190 * scale, rnd.choice(cloth_choices), rnd, with_spear=True)
        if i == 11:
            _flag(d, x + 20, base_y - 300, 60, flag_color, rnd)
    d.rectangle([0, base_y + 14, W, H], fill=silh)
    return img


def scene_ship(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [
        (0.0, (8, 16, 32)), (0.55, (70, 70, 90)), (1.0, (150, 110, 65)),
    ], 0, int(H * 0.5))
    _vgrad(d, (60, 70, 70), (5, 12, 22), int(H * 0.5), H)
    sun = _lerp(accent, (255, 225, 160), 0.5)
    img = _glow(img, int(W * 0.5), int(H * 0.46), 300, sun, strength=150, blur=100)
    img = _clouds(img, (230, 220, 210), H * 0.3, rnd, count=4, blur=50)
    d = ImageDraw.Draw(img)
    silh = (4, 6, 10)
    base_y = int(H * 0.56)
    d.rectangle([W * 0.45, base_y - 4, W * 0.55, base_y + 6], fill=_lerp(sun, (255, 255, 255), 0.4))
    for row in range(5):
        y = base_y + row * 62
        pts = [(0, y)]
        for x in range(0, W + 60, 60):
            yy = y + (18 if (x // 60) % 2 == 0 else -8) + row * 4
            pts.append((x, yy))
        pts += [(W, H), (0, H)]
        shade = _lerp((5, 12, 22), (0, 0, 0), row * 0.16)
        d.polygon(pts, fill=shade)
        for x in range(0, W, 120):
            d.line([(x, y + 4), (x + 50, y - 2)], fill=_lerp(shade, (255, 255, 255), 0.12), width=2)
    cx = int(W * 0.5); hull_y = base_y - 10
    _poly(d, [(cx - 170, hull_y), (cx + 170, hull_y), (cx + 120, hull_y + 70),
                (cx - 120, hull_y + 70)], silh, width=7)
    d.line([(cx, hull_y), (cx, hull_y - 300)], fill=silh, width=8)
    _poly(d, [(cx, hull_y - 300), (cx, hull_y - 60), (cx + 150, hull_y - 70)], silh, width=6)
    _poly(d, [(cx, hull_y - 260), (cx, hull_y - 60), (cx - 130, hull_y - 80)], silh, width=6)
    _flag(d, cx, hull_y - 300, 50, _lerp(accent, (255, 255, 255), 0.25), rnd)
    for i in range(3):
        _bird(d, rnd.uniform(W * 0.1, W * 0.9), rnd.uniform(H * 0.1, H * 0.25), 9, (10, 10, 15))
    return img


def scene_crown(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (12, 6, 20)), (0.5, (45, 15, 35)), (1.0, (18, 8, 16))], 0, H)
    cx, cy = W // 2, int(H * 0.42)
    gold = _lerp(accent, (255, 230, 150), 0.5)
    img = _glow(img, cx, cy, 420, gold, strength=130, blur=110)
    d = ImageDraw.Draw(img)
    for i in range(14):
        ang = i * (360 / 14)
        import math
        rad = math.radians(ang)
        x1, y1 = cx + 180 * math.cos(rad), cy + 180 * math.sin(rad)
        x2, y2 = cx + 520 * math.cos(rad), cy + 520 * math.sin(rad)
        d.line([(x1, y1), (x2, y2)], fill=_lerp(gold, (18, 8, 16), 0.75), width=3)
    pts = [(cx - 200, cy + 120), (cx - 200, cy - 10), (cx - 120, cy + 40), (cx - 60, cy - 120),
           (cx, cy + 10), (cx + 60, cy - 120), (cx + 120, cy + 40), (cx + 200, cy - 10),
           (cx + 200, cy + 120)]
    _poly(d, pts, gold, width=7)
    highlight = _lerp(gold, (255, 255, 255), 0.5)
    d.line([(cx - 190, cy + 20), (cx - 70, cy - 90)], fill=highlight, width=6)
    _rect(d, [cx - 200, cy + 120, cx + 200, cy + 170], gold, width=6)
    for px, py in [(cx - 200, cy - 10), (cx - 60, cy - 120), (cx + 60, cy - 120), (cx + 200, cy - 10)]:
        gem = _lerp(accent, (255, 80, 80), 0.5)
        _ellip(d, [px - 16, py - 16, px + 16, py + 16], gem, width=3)
        d.ellipse([px - 6, py - 10, px + 2, py - 2], fill=(255, 220, 220))
    refl = _lerp((18, 8, 16), gold, 0.18)
    d.polygon([(cx - 200, cy + 190), (cx + 200, cy + 190), (cx + 160, cy + 280), (cx - 160, cy + 280)], fill=refl)
    return img


def scene_temple(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [
        (0.0, (40, 30, 55)), (0.5, (150, 95, 60)), (1.0, (230, 170, 100)),
    ], 0, int(H * 0.58))
    _vgrad(d, (90, 60, 35), (20, 15, 10), int(H * 0.5), H)
    sun = _lerp(accent, (255, 225, 170), 0.55)
    img = _glow(img, int(W * 0.5), int(H * 0.56), 260, sun, strength=160, blur=90)
    img = _haze_hills(img, (170, 120, 80), int(H * 0.60), rnd, count=5, blur=45)
    d = ImageDraw.Draw(img)
    silh = (35, 22, 16)
    lit = _lerp(silh, (255, 210, 140), 0.25)
    base_y = int(H * 0.66)
    _rect(d, [W * 0.1, base_y, W * 0.9, base_y + 36], silh, width=6)
    n = 7
    for i in range(n):
        x = int(W * 0.14 + i * (W * 0.72 / (n - 1)))
        col = lit if i % 2 == 0 else silh
        _rect(d, [x - 20, base_y - 280, x + 20, base_y], col, width=4)
        _ellip(d, [x - 26, base_y - 300, x + 26, base_y - 260], col, width=4)
    _poly(d, [(W * 0.08, base_y - 280), (W * 0.92, base_y - 280),
                (W * 0.96, base_y - 320), (W * 0.04, base_y - 320)], silh, width=6)
    for i in range(3):
        _bird(d, rnd.uniform(W * 0.1, W * 0.9), rnd.uniform(H * 0.1, H * 0.3), 9, (60, 40, 30))
    cloth_choices = [(160, 55, 50), (60, 85, 125), (170, 140, 65)]
    _character(d, W * 0.28, base_y + 30, 100, rnd.choice(cloth_choices), rnd)
    _character(d, W * 0.74, base_y + 34, 95, rnd.choice(cloth_choices), rnd)
    return img


def scene_desert(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [
        (0.0, (255, 200, 120)), (0.45, (255, 150, 90)), (1.0, (120, 70, 45)),
    ], 0, int(H * 0.55))
    sun = _lerp(accent, (255, 245, 210), 0.6)
    img = _glow(img, int(W * 0.5), int(H * 0.38), 260, sun, strength=170, blur=80)
    d = ImageDraw.Draw(img)
    d.ellipse([W * 0.5 - 90, H * 0.38 - 90, W * 0.5 + 90, H * 0.38 + 90], fill=sun)
    img = _haze_hills(img, (200, 130, 80), int(H * 0.55), rnd, count=6, blur=60)
    d = ImageDraw.Draw(img)
    base_y = int(H * 0.60)
    _vgrad(d, (190, 120, 70), (60, 35, 22), base_y, H)
    for row, dy in enumerate(range(0, H - base_y, 90)):
        y = base_y + dy
        shade = _lerp((160, 100, 60), (40, 22, 14), row * 0.22)
        d.polygon([(0, y + 30), (W * 0.3, y), (W * 0.7, y + 40), (W, y + 10), (W, H), (0, H)], fill=shade)
    cam_color = (30, 18, 14)
    for i, x in enumerate([W * 0.3, W * 0.45, W * 0.6, W * 0.73]):
        _camel(d, x, base_y + 40 + i * 4, 110 - i * 6, cam_color)
    return img


def scene_scroll(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad(d, (30, 20, 14), (65, 42, 24), 0, H)
    candle_glow = _lerp(accent, (255, 200, 120), 0.6)
    img = _glow(img, int(W * 0.78), int(H * 0.30), 300, candle_glow, strength=140, blur=100)
    d = ImageDraw.Draw(img)
    parchment = _lerp((225, 205, 160), accent, 0.08)
    cx, cy = int(W * 0.5), int(H * 0.52)
    d.rounded_rectangle([cx - 320, cy - 220, cx + 320, cy + 220], radius=24, fill=parchment,
                         outline=OUTLINE, width=6)
    shadow = _lerp(parchment, (0, 0, 0), 0.12)
    for i in range(6):
        y = cy - 170 + i * 55
        d.line([(cx - 260, y), (cx + 260, y)], fill=shadow, width=3)
    _ellip(d, [cx - 340, cy - 230, cx - 260, cy + 230], _lerp(parchment, (0, 0, 0), 0.25), width=5)
    _ellip(d, [cx + 260, cy - 230, cx + 340, cy + 230], _lerp(parchment, (0, 0, 0), 0.25), width=5)
    seal = _lerp(accent, (180, 30, 30), 0.55)
    _ellip(d, [cx + 150, cy + 120, cx + 230, cy + 200], seal, width=4)
    d.ellipse([cx + 168, cy + 138, cx + 212, cy + 182], fill=_lerp(seal, (0, 0, 0), 0.2))
    qx, qy = cx - 260, cy + 260
    d.line([(qx, qy), (qx + 90, qy - 160)], fill=(20, 15, 10), width=6)
    _poly(d, [(qx + 90, qy - 160), (qx + 102, qy - 150), (qx + 78, qy - 142)], (230, 230, 220), width=2)
    candle_x, candle_y = int(W * 0.8), int(H * 0.34)
    _rect(d, [candle_x - 14, candle_y, candle_x + 14, candle_y + 90], (235, 225, 200), width=4)
    _poly(d, [(candle_x - 3, candle_y - 22), (candle_x + 3, candle_y - 22), (candle_x, candle_y - 44)],
              (255, 200, 90), width=2)
    return img


def scene_fire(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    _vgrad_multi(d, [(0.0, (15, 8, 10)), (0.6, (60, 20, 12)), (1.0, (15, 6, 4))], 0, int(H * 0.62))
    _vgrad(d, (40, 15, 10), (8, 4, 4), int(H * 0.55), H)
    fire = _lerp(accent, (255, 120, 30), 0.65)
    img = _glow(img, int(W * 0.3), int(H * 0.64), 260, fire, strength=200, blur=70)
    img = _glow(img, int(W * 0.7), int(H * 0.68), 220, fire, strength=180, blur=70)
    img = _smoke(img, (40, 35, 35), int(W * 0.5), int(H * 0.5), rnd, columns=4, blur=55)
    d = ImageDraw.Draw(img)
    silh = (10, 6, 6)
    base_y = int(H * 0.64)
    buildings = [(0.12, 0.18, 0.22), (0.35, 0.14, 0.14), (0.55, 0.20, 0.26), (0.78, 0.15, 0.17), (0.95, 0.12, 0.12)]
    for cx, w, h in buildings:
        x = int(W * cx); bw = int(W * w); bh = int(H * h)
        _rect(d, [x - bw // 2, base_y - bh, x + bw // 2, base_y + 30], silh, width=6)
    rnd2 = random.Random(3)
    for _ in range(18):
        fx = rnd2.uniform(W * 0.15, W * 0.85)
        fh = rnd2.uniform(30, 90)
        flame = _lerp(fire, (255, 220, 120), rnd2.uniform(0, 0.4))
        _poly(d, [(fx - 10, base_y + 20), (fx + 10, base_y + 20), (fx, base_y + 20 - fh)], flame, width=2)
    d.rectangle([0, base_y + 20, W, H], fill=silh)
    cloth_choices = [(90, 55, 50), (70, 65, 95), (120, 95, 60)]
    for i, cx2 in enumerate([W * 0.22, W * 0.5, W * 0.82]):
        _character(d, cx2 + rnd.uniform(-20, 20), base_y + 30, 90, rnd.choice(cloth_choices), rnd)
    return img


def scene_abstract(accent, rnd):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    bg1, bg2 = (10, 10, 20), (30, 15, 10)
    _vgrad(d, bg1, bg2, 0, H)
    cx, cy = W // 2, int(H * 0.38)
    for radius in range(560, 0, -24):
        ratio = 1 - radius / 560
        col = _lerp(bg2, accent, ratio * 0.55)
        d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=col)
    import math
    for i in range(36):
        ang = math.radians(i * 10 + rnd.uniform(-3, 3))
        r1, r2 = 300, rnd.uniform(520, 640)
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        x2, y2 = cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)
        d.line([(x1, y1), (x2, y2)], fill=_lerp(accent, bg1, 0.5), width=2)
    for _ in range(40):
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


def generate_illustration(visual_desc: str, accent_hex: str, seg_idx: int = 0) -> Image.Image:
    """Segment açıklamasına göre bir illüstrasyon sahnesi üretir."""
    accent = hex_to_rgb(accent_hex)
    key = pick_template(visual_desc, seg_idx)
    rnd = random.Random(hash((visual_desc or "", seg_idx)) & 0xFFFFFFFF)
    img = TEMPLATES[key](accent, rnd)
    img = _add_vignette(img)
    img = _add_grain(img)
    return img
