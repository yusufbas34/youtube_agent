"""ElevenLabs seslendirme (kelime zamanlarıyla). ELEVENLABS_API_KEY gerekir."""
import base64, json, os, re, subprocess, time
import requests

SES = os.environ.get("BELGESEL_SES", "Zpbxhg6LG47cY8y5BJrf")      # Celil - Turkish Narrator
MODEL = os.environ.get("BELGESEL_SES_MODEL", "eleven_v4")


def _sure(yol):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
                                capture_output=True, text=True).stdout.strip() or 0)


def _kelimeler(hizalama, metin, sure):
    if hizalama and hizalama.get("characters"):
        ch, bs, bt = hizalama["characters"], hizalama["character_start_times_seconds"], hizalama["character_end_times_seconds"]
        out, kel, s0, etiket = [], "", None, False
        for c, s, e in zip(ch, bs, bt):
            if c == "[":
                etiket = True
            if etiket:
                if c == "]":
                    etiket = False
                continue
            if c.isspace():
                if kel.strip():
                    out.append({"w": kel, "s": s0, "e": son})
                kel, s0 = "", None
                continue
            if s0 is None:
                s0 = s
            kel += c
            son = e
        if kel.strip():
            out.append({"w": kel, "s": s0, "e": son})
        if out:
            return out
    # Hizalama yoksa: harf sayısına göre tahmin
    kels = re.sub(r"\[[^\]]*\]", "", metin).split()
    top = sum(len(k) + 1 for k in kels) or 1
    t, out = 0.15, []
    for k in kels:
        d = (sure - 0.3) * (len(k) + 1) / top
        out.append({"w": k, "s": round(t, 3), "e": round(t + d * 0.9, 3)})
        t += d
    return out


def seslendir(metin: str, cikis: str) -> dict:
    """mp3'ü yazar; {'metin','sure','kelimeler'} döner."""
    anahtar = os.environ.get("ELEVENLABS_API_KEY", "")
    if not anahtar:
        raise RuntimeError("ELEVENLABS_API_KEY tanımlı değil.")
    for deneme in range(5):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{SES}/with-timestamps",
                          params={"output_format": "mp3_44100_192"},
                          headers={"xi-api-key": anahtar, "Content-Type": "application/json"},
                          json={"text": metin, "model_id": MODEL}, timeout=300)
        if r.status_code == 200:
            break
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(10 * (deneme + 1))
            continue
        raise RuntimeError(f"ElevenLabs {r.status_code}: {r.text[:300]}")
    else:
        raise RuntimeError("ElevenLabs yanıt vermedi.")
    d = r.json()
    with open(cikis, "wb") as f:
        f.write(base64.b64decode(d["audio_base64"]))
    sure = _sure(cikis)
    return {"metin": metin, "sure": sure, "kelimeler": _kelimeler(d.get("alignment"), metin, sure)}
