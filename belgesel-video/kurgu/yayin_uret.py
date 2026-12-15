"""yayin.json: YouTube başlık, açıklama (kaynaklar + görsel künyeleri), etiketler."""
import json, os
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
z = json.load(open(f"{KOK}/src/kurgu/zaman.json"))
kunye = json.load(open(f"{KOK}/gorseller/kunye.json"))
kullanilan = sorted({c["kaynak"] for c in z["cekimler"] if c["tur"] == "resim"})
bolum = []
for b, ad in [(1.0, "Mart 1985, Tahran"), (27.3, "Bir gemi, bir fırtına, bir fener"), (44.4, "Ertuğrul Fırkateyni"),
              (122.8, "Yokohama, 1890"), (172.3, "Tayfun"), (215.6, "Kaşinozaki kayalıkları"),
              (246.2, "Ōshima köylüleri"), (322.2, "Eve dönüş"), (394.8, "95 yıl sonra: Tahran"),
              (450.1, "Son uçak"), (486.8, "Bugün")]:
    bolum.append(f"{int(b // 60)}:{int(b % 60):02d} {ad}")
bolum[0] = "0:00 " + bolum[0].split(" ", 1)[1]
kaynak = ["Anadolu Ajansı — Ertuğrul Fırkateyni'nin Japonya'da batışı",
          "TRT Haber — Ertuğrul interaktif dosyası",
          "UPI Arşivi, 17 Mart 1985 — Irak'ın İran hava sahasını yasak bölge ilan etmesi",
          "Türk Hava Yolları basın bülteni — 1985 Tahran tahliyesi",
          "Daily Sabah — Türk-Japon dostluğu ve enkaz kazıları",
          "Kushimoto Turkish Memorial and Museum"]
gorsel = []
for f in kullanilan:
    k = kunye.get(f)
    if not k: continue
    lis = k.get("lisans", "")
    kim = ((k.get("yazar") or "").split("\n")[0][:80]) or ("Library of Congress" if "loc.gov" in k.get("sayfa", "") else "Bilinmiyor")
    gorsel.append(f"• {kim} — {k.get('sayfa', '')} ({lis})")
aciklama = f"""1890'da bir Osmanlı fırkateyni Japonya kıyısında tayfuna yakalandı. 500'den fazla denizci hayatını kaybetti; 69 kişiyi Ōshima adasının köylüleri kurtardı. 95 yıl sonra, 1985'te, Tahran'da mahsur kalan Japonları kurtaran uçak bir Türk uçağıydı.

Ertuğrul Fırkateyni'nin hikâyesi ve iki ülke arasındaki 95 yıllık borç.

BÖLÜMLER
""" + "\n".join(bolum) + """

KAYNAKLAR
""" + "\n".join("• " + x for x in kaynak) + """

GÖRSELLER
Kullanılan tarihî görseller kamu malıdır (Metropolitan Museum of Art Open Access; Library of Congress, bilinen kısıtlama yok; Wikimedia Commons). "Temsilî görsel" yazan kareler olayın kendisini değil, döneme ait benzer sahneleri gösterir. Haritalar ve grafikler bu video için hazırlanmıştır.
""" + "\n".join(gorsel)
yayin = {
    "title": "Ertuğrul Fırkateyni: 95 Yıllık Borç | 1890 Faciası ve 1985 Tahran Kurtarması",
    "description": aciklama[:4800],
    "tags": ["Ertuğrul Fırkateyni", "Ertuğrul 1890", "Türk Japon dostluğu", "Kuşimoto", "Kaşinozaki Feneri",
             "1985 Tahran", "Turgut Özal", "Osmanlı tarihi", "II. Abdülhamid", "belgesel", "tarih belgeseli",
             "Ertugrul frigate", "Tarihten Notlar"],
    "hashtags": ["#Ertuğrul", "#TarihtenNotlar", "#Belgesel", "#OsmanlıTarihi", "#Japonya"],
    "kucuk_resim": "kucuk_resim.jpg",
    # Railway'de render etmemek için: bu makinede render edilen video, belgesel-dosya dalında 95 MB'lık parçalar
    "video_parcalari": [f"https://raw.githubusercontent.com/yusufbas34/youtube_agent/belgesel-dosya/ertugrul.mp4.part{i:02d}"
                        for i in range(7)],
    "video_sha256": "3ede99a77fce141bce16bf55296c2fb6b7adb3b9c5bbcb71e118ce710d222e65",
}
json.dump(yayin, open(f"{KOK}/yayin.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(yayin["description"]), "karakter")
