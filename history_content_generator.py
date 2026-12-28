"""
Tarih Kanalı İçerik Üreticisi
Claude API ile tarihsel içerik üretir, başarısız olursa Gemini kullanır.
"""

import json, os, re
from datetime import datetime


def get_client():
    from config import ANTHROPIC_API_KEY
    import anthropic
    # anthropic SDK v1.0+ http_client artık httpx2 bekliyor — anthropic.DefaultHttpxClient
    # (SDK'nın kendi re-export'u) bunu doğru şekilde sağlıyor.
    http = anthropic.DefaultHttpxClient(verify=False)
    return anthropic.Anthropic(api_key=ANTHROPIC_API_KEY, http_client=http)


def get_best_format(analytics_data: dict = None) -> str:
    if not analytics_data:
        return "timeline"
    format_views = {}
    for fmt, data in analytics_data.get("formats", {}).items():
        views = data.get("total_views", 0)
        count = data.get("video_count", 1)
        format_views[fmt] = views / count if count > 0 else 0
    if not format_views:
        return "timeline"
    best = max(format_views, key=format_views.get)
    print(f"  → En iyi format: {best} ({format_views[best]:.0f} ort. izlenme)")
    return best


def load_used_topics() -> list:
    """Daha önce kullanılmış konuları yükle."""
    try:
        path = "data/tarih_used_topics.json"
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except: pass
    return []


def save_used_topic(topic: str):
    """Kullanılan konuyu kaydet."""
    try:
        path = "data/tarih_used_topics.json"
        os.makedirs("data", exist_ok=True)
        topics = load_used_topics()
        topics.append({"topic": topic, "date": datetime.now().isoformat()})
        topics = topics[-100:]  # Son 100 konu
        with open(path, "w", encoding="utf-8") as f:
            json.dump(topics, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"  ⚠ Konu kayıt hata: {e}")


def load_youtube_uploaded_topics() -> list:
    """YouTube'a yüklenen videoların başlıklarını çeker."""
    topics = []
    try:
        hist_path = "data/tarih_history.json"
        import os as _os, json as _json
        if _os.path.exists(hist_path):
            with open(hist_path,"r",encoding="utf-8") as f:
                hist = _json.load(f)
            topics = [h.get("title","") for h in hist if h.get("title")]
    except: pass
    return topics


