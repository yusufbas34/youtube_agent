"""Eksik görselleri kamu malı arşivlerde arar: Met Museum → Wikimedia Commons → Library of Congress.
Her indirilen görselin künyesini (kaynak, lisans, yazar) döndürür."""
import json, re, time, urllib.parse, urllib.request
import html as _html

UA = "TarihtenNotlarBelgesel/1.0 (educational documentary; github.com/yusufbas34/youtube_agent)"


def _get(u, timeout=40):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=timeout)


def _json(u):
    return json.load(_get(u))


def met(q, kullanilan):
    d = _json("https://collectionapi.metmuseum.org/public/collection/v1.1/search?hasImages=true&q=" + urllib.parse.quote(q))
    for oid in (d.get("objectIDs") or [])[:12]:
        if f"met:{oid}" in kullanilan:
            continue
        o = _json(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}")
        time.sleep(0.1)
        if o.get("isPublicDomain") and o.get("primaryImage"):
            return {"anahtar": f"met:{oid}", "url": o["primaryImage"], "sayfa": o.get("objectURL", ""),
                    "yazar": o.get("artistDisplayName") or "The Metropolitan Museum of Art", "lisans": "Public domain (CC0)",
                    "baslik": o.get("title", "")[:120]}


ACIK = re.compile(r"^(public domain|pd|cc0|cc by(-sa)? [0-9.]+|cc-by(-sa)?-[0-9.]+)", re.I)


def commons(q, kullanilan):
    p = {"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 10,
         "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1920, "format": "json", "formatversion": "2"}
    d = _json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p))
    for s in sorted(d.get("query", {}).get("pages", []), key=lambda x: x.get("index", 0)):
        ii = (s.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        g = lambda k: re.sub("<[^>]+>", "", _html.unescape(m.get(k, {}).get("value", "") or "")).strip()
        lis = g("LicenseShortName")
        if f"commons:{s['title']}" in kullanilan or not ACIK.match(lis) or ii.get("width", 0) < 800:
            continue
        return {"anahtar": f"commons:{s['title']}", "url": ii.get("thumburl") or ii["url"], "sayfa": ii.get("descriptionurl", ""),
                "yazar": g("Artist")[:120] or "Wikimedia Commons", "lisans": lis, "baslik": s["title"][5:120]}


def loc(q, kullanilan):
    d = _json("https://www.loc.gov/photos/?fo=json&c=10&q=" + urllib.parse.quote(q))
    for r in d.get("results", []):
        haklar = " ".join(r.get("rights") or []) if isinstance(r.get("rights"), list) else str(r.get("rights", ""))
        if "no known restriction" not in haklar.lower() or f"loc:{r.get('id')}" in kullanilan:
            continue
        try:
            item = _json(r["id"].rstrip("/") + "/?fo=json")
            dosyalar = [f for grp in item.get("resources", [{}])[0].get("files", []) for f in grp if f.get("mimetype") == "image/jpeg"]
            en = max(dosyalar, key=lambda f: f.get("width", 0) or 0)
        except Exception:
            continue
        return {"anahtar": f"loc:{r['id']}", "url": en["url"], "sayfa": r["id"], "yazar": "Library of Congress",
                "lisans": "No known restrictions", "baslik": r.get("title", "")[:120]}


def bul(sorgu: str, kullanilan: set) -> dict | None:
    for kaynak in (met, commons, loc):
        try:
            s = kaynak(sorgu, kullanilan)
            if s:
                return s
        except Exception as e:
            print(f"  {kaynak.__name__} '{sorgu}': {e}")
        time.sleep(1)
    return None


def indir(url: str) -> bytes:
    for i in range(4):
        try:
            return _get(url, timeout=120).read()
        except Exception:
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"indirilemedi: {url}")
