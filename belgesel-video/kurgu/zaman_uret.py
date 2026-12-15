"""Kurgu zaman çizelgesini üretir: sahne sesleri + kelime zamanlarına bağlı çekimler.
Çıktı: src/kurgu/zaman.json ve ses/anlatim_yerlesim.json (ses miksajı için)."""
import json, re, os, sys
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 60
K = json.load(open(f"{KOK}/ses/kelime_zamanlari.json"))
GORSEL_ESLEME = json.load(open(f"{KOK}/kurgu/gorsel_esleme.json")) if os.path.exists(f"{KOK}/kurgu/gorsel_esleme.json") else {}

BASLANGIC = 1.0            # ilk sözden önce sessizlik
ARA = 0.8                  # sahneler arası nefes
EK_ARA = {"s02": 5.6,      # başlık kartı
          "s12": 0.6, "s13": 0.6, "s23": 2.4, "s28": 0.4, "s32": 3.5}

# (sahne, [(kelime | saniye, kaynak, seçenekler)])
P = {
 "s01": [(0, "R03-kart-mart-1985", {}), ("Şehrin", "01", {"hareket": "yakin"}), ("Kalabalığın", "53", {}), ("pistte", "02", {"hareket": "yakin"})],
 "s02": [(0, "04", {"hareket": "yakin"}), ("gemiye", "14", {}), ("fırtınaya", "23", {}), ("fenere", "25", {"hareket": "yakin"})],
 "s03": [(0, "07", {"hareket": "sag"}), ("Taşkızak", "06", {}), ("Adı", "05", {"hareket": "yakin"}), ("Yıllarca", "14", {}), ("Ama", "17", {})],
 "s04": [(0, "44", {}), ("Taşıdığı", "09", {"hareket": "yakin"}), ("Sultan", "08", {"sigdir": True, "hareket": "yakin"}), ("Japonya", "10", {"sigdir": True})],
 "s05": [(0, "07", {"hareket": "sol"}), ("Diğeri", "11", {}), ("Ama", "19", {}), ("Bu", "09", {"hareket": "uzak"}), ("Heyetin", "12", {"sigdir": True, "hareket": "yakin"})],
 "s06": [(0, "R13-harita-rota", {}), ("Hastalık", "15", {"hareket": "yakin"})],
 "s07": [(0, "17", {"hareket": "yakin"}), ("7", "R16-kart-7-haziran-1890", {}), ("Ertuğrul", "11", {}), ("Osman", "18", {}), ("Sultan'ın", "10", {"sigdir": True}), ("İki", "09", {})],
 "s08": [(0, "19", {"hareket": "sag"}), ("Ziyaretler", "18", {}), ("Ama", "11", {"hareket": "uzak"}), ("Ve", "21", {})],
 "s09": [(0, "R20-kart-15-eylul-1890", {}), ("Denizde", "21", {"hareket": "yakin"}), ("Gemi", "R22-harita-kiyi-rota", {})],
 "s10": [(0, "23", {"hareket": "yakin"}), ("Dalgalar", "24", {}), ("Gemi", "23b", {"hareket": "uzak"})],
 "s11": [(0, "25", {"hareket": "yakin"}), ("Kii", "R26-harita-kasinozaki", {})],
 "s12": [(0.0, "R29-kart-16-eylul-1890", {"kesme": True}), ("Gövde", "28", {"kesme": True, "hareket": "yakin"}), ("Kara", "27", {})],
 "s13": [(0, "R30-sayac-kayip", {})],
 "s14": [(0, "31", {"hareket": "sag"}), ("Dalgaların", "32", {}), ("fenerin", "25", {"hareket": "yakin"}), ("Ve", "33", {"hareket": "yakin"})],
 "s15": [(0, "33", {"hareket": "uzak"}), ("Hemen", "34", {}), ("Yaralıları", "35", {"hareket": "yakin"})],
 "s16": [(0, "36", {"hareket": "sag"}), ("Zor", "37", {"hareket": "yakin"}), ("Evlerini", "36b", {}), ("Hiç", "37", {"hareket": "uzak"})],
 "s17": [(0, "38", {"hareket": "yakin"}), ("Günlerce", "31", {}), ("Kurtulanlardan", "38b", {})],
 "s18": [(0, "39", {"hareket": "sag"}), ("Kurtulanların", "40", {}), ("Japon", "41", {})],
 "s19": [(0, "10", {"sigdir": True, "hareket": "yakin"}), ("Ekim", "41", {"hareket": "sol"}), ("Hiei", "42", {"hareket": "yakin"})],
 "s20": [(0, "R43-harita-donus", {}), ("Ertuğrul'un", "44b", {"sigdir": True, "hareket": "yakin"})],
 "s21": [(0, "45", {"hareket": "yakin"}), ("Kaşinozaki'de", "58", {}), ("Şehit", "45b", {"hareket": "uzak"})],
 "s22": [(0, "36", {"hareket": "uzak"}), ("Yamada", "46", {"sigdir": True, "hareket": "yakin"}), ("Sonra", "44", {}), ("Nisan", "08", {"sigdir": True}), ("Ona", "47", {"hareket": "yakin"})],
 "s23": [(0, "48", {"hareket": "yakin"}), ("Ama", "62", {"hareket": "uzak"})],
 "s24": [(0, "R49-kart-95-yil", {}), ("İran", "50", {"hareket": "yakin", "sepya": 0.1})],
 "s25": [(0, "52", {"sepya": 0.1}), ("İran", "R51-harita-yasak-bolge", {})],
 "s26": [(0, "01", {"hareket": "sag", "sepya": 0.1}), ("Ama", "53", {"hareket": "yakin", "sepya": 0.1}), ("Süre", "52", {"hareket": "yakin", "sepya": 0.1})],
 "s27": [(0, "54", {"sigdir": True, "hareket": "yakin", "sepya": 0.1}), ("Türk", "55", {"sepya": 0.1})],
 "s28": [(0, "56", {"hareket": "yakin", "sepya": 0.1}), ("Uçak", "55", {"hareket": "sag", "sepya": 0.1}), ("İki", "R57-sayac-215", {}), ("Hepsi", "02", {"kesme": True, "hareket": "uzak", "sepya": 0.1})],
 "s29": [(0, "55", {"hareket": "uzak", "sepya": 0.1}), ("Cevap", "05", {"hareket": "yakin"}), ("fırtınada", "23", {}), ("fenerde", "25", {}), ("Japon", "36", {})],
 "s30": [(0, "59", {"hareket": "yakin", "sepya": 0.15}), ("Bugün", "45", {"sepya": 0.15}), ("müze", "60", {"sepya": 0.15})],
 "s31": [(0, "R61-film-karti", {}), ("Aynı", "55", {"sepya": 0.1})],
 "s32": [(0, "62", {"hareket": "uzak"}), ("Ama", "R63-kapanis-mektup", {})],
}
# Build & drop: oge süresi düşüşün kelimeye denk gelmesi için sabitlenir (sn)
OGE_SURE = {"R29-kart-16-eylul-1890": 5.52 + 1.0, "R57-sayac-215": 6.2 + 1.0}