def build_prompt(topic, format_type, today, source_extract: str = None, source_title: str = None):
    used = load_used_topics()
    used_list = ", ".join([t["topic"] for t in used[-50:]]) if used else "yok"
    yt_topics = load_youtube_uploaded_topics()
    yt_list = ", ".join(yt_topics[-30:]) if yt_topics else "yok"
    topic_prompt = f'Konu: "{topic}"' if topic else f"İlginç, az bilinen, sürpriz bir tarih konusu seç."
    format_descriptions = {
        "timeline":    "Kronolojik sırayla gelişen olaylar (başlangıç → gelişme → sonuç)",
        "illustrated": "Tek bir olay veya kişi hakkında derin anlatım",
        "map":         "Coğrafi konumu olan bir olay veya savaş/keşif",
        "simple":      "Kısa ve çarpıcı tarih bilgisi",
    }
    fmt_desc = format_descriptions.get(format_type, format_descriptions["timeline"])

    if source_extract:
        source_block = f"""
KAYNAK (Wikipedia — "{source_title}"):
\"\"\"
{source_extract[:3000]}
\"\"\"

KRİTİK — DOĞRULUK KURALI:
- Senaryodaki TÜM tarih, isim, sayı, olay ve iddialar SADECE yukarıdaki kaynaktan gelmeli.
- Kaynakta olmayan hiçbir spesifik detayı (tarih, rakam, isim) UYDURMA.
- Kaynakta net olmayan bir nokta varsa, spesifik uydurma detay yerine genel/muğlak bir ifade kullan.
- Kaynağı YouTube Shorts diline çevir ama içeriğini değiştirme, abartma veya yanlış aktarma.
"""
    else:
        source_block = """
KRİTİK — DOĞRULUK KURALI:
- Bu konu için doğrulanmış bir kaynak bulunamadı.
- SADECE yaygın olarak bilinen, tartışmasız, ansiklopedik düzeyde kesin tarihi olgulara dayan.
- Emin olmadığın, nadir/tartışmalı/spesifik detayları (kesin tarih, rakam, alıntı) UYDURMA — genel ifade kullan.
"""

    return f"""
Sen YouTube Shorts için Türkçe tarih videoları üreten bir içerik üreticisisin.

{topic_prompt}

Video formatı: {fmt_desc}
{source_block}
KRİTİK KURALLAR:
1. FARKLI ve AZ BİLİNEN bir konu seç — izleyiciyi şaşırtacak, "bunu bilmiyordum" dedirtecek
2. Başlık merak uyandırmalı, soru formatında veya şaşırtıcı bir iddia içermeli
3. Her segment kısa, vurucu, sinematik olmalı — belgesel anlatıcı tonu
4. narration alanı TTS için doğal konuşma dili olmalı — kısa ve etkili cümleler
5. full_narration TOPLAM 130-160 kelime olmalı (60 saniye video için kritik!)
6. Türkçe karakterleri doğru kullan: ğ, ü, ş, ı, ö, ç
7. Her segment için "visual" alanını İNGİLİZCE yaz — sahne illüstrasyonu için kullanılacak (ör: "ottoman soldiers marching, dramatic lighting")

Daha önce yüklediklerim (KULLANMA): {yt_list}
Son kullandığım konular (KULLANMA): {used_list}

Sadece JSON döndür (başka hiçbir şey yazma):
{{
  "title": "Video başlığı (max 90 karakter, merak uyandıran, emoji ile)",
  "hook": "İlk 3 saniye - izleyiciyi bağlayacak giriş cümlesi",
  "segments": [
    {{"time": "0-3s",  "text": "Hook cümlesi", "narration": "TTS metni", "visual": "English visual search query"}},
    {{"time": "3-8s",  "text": "Konu girişi",   "narration": "TTS metni", "visual": "English visual search query"}},
    {{"time": "8-20s", "text": "Ana içerik",    "narration": "TTS metni", "visual": "English visual search query"}},
    {{"time": "20-30s","text": "Detay/gelişme", "narration": "TTS metni", "visual": "English visual search query"}},
    {{"time": "30-45s","text": "Sonuç/etki",    "narration": "TTS metni", "visual": "English visual search query"}},
    {{"time": "45-55s","text": "İlginç detay",  "narration": "TTS metni", "visual": "English visual search query"}},
    {{"time": "55-60s","text": "İzleyiciye soru", "narration": "Konuyla ilgili merak uyandıran bir soru sor: Siz ne düşünüyorsunuz? Yorumlarda paylaşın!", "visual": "close up camera, dramatic"}}
  ],
  "full_narration": "Tam anlatım metni (TTS için, 130-160 kelime). Son cümle mutlaka izleyiciye yönelik bir soru olmalı — örn: Siz bu konuda ne düşünüyorsunuz? Yorumlarda buluşalım!",
  "description": "YouTube açıklaması (200-300 karakter)",
  "tags": ["tarih", "shorts", "ilginç"],
  "hashtags": ["#tarih", "#shorts", "#ilginçbilgiler"],
  "topic": "konu adı",
  "period": "dönem (örn: Osmanlı, Roma, Modern)",
  "format": "{format_type}",
  "background_color": "#1a0a05",
  "accent_color": "#d97706"
}}"""


