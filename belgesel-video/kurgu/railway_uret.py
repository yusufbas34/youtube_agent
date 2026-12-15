"""Railway üzerinde belgeseli baştan üretir ve Tarih kanalına yükler.
Telegram: /belgesel ertugrul
Adımlar: npm kurulum → zaman çizelgesi → müzik → ses miksi → Remotion render (4 bölüm) → birleştir → yükle."""
import json, os, subprocess, time
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent          # belgesel-video/
REPO = KOK.parent


def _calis(komut, cwd=KOK, zaman_asimi=None):
    r = subprocess.run(komut, cwd=cwd, capture_output=True, text=True, timeout=zaman_asimi)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, komut[:4]))} başarısız:\n{(r.stderr or r.stdout)[-1500:]}")
    return r.stdout


def uret(bildir=print) -> Path:
    t0 = time.time()
    if not (KOK / "node_modules").exists():
        bildir("📦 Remotion bağımlılıkları kuruluyor...")
        _calis(["npm", "ci", "--no-audit", "--no-fund"])
    _calis(["npx", "remotion", "browser", "ensure"])
    bildir("🎼 Zaman çizelgesi, müzik ve ses miksi hazırlanıyor...")
    for b in ("zaman_uret.py", "muzik_uret.py", "ses_miks.py"):
        _calis(["python", f"kurgu/{b}"])
    z = json.load(open(KOK / "src/kurgu/zaman.json"))
    parcalar = []
    for i, b in enumerate(z["bolumler"], 1):
        bildir(f"🎥 Bölüm {i}/{len(z['bolumler'])} render ediliyor...")
        cikis = KOK / f"out/{b['ad']}.mp4"
        _calis(["npx", "remotion", "render", "src/index.ts", "Belgesel", str(cikis),
                f"--frames={b['bas']}-{b['bit'] - 1}", "--muted", "--crf=18", "--concurrency=50%"], zaman_asimi=4 * 3600)
        parcalar.append(cikis)
    liste = KOK / "out/liste.txt"
    liste.write_text("".join(f"file '{p.name}'\n" for p in parcalar))
    son = KOK / "out/ertugrul_belgesel.mp4"
    _calis(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(liste), "-i", str(KOK / "out/miks.wav"),
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest",
            "-movflags", "+faststart", str(son)])
    bildir(f"✅ Video hazır ({(time.time() - t0) / 60:.0f} dk).")
    return son


def indir(url: str, bildir=print) -> Path:
    """Önceden render edilmiş videoyu (GitHub sürüm eki) indirir — Railway'de saatlerce render etmemek için."""
    import urllib.request
    son = KOK / "out/ertugrul_belgesel.mp4"
    son.parent.mkdir(exist_ok=True)
    bildir("⬇️ Hazır video indiriliyor...")
    gecici = son.with_suffix(".part")
    with urllib.request.urlopen(url, timeout=120) as r, open(gecici, "wb") as f:
        while True:
            parca = r.read(1 << 20)
            if not parca:
                break
            f.write(parca)
    gecici.rename(son)
    bildir(f"✅ İndirildi ({son.stat().st_size / 1e6:.0f} MB).")
    return son


def uret_ve_yukle(bildir=print) -> dict:
    yayin = json.load(open(KOK / "yayin.json", encoding="utf-8"))
    son = None
    if yayin.get("video_url"):
        try:
            son = indir(yayin["video_url"], bildir)
        except Exception as e:
            bildir(f"⚠️ İndirilemedi ({e}), Remotion ile render edilecek...")
    if son is None:
        son = uret(bildir)
    os.chdir(REPO)  # uploader token dosyalarını repo kökünde arar
    from uploader import run_upload
    from channel_config import TARIH_CHANNEL_ID
    kucuk = KOK / yayin.get("kucuk_resim", "")
    cp = {k: yayin[k] for k in ("title", "description", "tags", "hashtags")}
    bildir("📤 Tarih kanalına yükleniyor...")
    return run_upload(cp, str(son), scheduled_time=None, channel_id=TARIH_CHANNEL_ID, channel="tarih",
                      thumbnail_path=str(kucuk) if kucuk.is_file() else None)


if __name__ == "__main__":
    uret()
