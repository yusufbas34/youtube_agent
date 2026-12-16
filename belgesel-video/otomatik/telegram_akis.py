"""Telegram üzerinden belgesel akışı:
/belgesel            → konu önerileri (numara yazarak seç)
/belgesel <konu>     → araştır + metin yaz → metni gönder (yazarak düzelt, /onay ile onayla)
/onay                → görsel listesi; resimleri açıklamasına numarasını yazarak gönder
/liste               → eksik görseller
/uret                → GitHub Actions'ta video + Shorts üret ve yükle
/belgesel iptal | /belgesel durum
"""
import io, json, os, re, threading, time
import requests

from . import ai, depo

AKTIF = "projeler/_aktif.json"
_durum: dict | None = None
_kilit = threading.Lock()


# ── Telegram yardımcıları ──
def _tok():
    return os.environ.get("TELEGRAM_BOT_TOKEN", "")


def yaz(chat_id, metin: str):
    for i in range(0, len(metin), 3900):
        try:
            requests.post(f"https://api.telegram.org/bot{_tok()}/sendMessage",
                          json={"chat_id": chat_id, "text": metin[i:i + 3900], "disable_web_page_preview": True}, timeout=15)
        except Exception as e:
            print("telegram:", e)


def belge(chat_id, ad: str, icerik: str, aciklama: str = ""):
    try:
        requests.post(f"https://api.telegram.org/bot{_tok()}/sendDocument", data={"chat_id": chat_id, "caption": aciklama[:1000]},
                      files={"document": (ad, io.BytesIO(icerik.encode("utf-8")), "text/plain")}, timeout=60)
    except Exception as e:
        print("telegram:", e)


def _dosya_indir(file_id: str) -> bytes:
    r = requests.get(f"https://api.telegram.org/bot{_tok()}/getFile", params={"file_id": file_id}, timeout=30).json()
    yol = r["result"]["file_path"]
    return requests.get(f"https://api.telegram.org/file/bot{_tok()}/{yol}", timeout=120).content


# ── Durum (GitHub'da saklanır; Railway yeniden başlasa da kaybolmaz) ──
def _yukle():
    global _durum
    if _durum is None:
        try:
            _durum = depo.json_oku(AKTIF, {}) or {}
        except Exception:
            _durum = {}
    return _durum


def _kaydet(**degis):
    d = _yukle()
    d.update(degis)
    depo.json_yaz(AKTIF, d, f"belgesel: durum ({d.get('asama')})")


def _proje():
    d = _yukle()
    return depo.json_oku(f"projeler/{d['slug']}/proje.json") if d.get("slug") else None


def _proje_kaydet(p: dict, mesaj: str):
    depo.json_yaz(f"projeler/{p['slug']}/proje.json", p, f"belgesel {p['slug']}: {mesaj}")


def aktif_mi() -> bool:
    try:
        return _yukle().get("asama") in ("oneri", "metin", "gorsel")
    except Exception:
        return False


def _arka(chat_id, is_adi, f, *a):
    def calis():
        if not _kilit.acquire(blocking=False):
            yaz(chat_id, "⏳ Önceki işlem sürüyor, biraz bekleyin.")
            return
        try:
            f(chat_id, *a)
        except Exception as e:
            try:
                if _yukle().get("bekleyen"):
                    _kaydet(bekleyen=None)
            except Exception:
                pass
            yaz(chat_id, f"❌ {is_adi} hatası: {e}\nTekrar denemek için aynı komutu/numarayı yeniden gönderin.")
        finally:
            _kilit.release()
    threading.Thread(target=calis, daemon=True).start()


# ── Adımlar ──
def _kelime(p):
    return sum(len(re.sub(r"\[[^\]]*\]", "", s["metin"]).split()) for s in p["sahneler"])


def _temiz(t: str) -> str:
    return re.sub(r"\[[^\]]*\]\s*", "", t)