def parse_response(text):
    import re as _re, json as _json
    if "```json" in text: text = text.split("```json")[1].split("```")[0]
    elif "```" in text:   text = text.split("```")[1].split("```")[0]
    text = text.strip()
    try:
        return _json.loads(text)
    except _json.JSONDecodeError:
        pass
    fixed = text.replace('\r\n', '\n').replace('\r', '\n')
    fixed = _re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', fixed)
    try:
        return _json.loads(fixed)
    except _json.JSONDecodeError:
        pass
    match = _re.search(r'\{[\s\S]*\}', fixed)
    if match:
        try:
            return _json.loads(match.group())
        except _json.JSONDecodeError:
            pass
    raise _json.JSONDecodeError("JSON parse basarisiz", text, 0)



def _explain_ai_failure(e_claude, e_gemini, e_groq) -> str:
    """3 sağlayıcının da başarısız olma sebebini anlaşılır bir Türkçe mesaja çevirir.
    Hangi kategoriye uysa da sonunda üçünün ham hata metnini de ekler — böylece
    Railway loglarına bakmadan, doğrudan bu mesajdan hangi sağlayıcının neden
    başarısız olduğu görülebilir (örn. biri bütçe, diğeri yanlış model adı olabilir)."""
    all_text = f"{e_claude} | {e_gemini} | {e_groq}".lower()
    detail = f"\n\nAyrıntı — Claude: {str(e_claude)[:200]} | Gemini: {str(e_gemini)[:200]} | Groq: {str(e_groq)[:200]}"

    if "you have reached your" in all_text or "spend limit" in all_text or "credit balance" in all_text:
        return ("Anthropic hesabının kullanım/harcama limiti dolmuş görünüyor. "
                "console.anthropic.com → Plans & Billing'ten kredi yükle." + detail)
    if "rate_limit" in all_text or "429" in all_text or "too many requests" in all_text:
        return "API istek limiti (rate limit) doldu — birkaç dakika sonra tekrar denenmeli." + detail
    if "gemini_api_key bulunamadı" in all_text and "groq_api_key bulunamadı" in all_text:
        return ("Claude başarısız oldu ve GEMINI_API_KEY / GROQ_API_KEY tanımlı değil, "
                "yani gerçek bir yedek sağlayıcı yok. Railway'de bu key'lerden birini "
                "eklersen Claude limite takıldığında sistem otomatik ona geçer." + detail)
    return f"Claude, Gemini ve Groq hepsi başarısız:{detail}"


def generate_with_claude(prompt):
    client = get_client()
    msg = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=3000,
        messages=[{"role": "user", "content": prompt}]
    )
    return msg.content[0].text.strip()


def generate_with_gemini(prompt):
    """Gemini API ile içerik üretir."""
    try:
        gemini_key = os.environ.get("GEMINI_API_KEY", "")
        if not gemini_key:
            try:
                from config import GEMINI_API_KEY
                gemini_key = GEMINI_API_KEY
            except: pass
        if not gemini_key:
            raise ValueError("GEMINI_API_KEY bulunamadı")

        import requests
        # Birkaç model dene
        models = [
            "gemini-3.1-flash-lite",
            "gemini-2.5-flash",
            "gemini-3.5-flash",
        ]
        for model in models:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"
                body = {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"maxOutputTokens": 3000, "temperature": 0.9}
                }
                r = requests.post(url, json=body, timeout=30, verify=False)
                if r.status_code == 429:
                    print(f"  ⚠ Gemini {model} rate limit, 20s bekliyor...")
                    import time; time.sleep(20)
                    r = requests.post(url, json=body, timeout=30, verify=False)
                if r.status_code == 200:
                    data = r.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                    print(f"  ✅ Gemini {model} başarılı")
                    return text
                else:
                    print(f"  ⚠ Gemini {model} HTTP {r.status_code}")
            except Exception as me:
                print(f"  ⚠ Gemini {model} hata: {me}")
                continue
        raise Exception("Tüm Gemini modelleri başarısız")
    except Exception as e:
        raise Exception(f"Gemini hata: {e}")


