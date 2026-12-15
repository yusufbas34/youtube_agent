"""Claude API çağrıları: konu önerisi, araştırma + metin + çekim planı, düzeltme.
Model BELGESEL_MODEL ortam değişkeniyle değiştirilebilir."""
import json, os, re
import anthropic

MODEL = os.environ.get("BELGESEL_MODEL", "claude-opus-5-5")

BICIM = """
ÇIKTI: Sadece tek bir JSON nesnesi döndür (açıklama, markdown çiti yok). Şema:
{
 "slug": "kisa-ascii-ad",               // küçük harf, tire, en fazla 40 karakter
 "konu": "Konunun Türkçe adı",
 "baslik": "KISA BAŞLIK",               // başlık kartı ve küçük resim için, en fazla 18 karakter
 "alt_baslik": "Alt başlık",            // en fazla 30 karakter
 "sahneler": [
  {"id": "s01",
   "duygu": "merak|sakin|gerilim|yas|umut",
   "metin": "[serious] Seslendirilecek Türkçe metin...",
   "cekimler": [
     {"kelime": "", "gorsel": "g01", "hareket": "yakin"},
     {"kelime": "Truva", "oge": {"bilesen": "harita", "props": {"noktalar": [{"ad": "Truva", "lon": 26.24, "lat": 39.96}], "vurgu": "Türkiye"}}},
     {"kelime": "1184", "oge": {"bilesen": "tarih", "props": {"tarih": "M.Ö. 1184", "yer": "TRUVA"}}}
   ]}
 ],
 "gorseller": [
  {"id": "g01", "aciklama": "Kullanıcıya gösterilecek Türkçe tarif", "arama": "english museum search query", "temsili": false}
 ],
 "shorts": {
   "kanca": "Ekranın üstünde 3 sn görünecek merak uyandıran kısa cümle",
   "metin": "[excited] 45-55 saniyelik (110-130 kelime) ayrı Shorts seslendirme metni; ilk cümle kanca, sonda belgeseli izlemeye çağrı.",
   "cekimler": [ /* sahne çekimleriyle aynı biçim, kelime bu metnin içinden */ ],
   "son": "Tam belgesel kanalda"
 },
 "yayin": {"title": "YouTube başlığı (en fazla 95 karakter)", "description": "Açıklama: 2-3 paragraf özet + KAYNAKLAR listesi", "tags": ["..."], "hashtags": ["#..."]},
 "kucuk_resim": {"gorsel": "g01", "ust": "TARİH ARALIĞI", "baslik": "KISA", "vurgu": "KIRMIZI ŞERİT YAZISI", "slogan": "İki satırlık\\nmerak cümlesi"}
}

KURALLAR:
- Metin toplam 1300-1500 kelime (yaklaşık 9-10 dk), 25-35 sahne; her sahne 2-5 cümle. İlk sahne merak uyandıran bir açılış (cold open) olsun; başlık kartı ilk sahneden sonra otomatik eklenir.
- Her sahnenin başına ElevenLabs v3 ton etiketi koy: [serious], [softly], [dramatically], [slowly], [whispers], [excited] gibi. Sayıları ve yılları yazıyla değil rakamla yaz ama okunuşu açık olsun.
- Sadece doğrulanmış bilgileri kullan; kaynaklarda çelişen sayıları yuvarlak ifade et ("500'den fazla"). Uydurma alıntı, isim, tarih yok.
- Çekimler: her sahnede 2-4 çekim. İlk çekimin "kelime"si "" (sahne başı). Diğerlerinde "kelime", o sahne metninde geçen ve çekimin başlayacağı kelimenin aynısı (ton etiketi değil).
- Toplam 6-10 öğe ("oge") kullan; gerisi görsel. Öğe bileşenleri ve props:
  tarih {tarih, yer?, uyari?, flas?(çarpıcı an için true, en fazla 2 kez)}
  isim {ust, ad, alt}  (kişi/yer tanıtımı; gerçek kişilerin görseli yoksa bunu kullan)
  harita {noktalar:[{ad, lon, lat}], rota?:bool, ikon?:"gemi"|"ucak", vurgu?: "Türkçe ülke adı", baslik?}
  sayac {deger:sayı, ust?, alt?, onEk?, sonEk?, kirmizi?:bool}
  alinti {metin, kim}  (sadece kaynağı kesin alıntılar)
  kapanis {baslik, alt}  (son sahnenin son çekimi)
- Görseller: 15-25 adet. Her biri müze/arşivlerde bulunabilecek kamu malı türden olsun (gravür, tablo, eski fotoğraf, harita, el yazması). Gerçek kişilerin yapay zekâ görseli yok. Olayın kendisini değil benzerini gösteren görsellerde "temsili": true. "arama" İngilizce, kısa (2-5 kelime), Met Museum / Library of Congress aramasına uygun.
- Bir görsel birden çok çekimde kullanılabilir ama art arda değil.
- Shorts çekimleri de aynı görselleri/öğeleri kullanır.
"""