def _metni_gonder(chat_id, p):
    satir = [f"{p['konu']}\n{p.get('baslik', '')} — {p.get('alt_baslik', '')}\n"]
    for s in p["sahneler"]:
        satir.append(f"[{s['id']}] ({s.get('duygu', '')})\n{_temiz(s['metin'])}\n")
    satir.append(f"\n--- SHORTS ---\nKanca: {p['shorts'].get('kanca', '')}\n{_temiz(p['shorts']['metin'])}")
    k = _kelime(p)
    belge(chat_id, f"{p['slug']}_metin.txt", "\n".join(satir),
          f"📝 {p['konu']}: {len(p['sahneler'])} sahne, {k} kelime (~{k / 150:.1f} dk)")
    yaz(chat_id, "Metin yukarıdaki dosyada.\n• Değişiklik isterseniz düz yazıyla yazın (ör. \"girişi kısalt\").\n• Beğendiyseniz /onay yazın.")


def _oneri_is(chat_id):
    yapilan = [x for x in depo.listele("projeler") if not x.startswith("_")]
    try:
        with open("data/tarih_history.json", encoding="utf-8") as f:
            yapilan += [h.get("title", "") for h in json.load(f)][-40:]
    except Exception:
        pass
    yapilan.append("Ertuğrul Fırkateyni")
    liste = ai.oneriler(yapilan)
    _kaydet(asama="oneri", oneriler=liste, slug=None)
    yaz(chat_id, "🎬 Belgesel önerileri:\n\n" + "\n".join(f"{i}. {o['konu']}\n   {o.get('neden','')}" for i, o in enumerate(liste, 1))
        + "\n\nNumarasını yazın ya da /belgesel <konu> yazın.")


def _hazirla_is(chat_id, konu):
    _kaydet(bekleyen={"is": "hazirlik", "arg": konu, "chat": chat_id})
    yaz(chat_id, f"🔎 \"{konu}\" araştırılıyor ve metin yazılıyor (5-10 dk sürebilir)...")
    notlar = ai.arastir(konu)
    p = ai.metin_yaz(konu, notlar)
    slug = re.sub(r"[^a-z0-9-]", "", p.get("slug", "belgesel").lower())[:40] or "belgesel"
    if slug in depo.listele("projeler"):
        slug = f"{slug}-{time.strftime('%m%d%H%M')}"
    p["slug"] = slug
    depo.yaz(f"projeler/{slug}/arastirma.md", notlar.encode(), f"belgesel {slug}: araştırma")
    _proje_kaydet(p, "metin")
    _kaydet(asama="metin", slug=slug, bekleyen=None)
    _metni_gonder(chat_id, p)


def _duzelt_is(chat_id, talep):
    _kaydet(bekleyen={"is": "duzeltme", "arg": talep, "chat": chat_id})
    yaz(chat_id, "✏️ Düzeltiliyor...")
    p = _proje()
    yeni = ai.duzelt(p, talep)
    yeni["slug"] = p["slug"]
    _proje_kaydet(yeni, "düzeltme")
    _kaydet(bekleyen=None)
    _metni_gonder(chat_id, yeni)


def _gorsel_listesi(chat_id, sadece_eksik=False):
    p = _proje()
    var = {os.path.splitext(x)[0] for x in depo.listele(f"projeler/{p['slug']}/gorseller")}
    satir = []
    for i, g in enumerate(p["gorseller"], 1):
        if sadece_eksik and g["id"] in var:
            continue
        satir.append(f"{i}. {'✅ ' if g['id'] in var else ''}{g['aciklama']}{' (temsilî olabilir)' if g.get('temsili') else ''}")
    yaz(chat_id, ("🖼 Eksik görseller:\n\n" if sadece_eksik else "🖼 Görsel listesi:\n\n") + "\n".join(satir or ["(hepsi tamam)"])
        + "\n\nBulduğunuz resmi, açıklamasına numarasını yazarak gönderin (kalite düşmesin diye \"dosya\" olarak). "
          "Bulamadıklarınızı müze arşivlerinden ben ararım; orada da yoksa yerine harita/grafik koyarım.\n"
          "Bitince /uret yazın. (Telif hakkı olan resim göndermeyin.)")