def wiki_search_topic(query: str, lang: str = "tr") -> dict | None:
    """
    Wikipedia'da konuyu arar, en iyi eşleşen maddenin özetini döner.
    Bulamazsa None döner (konu doğrulanamadı demektir).
    """
    import requests
    try:
        s = requests.get(
            f"https://{lang}.wikipedia.org/w/api.php",
            params={"action": "query", "list": "search", "srsearch": query,
                    "format": "json", "srlimit": 1},
            timeout=10, verify=False,
            headers={"User-Agent": "TarihKanaliBot/1.0"}
        )
        hits = s.json().get("query", {}).get("search", [])
        if not hits:
            return None
        title = hits[0]["title"]

        r = requests.get(
            f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(title)}",
            timeout=10, verify=False,
            headers={"User-Agent": "TarihKanaliBot/1.0"}
        )
        if r.status_code != 200:
            return None
        data = r.json()
        if data.get("type") == "disambiguation":
            return None
        extract = data.get("extract", "")
        if not extract or len(extract) < 80:
            return None
        return {
            "title":   data.get("title", title),
            "extract": extract,
            "url":     data.get("content_urls", {}).get("desktop", {}).get("page", ""),
            "lang":    lang,
        }
    except Exception as e:
        print(f"  ⚠ Wikipedia arama hatası ({lang}): {e}")
        return None


def wiki_full_extract(title: str, lang: str = "tr", max_chars: int = 7000) -> str | None:
    """
    Uzun format (10dk) senaryolar için REST özeti yetersiz kalır — maddenin
    tam düz-metin içeriğini (action API, explaintext) çeker. Bulamazsa None.
    """
    import requests
    try:
        r = requests.get(
            f"https://{lang}.wikipedia.org/w/api.php",
            params={"action": "query", "prop": "extracts", "explaintext": 1,
                    "titles": title, "format": "json"},
            timeout=15, verify=False,
            headers={"User-Agent": "TarihKanaliBot/1.0"}
        )
        if r.status_code != 200:
            return None
        pages = r.json().get("query", {}).get("pages", {})
        for page in pages.values():
            text = page.get("extract", "")
            if text and len(text) > 200:
                return text[:max_chars]
        return None
    except Exception as e:
        print(f"  ⚠ Wikipedia tam metin hatası ({lang}): {e}")
        return None


def _suggest_topic_candidates(used_list: str, yt_list: str, n: int = 5, attempt: int = 0) -> list:
    """AI'dan TEK çağrıda birden fazla konu adayı ister (API çağrısını azaltmak için)."""
    variety_hint = (
        "" if attempt == 0 else
        " (Önceki adaylar Wikipedia'da doğrulanamadı — FARKLI ve Wikipedia'da kesinlikle "
        "maddesi olan, daha bilinen konular seç.)"
    )
    prompt = f"""YouTube Shorts için ilginç, az bilinen ama GERÇEK {n} adet Türkçe tarih konusu öner.{variety_hint}
Her biri Wikipedia'da kesinlikle bir maddesi olan, doğrulanabilir bir olay/kişi/dönem olmalı — uydurma olmasın.

Daha önce kullanılanlar (SEÇME): {used_list}
Daha önce yüklenenler (SEÇME): {yt_list}

SADECE her satırda bir konu adı olacak şekilde {n} satır yaz, numara/açıklama/başka hiçbir şey ekleme.
Örnek:
Bizans-Sasani Savaşları
İstanbul'un Su Kemerleri"""

    for fn in (generate_with_claude, generate_with_gemini, generate_with_groq):
        try:
            text = fn(prompt).strip()
            lines = [l.strip().strip('"').lstrip("-•*0123456789.) ").strip()
                     for l in text.split("\n")]
            candidates = [l for l in lines if 3 < len(l) < 100]
            if candidates:
                return candidates[:n]
        except Exception as e:
            print(f"  ⚠ Konu önerisi hatası: {e}")
    return []