SISTEM = ("Sen 'Tarihten Notlar' YouTube kanalı için belgesel yazan deneyimli bir Türk tarih belgeselcisisin. "
          "Anlatım sinematik, sade ve doğrudur; bilgi uydurmazsın.")


def _istemci():
    return anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY") or None, max_retries=3)


def _metin(cevap) -> str:
    return "".join(getattr(b, "text", "") for b in cevap.content if getattr(b, "type", "") == "text")


def _json(s: str):
    s = s.strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    i, j = s.find("{"), s.rfind("}")
    if s.lstrip().startswith("["):
        i, j = s.find("["), s.rfind("]")
    return json.loads(s[i:j + 1])


def _sor(mesajlar, max_tokens=32000, araclar=None, sistem=SISTEM):
    """Akışla çağırır; sunucu aracı (web arama) pause_turn verirse devam ettirir."""
    c = _istemci()
    for _ in range(6):
        kw = dict(model=MODEL, max_tokens=max_tokens, system=sistem, messages=mesajlar)
        if araclar:
            kw["tools"] = araclar
        with c.messages.stream(**kw) as akis:
            cevap = akis.get_final_message()
        if cevap.stop_reason == "refusal":
            raise RuntimeError("Model bu isteği reddetti.")
        if cevap.stop_reason == "pause_turn":
            mesajlar = mesajlar + [{"role": "assistant", "content": cevap.content}]
            continue
        return cevap
    raise RuntimeError("Model yanıtı tamamlanamadı.")


def _json_sor(mesajlar, **kw):
    cevap = _sor(mesajlar, **kw)
    yazi = _metin(cevap)
    try:
        return _json(yazi)
    except Exception as e:
        tekrar = mesajlar + [{"role": "assistant", "content": yazi},
                             {"role": "user", "content": f"JSON ayrıştırılamadı ({e}). Aynı içeriği sadece geçerli JSON olarak tekrar ver."}]
        return _json(_metin(_sor(tekrar, **kw)))


def oneriler(yapilanlar: list[str], adet: int = 5) -> list[dict]:
    istek = (f"Tarihten Notlar kanalı için {adet} belgesel konusu öner (10 dakikalık, sinematik, duygusal ya da şaşırtıcı bir dönüm noktası olan, "
             f"kamu malı görsel bulunabilecek konular). Daha önce yapılanları tekrar etme: {', '.join(yapilanlar) or 'yok'}.\n"
             'Sadece JSON dizi döndür: [{"konu": "...", "neden": "tek cümle: neden ilgi çeker"}]')
    return _json_sor([{"role": "user", "content": istek}], max_tokens=4000)[:adet]


def arastir(konu: str) -> str:
    """Web aramasıyla kaynaklı araştırma notu (metin)."""
    istek = (f"Konu: {konu}\nBu konu için 10 dakikalık bir belgesele temel olacak araştırma notu hazırla. "
             "Web araması yap; her önemli bilgi için en az iki güvenilir kaynak bul. Kronolojik maddeler halinde yaz; "
             "her maddenin sonunda kaynak adlarını ve bağlantılarını ver; kaynakların çeliştiği yerleri belirt. "
             "Sonda kullanılan kaynakların listesini ver. Türkçe yaz.")
    arac = [{"type": "web_search_20260318", "name": "web_search", "max_uses": 12}]
    return _metin(_sor([{"role": "user", "content": istek}], max_tokens=32000, araclar=arac))


def metin_yaz(konu: str, notlar: str) -> dict:
    istek = f"Konu: {konu}\n\nARAŞTIRMA NOTLARI:\n{notlar}\n\nBu notlara dayanarak belgesel projesini hazırla.\n{BICIM}"
    return _json_sor([{"role": "user", "content": istek}])


def duzelt(proje: dict, talep: str) -> dict:
    istek = (f"Mevcut belgesel projesi:\n{json.dumps(proje, ensure_ascii=False)}\n\nKullanıcının isteği: {talep}\n\n"
             f"İsteği uygula, geri kalanı koru, aynı şemayla projenin tamamını döndür.\n{BICIM}")
    return _json_sor([{"role": "user", "content": istek}])
