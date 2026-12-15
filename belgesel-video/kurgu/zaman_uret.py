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
T = {"altyazi": "Temsilî görsel"}
P = {
 "s01": [(0, "R03-kart-mart-1985", {}), ("Şehrin", "E-kalkis-tahtasi", {}), ("pistte", "E-ucak-inis", {})],
 "s02": [(0, "04", {"hareket": "yakin"}), ("gemiye", "14", {}), ("fırtınaya", "23", {}), ("fenere", "33", {"hareket": "yakin"})],
 "s03": [(0, "44", {"hareket": "sag"}), ("Taşkızak", "06", {"hareket": "sag"}), ("Adı", "14b", {"hareket": "yakin", "altyazi": "Temsilî görsel · Osmanlı fırkateyni, 1880'ler"}), ("Ama", "14", {"hareket": "uzak"})],
 "s04": [(0, "44", {"hareket": "sol"}), ("Taşıdığı", "09", {"hareket": "yakin"}), ("Sultan", "08", {"sigdir": True, "hareket": "yakin"}), ("Japonya", "10", {"sigdir": True})],
 "s05": [(0, "18b", {"hareket": "sol"}), ("Diğeri", "11", {}), ("Ama", "19", {}), ("Bu", "09", {"hareket": "uzak"}), ("Heyetin", "E-osman-pasa", {})],
 "s06": [(0, "R13-harita-rota", {}), ("Hastalık", "15", {"hareket": "yakin", **T})],
 "s07": [(0, "11", {"hareket": "yakin"}), ("7", "R16-kart-7-haziran-1890", {}), ("Ertuğrul", "40", {}), ("Osman", "18", {}), ("Sultan'ın", "10", {"sigdir": True}), ("İki", "09", {})],
 "s08": [(0, "19", {"hareket": "sag"}), ("Ziyaretler", "18", {}), ("Ama", "37", {"sigdir": True}), ("Ve", "21", {**T})],
 "s09": [(0, "R20-kart-15-eylul-1890", {}), ("Denizde", "21", {"hareket": "yakin", **T}), ("Gemi", "R22-harita-kiyi-rota", {})],
 "s10": [(0, "23", {"hareket": "yakin", **T}), ("Dalgalar", "24", {**T}), ("Ahşap", "15", {"hareket": "uzak", **T})],
 "s11": [(0, "33", {"hareket": "yakin", **T}), ("Kii", "R26-harita-kasinozaki", {})],
 "s12": [(0.0, "R29-kart-16-eylul-1890", {"kesme": True}), ("Gövde", "28", {"kesme": True, "hareket": "yakin", **T}), ("Kara", "27", {**T})],
 "s13": [(0, "R30-sayac-kayip", {})],
 "s14": [(0, "31", {"hareket": "sag", **T}), ("Dalgaların", "32", {**T}), ("fenerin", "04", {"hareket": "yakin", **T}), ("Ve", "33", {"hareket": "yakin", **T})],
 "s15": [(0, "33", {"hareket": "uzak", **T}), ("Hemen", "34", {"sigdir": True}), ("Yaralıları", "36", {"hareket": "yakin", **T})],
 "s16": [(0, "36b", {"hareket": "sag", **T}), ("Zor", "37", {"sigdir": True, "hareket": "yakin"}), ("Evlerini", "36", {"hareket": "sol", **T}), ("Hiç", "35", {"hareket": "uzak"})],
 "s17": [(0, "33", {"hareket": "yakin", **T}), ("Günlerce", "31", {**T}), ("Kurtulanlardan", "62", {"hareket": "uzak"})],
 "s18": [(0, "40", {"hareket": "sag"}), ("Kurtulanların", "11", {}), ("Japon", "14", {**T})],
 "s19": [(0, "10", {"sigdir": True, "hareket": "yakin"}), ("Ekim", "21", {**T}), ("Kongo", "14", {"hareket": "yakin", **T})],
 "s20": [(0, "R43-harita-donus", {}), ("Ertuğrul'un", "44", {"hareket": "yakin"})],
 "s21": [(0, "E-anit", {}), ("Şehit", "62", {"hareket": "yakin"})],
 "s22": [(0, "36", {"hareket": "uzak", **T}), ("Yamada", "E-yamada", {}), ("Sonra", "07", {}), ("Nisan", "18b", {"hareket": "yakin"}), ("Ona", "47", {"sigdir": True, "hareket": "yakin", "altyazi": "Temsilî görsel · Japon zırhı (gusoku), 19. yy"})],
 "s23": [(0, "R48-iki-bayrak", {}), ("Ama", "04", {"hareket": "uzak", **T})],
 "s24": [(0, "R49-kart-95-yil", {}), ("İran", "E-iran-irak-savas", {})],
 "s25": [("İran", "R51-harita-yasak-bolge", {})],
 "s26": [(0, "E-kalkis-tahtasi", {}), ("Süre", "E-iran-irak-savas", {})],
 "s27": [(0, "E-ozal", {}), ("Türk", "E-ucak-kalkis", {})],
 "s28": [(0, "E-ucak-kalkis", {}), ("Uçak", "E-ucak-inis", {}), ("İki", "R57-sayac-215", {}), ("Hepsi", "E-ucak-kalkis", {"kesme": True})],
 "s29": [(0, "62", {"hareket": "uzak"}), ("Cevap", "14", {"hareket": "yakin", **T}), ("fırtınada", "23", {**T}), ("fenerde", "33", {**T}), ("Japon", "36", {**T})],
 "s30": [(0, "E-kazi", {}), ("Bugün", "E-muze", {})],
 "s31": [(0, "R61-film-karti", {}), ("Aynı", "E-ucak-kalkis", {})],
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
for a_, b_ in zip(cekimler, cekimler[1:]):
    assert b_["bas_sn"] > a_["bas_sn"] + 0.8, (a_["kaynak"], b_["kaynak"], a_["bas_sn"], b_["bas_sn"])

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
    oge = k.startswith("R") or k.startswith("E-") or k == "baslik"
    if not oge:
        k = GORSEL_ESLEME.get(k) or next((f for f in sorted(os.listdir(f"{KOK}/gorseller")) if f.startswith(k + "_")), k + ".jpg")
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