def _foto_is(chat_id, file_id, aciklama, ad):
    p = _proje()
    m = re.search(r"\d+", aciklama or "")
    if not m or not (1 <= int(m.group()) <= len(p["gorseller"])):
        yaz(chat_id, f"❓ Resmin açıklamasına görsel numarasını yazın (1-{len(p['gorseller'])}).")
        return
    g = p["gorseller"][int(m.group()) - 1]
    veri = _dosya_indir(file_id)
    uzanti = (os.path.splitext(ad or "")[1].lower() or ".jpg") if ad else ".jpg"
    if uzanti not in (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"):
        uzanti = ".jpg"
    klasor = f"projeler/{p['slug']}/gorseller"
    depo.yaz(f"{klasor}/{g['id']}{uzanti}", veri, f"belgesel {p['slug']}: görsel {g['id']}")
    var = {os.path.splitext(x)[0] for x in depo.listele(klasor)}
    yaz(chat_id, f"✅ {m.group()}. görsel alındı ({len(var & {x['id'] for x in p['gorseller']})}/{len(p['gorseller'])}).")


def _uret_is(chat_id):
    p = _proje()
    depo.uretimi_baslat(p["slug"])
    _kaydet(asama="uretim")
    yaz(chat_id, f"🚀 \"{p['konu']}\" üretimi GitHub'da başladı: seslendirme, kurgu, video ve Shorts.\n"
                 "Yaklaşık 1,5-2 saat sürer; ilerlemeyi buraya yazacağım, bitince linkleri göndereceğim.")


def yarim_kalani_surdur():
    """Sunucu (Railway) yeniden başlarsa yarıda kalan araştırma/düzeltmeyi baştan çalıştırır."""
    try:
        b = _yukle().get("bekleyen")
    except Exception as e:
        print(f"  ⚠ Belgesel durumu okunamadı: {e}")
        return
    if not b:
        return
    chat = b.get("chat")
    yaz(chat, "🔄 Sunucu yeniden başladığı için yarıda kalan işlem baştan başlatılıyor...")
    if b.get("is") == "hazirlik":
        _arka(chat, "Hazırlık", _hazirla_is, b["arg"])
    elif b.get("is") == "duzeltme":
        _arka(chat, "Düzeltme", _duzelt_is, b["arg"])


# ── telegram_bot.py'den çağrılanlar ──
def komut(chat_id, komut_adi: str, args: str) -> bool:
    """Komutu işlediyse True döner."""
    a = (args or "").strip()
    if komut_adi == "/belgesel":
        if a.lower() == "iptal":
            _kaydet(asama="iptal")
            yaz(chat_id, "🛑 Belgesel akışı iptal edildi.")
        elif a.lower() == "durum":
            d = _yukle()
            b = d.get("bekleyen")
            ek = f"\nŞu an çalışan: {b['is']} ({b['arg'][:60]})" if b else ""
            yaz(chat_id, f"Durum: {d.get('asama') or 'yok'} {d.get('slug') or ''}{ek}")
        elif a:
            _arka(chat_id, "Hazırlık", _hazirla_is, a)
        else:
            _arka(chat_id, "Öneri", _oneri_is)
        return True
    d = _yukle()
    if komut_adi == "/onay" and d.get("asama") == "metin":
        _kaydet(asama="gorsel")
        _arka(chat_id, "Görsel listesi", _gorsel_listesi)
        return True
    if komut_adi == "/liste" and d.get("asama") == "gorsel":
        _arka(chat_id, "Görsel listesi", _gorsel_listesi, True)
        return True
    if komut_adi == "/uret" and d.get("asama") == "gorsel":
        _arka(chat_id, "Üretim", _uret_is)
        return True
    return False


def mesaj(chat_id, msg: dict) -> bool:
    """Komut olmayan mesajı (yazı/resim) işlediyse True döner."""
    if not aktif_mi():
        return False
    d = _yukle()
    metin = (msg.get("text") or "").strip()
    if d.get("asama") == "oneri" and metin.isdigit():
        liste = d.get("oneriler") or []
        n = int(metin)
        if 1 <= n <= len(liste):
            _arka(chat_id, "Hazırlık", _hazirla_is, liste[n - 1]["konu"])
        else:
            yaz(chat_id, f"1-{len(liste)} arası bir numara yazın.")
        return True
    if d.get("asama") == "metin" and metin and not metin.startswith("/"):
        _arka(chat_id, "Düzeltme", _duzelt_is, metin)
        return True
    if d.get("asama") == "gorsel":
        if msg.get("photo"):
            _arka(chat_id, "Görsel", _foto_is, msg["photo"][-1]["file_id"], msg.get("caption", ""), None)
            return True
        doc = msg.get("document")
        if doc and (doc.get("mime_type", "").startswith("image/")):
            _arka(chat_id, "Görsel", _foto_is, doc["file_id"], msg.get("caption", ""), doc.get("file_name"))
            return True
    return False
