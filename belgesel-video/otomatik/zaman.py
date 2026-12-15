"""Proje + kelime zamanları → Remotion zaman çizelgesi (uzun video ve Shorts)."""
import re
import unicodedata

BASLANGIC, ARA, BASLIK_ARA = 1.0, 0.8, 5.6
MIN_CEKIM = 1.6     # bundan kısa çekim olmaz (bir sonrakini atlar)
FLAS_SURE = 6.6     # flaş (build & drop) tarih kartının tam süresi


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower().replace("ı", "i").replace("İ", "i"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)))


def _bul(kelimeler, aranan, basla):
    """Sıradaki eşleşmeyi bul: önce tam, sonra önek eşleşmesi. (indeks, zaman) ya da None."""
    a = norm(aranan.split()[0]) if aranan.strip() else ""
    if not a:
        return None
    for tam in (True, False):
        for i in range(basla, len(kelimeler)):
            w = norm(kelimeler[i]["w"])
            if (w == a) if tam else (w.startswith(a) or a.startswith(w) and len(w) > 3):
                return i, kelimeler[i]["s"]
    return None


def _cekim(c, gorsel_dosya, fps):
    if c.get("oge"):
        return {"tur": "oge", "kaynak": c["oge"].get("bilesen", "oge"), "bilesen": c["oge"].get("bilesen"), "props": c["oge"].get("props", {})}
    dosya = gorsel_dosya.get(c.get("gorsel"))
    if not dosya:
        return None
    d = {"tur": "resim", "kaynak": dosya["dosya"]}
    for k in ("hareket", "sigdir", "kesme"):
        if c.get(k) is not None:
            d[k] = c[k]
    if dosya.get("temsili"):
        d["altyazi"] = "Temsilî görsel"
    return d


def _yerlestir(sahne_cekimleri, fps, toplam):
    """[(bas_sn, cekim)] → kare cinsinden bas/bit; çok kısa çekimleri ayıkla."""
    sirali = sorted([x for x in sahne_cekimleri if x[1]], key=lambda x: x[0])
    temiz = []
    for t, c in sirali:
        if temiz and t - temiz[-1][0] < MIN_CEKIM:
            continue
        temiz.append((t, c))
    out = []
    for j, (t, c) in enumerate(temiz):
        sonraki = temiz[j + 1][0] if j + 1 < len(temiz) else toplam
        bit = sonraki + (0 if (j + 1 < len(temiz) and temiz[j + 1][1].get("kesme")) else 0.3)
        if c.get("props", {}).get("flas"):
            bit = max(bit, t + FLAS_SURE)
        out.append({**c, "bas": round(max(0, t) * fps), "bit": round(min(bit, toplam) * fps)})
    return out


def uzun(proje, ses, gorsel_dosya, fps=60):
    """ses: {sahne_id: {'sure','kelimeler'}} → (zaman_json, [(mp3_id, bas_sn)], müzik bölümleri, düşüşler)"""
    t = BASLANGIC
    sahneler, ham, muzik, dusus = [], [], [], []
    for n, s in enumerate(proje["sahneler"]):
        a = ses[s["id"]]
        sahneler.append({"id": s["id"], "bas": round(t, 3), "sure": a["sure"]})
        kel = a["kelimeler"]
        indeks = 0
        for k, c in enumerate(s.get("cekimler", [])):
            bulunan = _bul(kel, c.get("kelime", ""), indeks) if k else None
            if bulunan:
                indeks, z = bulunan
                z -= 0 if c.get("kesme") else 0.15
            elif k == 0:
                z = 0
            else:
                z = a["sure"] * k / max(1, len(s["cekimler"]))
            cc = _cekim(c, gorsel_dosya, fps)
            ham.append((t + max(0, z), cc))
            if cc and cc.get("props", {}).get("flas"):
                dusus.append(t + max(0, z) + 5.37)
        muzik.append((t, t + a["sure"] + ARA, s.get("duygu", "sakin")))
        t += a["sure"] + ARA
        if n == 0:
            ham.append((t - ARA + 0.4, {"tur": "oge", "kaynak": "baslik", "bilesen": "baslik",
                                        "props": {"baslik": proje.get("baslik", ""), "alt": proje.get("alt_baslik", "")}}))
            muzik.append((t - ARA, t + BASLIK_ARA, "umut"))
            t += BASLIK_ARA
    son = (proje["sahneler"][-1].get("cekimler") or [{}])[-1]
    toplam = t + (4.0 if (son.get("oge") or {}).get("bilesen") == "kapanis" else 0.5)
    cekimler = _yerlestir(ham, fps, toplam)
    bolumler, bas = [], 0.0
    while bas < toplam - 0.01:
        bit = min(toplam, bas + 120)
        if toplam - bit < 60:
            bit = toplam
        bolumler.append({"ad": f"bolum{len(bolumler) + 1}", "bas": round(bas * fps), "bit": round(bit * fps)})
        bas = bit
    z = {"fps": fps, "toplamKare": round(toplam * fps), "sahneler": sahneler, "cekimler": cekimler, "bolumler": bolumler}
    return z, [(s["id"], s["bas"]) for s in sahneler], muzik, dusus, toplam


def shorts(proje, ses_kisa, gorsel_dosya, fps=30):
    """ses_kisa: {'sure','kelimeler'} → shorts.json; anlatım 0.3 sn'de başlar."""
    bas0 = 0.3
    kel = ses_kisa["kelimeler"]
    ham, indeks = [], 0
    ck = proje["shorts"].get("cekimler", [])
    for k, c in enumerate(ck):
        bulunan = _bul(kel, c.get("kelime", ""), indeks) if k else None
        if bulunan:
            indeks, z = bulunan
        else:
            z = 0 if k == 0 else ses_kisa["sure"] * k / max(1, len(ck))
        cc = _cekim(c, gorsel_dosya, fps)
        if cc:
            cc.pop("altyazi", None)
            cc.pop("kesme", None)
            if cc.get("props", {}).get("flas"):
                cc["props"] = {**cc["props"], "flas": False}
        ham.append((bas0 + max(0, z - 0.1), cc))
    toplam = min(59.0, bas0 + ses_kisa["sure"] + 2.8)
    cekimler = _yerlestir(ham, fps, toplam)
    if cekimler:
        cekimler[0]["bas"] = 0
    kelimeler = [{"w": w["w"], "s": round((w["s"] + bas0) * fps), "e": round((w["e"] + bas0) * fps)} for w in kel]
    return {"fps": fps, "toplamKare": round(toplam * fps), "kanca": proje["shorts"].get("kanca", ""),
            "son": proje["shorts"].get("son", "Tam belgesel kanalda"), "cekimler": cekimler, "kelimeler": kelimeler}, toplam
