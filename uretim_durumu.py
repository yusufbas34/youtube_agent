"""
Üretim duraklatma anahtarı.

Yusuf 28.12.2026'da "şu an token kullanmayacak şekilde her şeyi bekletmeye al"
dedi. Bu dosya tek bir anahtar tutar; yapay zekâ çağrısı yapan ve kendiliğinden
çalışan her yer önce buraya sorar.

DURDURULDUĞUNDA ne olur:
  - Gece zamanlayıcısı (21/22/23) ve haftalık uzun format (Pzt/Prş 20:00) hiç
    başlamaz: ne içerik üretilir, ne render, ne yükleme.
  - /tarih ve /uzuntarih gibi yapay zekâ ile içerik üreten komutlar çalışmaz,
    bunun yerine nasıl açılacağını söyleyen bir mesaj döner.
  - /uzunornek ÇALIŞMAYA DEVAM EDER: elle yazılmış senaryoyu kullandığı için
    hiçbir yapay zekâ çağrısı yapmaz, yani token yakmaz.

TEKRAR AÇMAK için iki yol var:
  1. Railway → Variables → URETIM_DURAKLATILDI = 0   (deploy gerekmez, tercih
     edilen yol)
  2. Ya da aşağıdaki VARSAYILAN değerini "0" yapıp deploy et.
"""
import os

# Ortam değişkeni yoksa bu değer geçerli olur. Şu an "1" (duraklatıldı).
VARSAYILAN = "1"

MESAJ = (
    "⏸ Üretim şu an duraklatılmış durumda (token harcamasın diye). "
    "Açmak için Railway → Variables → URETIM_DURAKLATILDI = 0."
)


def uretim_duraklatildi() -> bool:
    """Üretim duraklatılmışsa True.

    Boş bırakılmış değişken varsayılana düşer, "kapalı" sayılmaz: Railway'de
    değişken eklenip değeri boş bırakılırsa üretimin sessizce açılmasını
    istemiyoruz. Açmak için değer açıkça "0" olmalı.
    """
    deger = os.environ.get("URETIM_DURAKLATILDI", "").strip()
    if not deger:
        deger = VARSAYILAN
    return deger.lower() not in ("0", "false", "hayir", "kapali")


class UretimDuraklatildi(RuntimeError):
    """Yapay zekâ çağrısı duraklatma yüzünden yapılmadığında fırlatılır."""

    def __init__(self, mesaj: str = MESAJ):
        super().__init__(mesaj)