norm = lambda w: re.sub(r"[^\wçğıöşüâÇĞİÖŞÜ']", "", w).lower()
def kelime_zamani(s, kelime):
    for w in K[s]["kelimeler"]:
        if norm(w["w"]).startswith(norm(kelime)):
            return w["s"]
    sys.exit(f"{s}: '{kelime}' bulunamadı")

sahneler, cekimler = [], []
t = BASLANGIC
for i in range(1, 33):
    s = f"s{i:02d}"
    sure = K[s]["sure"]
    sahneler.append({"id": s, "ses": f"ses/{s}.mp3", "bas": round(t, 3), "sure": sure})
    for anahtar, kaynak, sec in P[s]:
        z = anahtar if isinstance(anahtar, (int, float)) else kelime_zamani(s, anahtar)
        # resimler sözden ~0.15 sn önce gelsin (kesmeler tam kelimede)
        bas = t + z - (0 if sec.get("kesme") else 0.15)
        cekimler.append({"bas_sn": max(0, bas), "kaynak": kaynak, **sec})
    t += sure + ARA + EK_ARA.get(s, 0)
    if s == "s02":
        cekimler.append({"bas_sn": t - EK_ARA["s02"] - ARA + 0.4, "kaynak": "baslik"})
toplam = t + 0.5

# bitişler: bir sonraki çekimin başı (sabit süreli öğeler hariç)
for j, c in enumerate(cekimler):
    sonraki = cekimler[j + 1]["bas_sn"] if j + 1 < len(cekimler) else toplam
    bit = sonraki + (0.3 if not (j + 1 < len(cekimler) and cekimler[j + 1].get("kesme")) else 0)
    if c["kaynak"] in OGE_SURE:
        bit = c["bas_sn"] + OGE_SURE[c["kaynak"]]
    c["bit_sn"] = min(bit, toplam)

out = []
for c in cekimler:
    k = c["kaynak"]
    oge = k.startswith("R") or k == "baslik"
    if not oge:
        k = GORSEL_ESLEME.get(k, k + ".jpg")
    d = {kk: v for kk, v in c.items() if kk not in ("bas_sn", "bit_sn", "kaynak")}
    out.append({"bas": round(c["bas_sn"] * FPS), "bit": round(c["bit_sn"] * FPS), "tur": "oge" if oge else "resim", "kaynak": k, **d})

# ~2 dakikalık bölümler: sahne sınırlarında kes
bolumler, bas, ad = [], 0, 1
for sh in sahneler[1:]:
    if sh["bas"] - bas >= 110:
        sinir = sh["bas"] - 0.4
        bolumler.append({"ad": f"bolum{ad}", "bas": round(bas * FPS), "bit": round(sinir * FPS)}); bas = sinir; ad += 1
if toplam - bas < 60 and bolumler:
    bolumler[-1]["bit"] = round(toplam * FPS)
else:
    bolumler.append({"ad": f"bolum{ad}", "bas": round(bas * FPS), "bit": round(toplam * FPS)})

json.dump({"fps": FPS, "toplamKare": round(toplam * FPS), "sahneler": sahneler, "cekimler": out, "bolumler": bolumler},
          open(f"{KOK}/src/kurgu/zaman.json", "w"), ensure_ascii=False, indent=1)
print(f"toplam {toplam:.1f} sn = {int(toplam//60)} dk {toplam%60:.0f} sn, {len(out)} çekim")
for b in bolumler: print(b["ad"], round(b["bas"]/FPS,1), "→", round(b["bit"]/FPS,1))