def pick_verified_topic(hint: str = None, max_attempts: int = 2) -> dict | None:
    """
    Konu belirler ve Wikipedia'da doğrular.
    hint verilmişse önce onu dener (AI çağrısı yok). Doğrulanamazsa AI'dan TEK
    çağrıda birden fazla aday ister, hepsini Wikipedia'da (ücretsiz) dener —
    API çağrı sayısını düşük tutmak için.
    Döner: {"topic": ..., "wiki": {"title","extract","url"}} veya None (doğrulanamadı).
    """
    if hint:
        wiki = wiki_search_topic(hint, lang="tr") or wiki_search_topic(hint, lang="en")
        if wiki:
            print(f"  ✅ Kaynak doğrulandı: {wiki['title']} ({wiki['url']})")
            return {"topic": hint, "wiki": wiki}
        print(f"  ⚠ Verilen konu doğrulanamadı, AI önerisine geçiliyor: {hint}")

    used = load_used_topics()
    used_list = ", ".join([t["topic"] for t in used[-50:]]) if used else "yok"
    yt_list = ", ".join(load_youtube_uploaded_topics()[-30:]) or "yok"

    for attempt in range(max_attempts):
        candidates = _suggest_topic_candidates(used_list, yt_list, n=5, attempt=attempt)
        for candidate in candidates:
            wiki = wiki_search_topic(candidate, lang="tr") or wiki_search_topic(candidate, lang="en")
            if wiki:
                print(f"  ✅ Kaynak doğrulandı: {wiki['title']} ({wiki['url']})")
                return {"topic": candidate, "wiki": wiki}
        print(f"  ⚠ Bu turda doğrulanan aday yok ({attempt+1}/{max_attempts})")
    return None


def pick_verified_topic_long(hint: str = None, max_attempts: int = 2) -> dict | None:
    """
    Uzun format (10dk) için konu doğrular; kısa özet yerine maddenin tam
    metnini çeker, böylece 1300-1500 kelimelik senaryo uydurma detay
    eklemeden yeterli doğrulanmış malzemeye sahip olur.
    """
    base = pick_verified_topic(hint, max_attempts)
    if not base:
        return None
    wiki = base["wiki"]
    full = wiki_full_extract(wiki["title"], lang=wiki.get("lang", "tr"), max_chars=7000)
    if full and len(full) > len(wiki["extract"]):
        wiki = {**wiki, "extract": full}
    base["wiki"] = wiki
    return base


def generate_with_groq(prompt):
    """Groq API ile içerik üretir (son çare)."""
    try:
        groq_key = os.environ.get("GROQ_API_KEY", "")
        if not groq_key:
            try:
                from config import GROQ_API_KEY
                groq_key = GROQ_API_KEY
            except: pass
        if not groq_key:
            raise ValueError("GROQ_API_KEY bulunamadı")

        import requests
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
        body = {
            "model": "openai/gpt-oss-120b",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 3000,
            "temperature": 0.9,
        }
        r = requests.post(url, json=body, headers=headers, timeout=30, verify=False)
        if r.status_code != 200:
            raise Exception(f"Groq HTTP {r.status_code}: {r.text[:200]}")
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        raise Exception(f"Groq hata: {e}")


def _run_provider_cascade(prompt: str) -> dict:
    """Claude → Gemini → Groq sırayla dener. Boş yanıt veya JSON parse hatası
    da o sağlayıcının başarısız sayılmasına yol açar, bir sonrakine geçilir.
    Hepsi başarısız olursa anlaşılır bir Türkçe mesajla Exception fırlatır."""
    from uretim_durumu import uretim_duraklatildi, UretimDuraklatildi
    if uretim_duraklatildi():
        raise UretimDuraklatildi()

    providers = [
        ("Claude", generate_with_claude),
        ("Gemini", generate_with_gemini),
        ("Groq",   generate_with_groq),
    ]
    errors  = {}
    content = None
    for name, fn in providers:
        try:
            print(f"  → {name} ile içerik üretiliyor...")
            text = fn(prompt)
            if not text or not text.strip():
                raise Exception(f"{name} boş yanıt döndürdü")
            content = parse_response(text)
            print(f"  ✅ {name} başarılı")
            break
        except Exception as e:
            print(f"  ⚠ {name} hata: {e}")
            errors[name] = e

    if content is None:
        raise Exception(_explain_ai_failure(
            errors.get("Claude", "denenmedi"),
            errors.get("Gemini", "denenmedi"),
            errors.get("Groq", "denenmedi"),
        ))
    return content


