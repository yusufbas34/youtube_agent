"""
YouTube küçük resmi (thumbnail) üreticisi — 1280x720.

Videonun kendi sahne illüstrasyonunu arka plan olarak kullanır, üstüne okunaklı
ve dikkat çekici bir başlık basar. Tasarım kuralları:

  - Yazı büyük ve kalın; telefonda küçücük görünen küçük resimde ilk okunan şey
    başlık olmalı, o yüzden en fazla 3 satır ve kısa kelimeler.
  - Yazının arkası koyulaştırılır (yatay gradyan), yoksa açık arka planda beyaz
    yazı kayboluyor.
  - Her harfin kalın koyu konturu var; arka plan değişse bile okunurluk düşmüyor.
  - Üstte küçük bir "kicker" satırı merak uyandırır, altta vurgu rengiyle bir
    çizgi kadrajı tamamlar.
"""
import os

from PIL import Image, ImageDraw, ImageFilter

from platform_helper import FONT_PATHS
from PIL import ImageFont

TW, TH = 1280, 720


def _font(size: int):
    for path in FONT_PATHS:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _arka_plan(visual_desc: str, accent_hex: str) -> Image.Image:
    """Videonun kendi sahne üreticisinden bir kare alıp küçük resme uyarlar."""
    try:
        from illustration_generator_wide import generate_illustration_wide
        img = generate_illustration_wide(visual_desc, accent_hex, 0)
    except Exception as e:
        print(f"  ⚠ Küçük resim arka planı üretilemedi ({e}), düz zemin kullanılıyor")
        img = Image.new("RGB", (1920, 1080), _hex_to_rgb(accent_hex))
    return img.resize((TW, TH), Image.LANCZOS)


def _konturlu_yaz(draw, xy, text, font, fill, kontur=(8, 7, 10), kalinlik=6):
    x, y = xy
    for dx in range(-kalinlik, kalinlik + 1, 2):
        for dy in range(-kalinlik, kalinlik + 1, 2):
            if dx or dy:
                draw.text((x + dx, y + dy), text, font=font, fill=kontur)
    draw.text((x, y), text, font=font, fill=fill)


def _siga(draw, text, baslangic_boyut, max_genislik):
    """Satırı verilen genişliğe sığdıran en büyük punto."""
    boyut = baslangic_boyut
    while boyut > 28:
        f = _font(boyut)
        if draw.textlength(text, font=f) <= max_genislik:
            return f
        boyut -= 4
    return _font(28)


def generate_thumbnail(content: dict, output_path: str) -> str:
    """content içindeki thumbnail_text / thumbnail_kicker ile küçük resim üretir.
    thumbnail_text yoksa başlıktan türetilir. Dönüş: dosya yolu."""
    accent_hex = content.get("accent_color", "#d97706")
    accent = _hex_to_rgb(accent_hex)

    segs = content.get("segments") or []
    visual = (segs[0].get("visual") if segs else "") or content.get("topic", "")
    img = _arka_plan(visual, accent_hex).convert("RGB")

    # Yazının arkası koyulaşsın: soldan sağa azalan bir perde.
    perde = Image.new("L", (TW, TH), 0)
    pd = ImageDraw.Draw(perde)
    for x in range(TW):
        pd.line([(x, 0), (x, TH)], fill=int(236 * max(0.0, 1.0 - (x / (TW * 0.82)) ** 1.5)))
    perde = perde.filter(ImageFilter.GaussianBlur(24))
    img = Image.composite(Image.new("RGB", (TW, TH), (10, 9, 18)), img, perde)

    draw = ImageDraw.Draw(img)
    sol = 64
    max_g = int(TW * 0.70)

    metin = content.get("thumbnail_text") or content.get("title", "")
    satirlar = [s.strip() for s in str(metin).split("\n") if s.strip()][:3]

    kicker = (content.get("thumbnail_kicker") or "").strip().upper()
    y = 96
    if kicker:
        kf = _siga(draw, kicker, 44, max_g)
        _konturlu_yaz(draw, (sol, y), kicker, kf, accent, kalinlik=4)
        y += int(kf.size * 1.5)

    # Başlık satırları: her biri kendi genişliğine göre büyütülür.
    fontlar = [_siga(draw, s, 128, max_g) for s in satirlar]
    toplam = sum(int(f.size * 1.16) for f in fontlar)
    y = max(y, (TH - toplam) // 2 + (30 if kicker else 0))
    for s, f in zip(satirlar, fontlar):
        _konturlu_yaz(draw, (sol, y), s, f, (255, 255, 255), kalinlik=7)
        y += int(f.size * 1.16)

    # Alt vurgu çizgisi
    draw.rectangle([sol, y + 14, sol + 260, y + 26], fill=accent)

    img.save(output_path, "JPEG", quality=90)
    mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"  🖼 Küçük resim hazır: {output_path} ({mb:.2f} MB)")
    return output_path