def generate_history_content(topic: str = None, format_type: str = "timeline") -> dict:
    today = datetime.now().strftime("%d %B")

    # Konuyu Wikipedia ile doğrula — script yazılmadan ÖNCE
    print("  → Konu doğrulanıyor (Wikipedia)...")
    verified = pick_verified_topic(hint=topic)
    if verified:
        topic_final    = verified["topic"]
        source_extract = verified["wiki"]["extract"]
        source_title   = verified["wiki"]["title"]
        source_url     = verified["wiki"]["url"]
    else:
        print("  ⚠ Kaynak doğrulanamadı, genel bilgi kısıtıyla devam ediliyor")
        topic_final    = topic
        source_extract = None
        source_title   = None
        source_url     = None

    prompt  = build_prompt(topic_final, format_type, today, source_extract, source_title)
    content = _run_provider_cascade(prompt)
    content["format"]       = format_type
    content["generated_at"] = datetime.now().isoformat()
    content["verified"]     = bool(source_url)
    content["source_url"]   = source_url
    # Konuyu kaydet
    save_used_topic(content.get("topic", content.get("title", "bilinmiyor")))
    return content


def build_prompt_long(topic, today, source_extract: str = None, source_title: str = None):
    """10 dakikalık uzun-format video için senaryo prompt'u — build_prompt'un
    daha fazla segment/kelime hedefleyen, uzun Wikipedia metnine dayanan hali."""
    used = load_used_topics()
    used_list = ", ".join([t["topic"] for t in used[-50:]]) if used else "yok"
    yt_topics = load_youtube_uploaded_topics()
    yt_list = ", ".join(yt_topics[-30:]) if yt_topics else "yok"
    topic_prompt = f'Konu: "{topic}"' if topic else "İlginç, derinlemesine anlatılabilecek bir tarih konusu seç."

    if source_extract:
        source_block = f"""
KAYNAK (Wikipedia — "{source_title}", maddenin tam metni):
\"\"\"
{source_extract}
\"\"\"

KRİTİK — DOĞRULUK KURALI:
- Senaryodaki TÜM tarih, isim, sayı, olay ve iddialar SADECE yukarıdaki kaynaktan gelmeli.
- Kaynakta olmayan hiçbir spesifik detayı (tarih, rakam, isim) UYDURMA.
- Kaynak 10 dakikalık anlatım için yeterli değilse, metni UZATMAK için şunları kullan:
  sahnenin atmosferini betimleme, olayın önemini/etkisini tartışma, dönemin genel
  bağlamını açıklama, izleyiciye yönelik düşündürücü sorular — ama bunu yaparken
  YENİ bir somut tarihi iddia (tarih, rakam, isim) UYDURMA.
"""
    else:
        source_block = """
KRİTİK — DOĞRULUK KURALI:
- Bu konu için doğrulanmış bir kaynak bulunamadı.
- SADECE yaygın olarak bilinen, tartışmasız, ansiklopedik düzeyde kesin tarihi olgulara dayan.
- Emin olmadığın, nadir/tartışmalı/spesifik detayları (kesin tarih, rakam, alıntı) UYDURMA.
"""

    return f"""
Sen YouTube için Türkçe, 10 dakikalık uzun-format tarih videoları üreten bir içerik üreticisisin.

{topic_prompt}
{source_block}
KRİTİK KURALLAR:
1. Bu UZUN FORMAT bir video — Shorts değil, 16:9 normal YouTube videosu.
2. full_narration TOPLAM 1300-1600 KELİME olmalı (yaklaşık 10 dakikalık konuşma).
3. segments listesi 16-20 segment içermeli, her biri ~45-60 saniyelik bir bölüm.
4. Belgesel anlatıcı tonu — gerilim, merak, dramatik duraklamalar kullan.
5. narration alanı TTS için doğal konuşma dili olmalı.
6. Türkçe karakterleri doğru kullan: ğ, ü, ş, ı, ö, ç.
7. Her segment için "visual" alanını İNGİLİZCE yaz (sahne illüstrasyonu için).
8. Son segment izleyiciye yönelik bir soru/çağrı ile bitmeli.

Daha önce yüklediklerim (KULLANMA): {yt_list}
Son kullandığım konular (KULLANMA): {used_list}

Sadece JSON döndür (başka hiçbir şey yazma):
{{
  "title": "Video başlığı (max 90 karakter, merak uyandıran)",
  "hook": "İlk 5 saniye - izleyiciyi bağlayacak giriş cümlesi",
  "segments": [
    {{"text": "Bölüm özeti", "narration": "TTS metni (~80-100 kelime)", "visual": "English visual description"}}
  ],
  "full_narration": "Tam anlatım metni (TTS için, 1300-1600 kelime)",
  "description": "YouTube açıklaması (300-500 karakter)",
  "tags": ["tarih", "belgesel", "ilginç"],
  "hashtags": ["#tarih", "#belgesel"],
  "topic": "konu adı",
  "period": "dönem (örn: Osmanlı, Roma, Modern)",
  "format": "longform",
  "background_color": "#1a0a05",
  "accent_color": "#d97706"
}}"""


def generate_history_content_long(topic: str = None) -> dict:
    """10 dakikalık uzun-format (16:9) video için senaryo üretir."""
    today = datetime.now().strftime("%d %B")

    print("  → Konu doğrulanıyor (Wikipedia, uzun metin)...")
    verified = pick_verified_topic_long(hint=topic)
    if verified:
        topic_final    = verified["topic"]
        source_extract = verified["wiki"]["extract"]
        source_title   = verified["wiki"]["title"]
        source_url     = verified["wiki"]["url"]
    else:
        print("  ⚠ Kaynak doğrulanamadı, genel bilgi kısıtıyla devam ediliyor")
        topic_final    = topic
        source_extract = None
        source_title   = None
        source_url     = None

    prompt  = build_prompt_long(topic_final, today, source_extract, source_title)
    content = _run_provider_cascade(prompt)
    content["format"]       = "longform"
    content["generated_at"] = datetime.now().isoformat()
    content["verified"]     = bool(source_url)
    content["source_url"]   = source_url
    save_used_topic(content.get("topic", content.get("title", "bilinmiyor")))
    return content


def update_format_analytics(format_type: str, views: int, likes: int):
    analytics_file = "data/tarih_analytics.json"
    os.makedirs("data", exist_ok=True)
    analytics = {}
    if os.path.exists(analytics_file):
        with open(analytics_file, "r", encoding="utf-8") as f:
            analytics = json.load(f)
    if "formats" not in analytics:
        analytics["formats"] = {}
    if format_type not in analytics["formats"]:
        analytics["formats"][format_type] = {"total_views": 0, "total_likes": 0, "video_count": 0}
    analytics["formats"][format_type]["total_views"]  += views
    analytics["formats"][format_type]["total_likes"]  += likes
    analytics["formats"][format_type]["video_count"]  += 1
    analytics["formats"][format_type]["last_updated"]  = datetime.now().isoformat()
    with open(analytics_file, "w", encoding="utf-8") as f:
        json.dump(analytics, f, ensure_ascii=False, indent=2)
    print(f"  ✅ Analytics güncellendi: {format_type} → {views} izlenme")


if __name__ == "__main__":
    print("Test: Tarih içeriği üretiliyor...")
    content = generate_history_content(format_type="timeline")
    print(f"Başlık: {content['title']}")
    print(f"Hook: {content['hook']}")
