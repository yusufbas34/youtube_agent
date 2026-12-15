"""GitHub Actions'ta çalışır: projeyi okur → eksik görselleri arar → seslendirir → kurgular → uzun video + Shorts
render eder → Tarihten Notlar kanalına yükler → Telegram'a bildirir.
Kullanım: python -m otomatik.uret <slug> <proje_klasoru>   (belgesel-video/ içinden)"""
import json, os, shutil, subprocess, sys, time, traceback
from pathlib import Path

import requests

from . import gorsel_ara, miks, muzik, seslendir, zaman

KOK = Path(__file__).resolve().parent.parent      # belgesel-video/
REPO = KOK.parent


def bildir(m: str):
    print(m, flush=True)
    tok, cid = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and cid:
        try:
            requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": cid, "text": m, "disable_web_page_preview": True}, timeout=15)
        except Exception:
            pass


def calis(komut, **kw):
    r = subprocess.run(komut, cwd=kw.pop("cwd", KOK), capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, komut[:4]))}:\n{(r.stderr or r.stdout)[-1500:]}")
    return r.stdout


def normalle(ham: Path, hedef: Path):
    calis(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(ham), "-vf", "scale='min(2400,iw)':-2", "-frames:v", "1", "-q:v", "3", str(hedef)])


def gorselleri_hazirla(p, proje_dir: Path, is_dir: Path):
    gdir = is_dir / "gorseller"
    gdir.mkdir(parents=True, exist_ok=True)
    yuklenen = {f.stem: f for f in (proje_dir / "gorseller").glob("*")} if (proje_dir / "gorseller").exists() else {}
    dosya, kunye, kullanilan, bulunamayan = {}, [], set(), []
    for g in p["gorseller"]:
        hedef = gdir / f"{g['id']}.jpg"
        try:
            if g["id"] in yuklenen:
                normalle(yuklenen[g["id"]], hedef)
                dosya[g["id"]] = {"dosya": hedef.name, "temsili": g.get("temsili", False)}
                continue
            s = gorsel_ara.bul(g.get("arama") or g["aciklama"], kullanilan)
            if not s:
                bulunamayan.append(g["aciklama"])
                continue
            kullanilan.add(s["anahtar"])
            ham = gdir / f".ham_{g['id']}"
            ham.write_bytes(gorsel_ara.indir(s["url"]))
            normalle(ham, hedef)
            ham.unlink()
            dosya[g["id"]] = {"dosya": hedef.name, "temsili": True}
            kunye.append(s)
        except Exception as e:
            print("görsel", g["id"], e)
            bulunamayan.append(g["aciklama"])
    return dosya, kunye, bulunamayan


def render(komp, cikis, ek=()):
    calis(["npx", "remotion", "render", "src/index.ts", komp, str(cikis), "--log=error", f"--concurrency={min(4, os.cpu_count() or 2)}", *ek], timeout=5 * 3600)


def yukle(baslik, aciklama, etiketler, hashtagler, video, kucuk=None):
    os.chdir(REPO)
    sys.path.insert(0, str(REPO))
    import token_manager
    token_manager.setup_tokens()
    from uploader import run_upload
    from channel_config import TARIH_CHANNEL_ID
    cp = {"title": baslik, "description": aciklama, "tags": etiketler, "hashtags": hashtagler}
    try:
        return run_upload(cp, str(video), scheduled_time=None, channel_id=TARIH_CHANNEL_ID, channel="tarih",
                          thumbnail_path=str(kucuk) if kucuk else None)
    finally:
        os.chdir(KOK)


def main(slug: str, proje_dir: str):
    t0 = time.time()
    proje_dir = Path(proje_dir).resolve()
    p = json.loads((proje_dir / "proje.json").read_text(encoding="utf-8"))
    is_dir = KOK / "is" / slug
    (is_dir / "ses").mkdir(parents=True, exist_ok=True)
    out = is_dir / "out"
    out.mkdir(exist_ok=True)
    bildir(f"🎬 {p['konu']}: üretim başladı (GitHub).")

    # 1) Görseller
    gorsel_dosya, kunye, bulunamayan = gorselleri_hazirla(p, proje_dir, is_dir)
    bildir(f"🖼 Görseller hazır: {len(gorsel_dosya)}/{len(p['gorseller'])}" + (f" (bulunamayan {len(bulunamayan)}: yerine diğer görseller/grafikler)" if bulunamayan else ""))
    if not gorsel_dosya:
        raise RuntimeError("Hiç görsel yok.")
    pub = KOK / "public" / "gorseller"
    if pub.is_symlink() or pub.exists():
        pub.unlink() if pub.is_symlink() else shutil.rmtree(pub)
    pub.symlink_to(is_dir / "gorseller", target_is_directory=True)

    # 2) Seslendirme
    ses = {}
    for s in p["sahneler"]:
        ses[s["id"]] = seslendir.seslendir(s["metin"], str(is_dir / "ses" / f"{s['id']}.mp3"))
    kisa = seslendir.seslendir(p["shorts"]["metin"], str(is_dir / "ses" / "shorts.mp3"))
    bildir(f"🎙 Seslendirme bitti ({sum(a['sure'] for a in ses.values()) / 60:.1f} dk + Shorts {kisa['sure']:.0f} sn).")

    # 3) Kurgu, müzik, miks
    z, yerler, mbolum, dusus, toplam = zaman.uzun(p, ses, gorsel_dosya)
    (KOK / "src/kurgu/zaman.json").write_text(json.dumps(z, ensure_ascii=False), encoding="utf-8")
    muzik.uret(mbolum, toplam, str(is_dir / "muzik.wav"), dusus)
    lu = miks.miksle([(str(is_dir / "ses" / f"{i}.mp3"), b) for i, b in yerler], str(is_dir / "muzik.wav"), toplam,
                     str(out / "miks.wav"), str(out / "anlatim.wav"))
    zs, ktoplam = zaman.shorts(p, kisa, gorsel_dosya)
    (KOK / "src/kurgu/shorts.json").write_text(json.dumps(zs, ensure_ascii=False), encoding="utf-8")
    muzik.uret([(0, ktoplam, "gerilim")], ktoplam, str(is_dir / "muzik_kisa.wav"), tohum=11)
    miks.miksle([(str(is_dir / "ses" / "shorts.mp3"), 0.3)], str(is_dir / "muzik_kisa.wav"), ktoplam,
                str(out / "miks_kisa.wav"), str(out / "anlatim_kisa.wav"))
    bildir(f"🎼 Kurgu hazır: {toplam / 60:.1f} dk, {len(z['cekimler'])} çekim; ses {lu:.1f} LUFS.")

    # 4) Render
    parcalar = []
    for i, b in enumerate(z["bolumler"], 1):
        t1 = time.time()
        c = out / f"{b['ad']}.mp4"
        render("Belgesel", c, [f"--frames={b['bas']}-{b['bit'] - 1}", "--muted", "--crf=18"])
        parcalar.append(c)
        bildir(f"🎥 Bölüm {i}/{len(z['bolumler'])} bitti ({(time.time() - t1) / 60:.0f} dk).")
    (out / "liste.txt").write_text("".join(f"file '{x.name}'\n" for x in parcalar))
    uzun_video = out / f"{slug}.mp4"
    calis(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(out / "liste.txt"), "-i", str(out / "miks.wav"),
           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(uzun_video)])
    render("Shorts", out / "shorts_sessiz.mp4", ["--muted", "--crf=20"])
    kisa_video = out / f"{slug}_shorts.mp4"
    calis(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(out / "shorts_sessiz.mp4"), "-i", str(out / "miks_kisa.wav"), "-map", "0:v", "-map", "1:a",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(kisa_video)])
    kr = p.get("kucuk_resim", {})
    gid = kr.get("gorsel") if kr.get("gorsel") in gorsel_dosya else next(iter(gorsel_dosya))
    props = {"resim": f"gorseller/{gorsel_dosya[gid]['dosya']}", **{k: kr[k] for k in ("ust", "baslik", "vurgu", "slogan") if kr.get(k)}}
    kucuk = out / "kucuk_resim.jpg"
    calis(["npx", "remotion", "still", "src/index.ts", "KucukResim", str(kucuk), "--image-format=jpeg", "--jpeg-quality=92", "--log=error",
           f"--props={json.dumps(props, ensure_ascii=False)}"])
    bildir(f"✅ Videolar hazır ({(time.time() - t0) / 60:.0f} dk). YouTube'a yükleniyor...")

    # 5) Yükleme
    y = p["yayin"]
    gorsel_notu = ("\n\nGÖRSELLER\nTarihî görseller kamu malıdır; \"Temsilî görsel\" yazan kareler döneme ait benzer sahnelerdir. "
                   "Haritalar ve grafikler bu video için hazırlanmıştır.\n" +
                   "\n".join(f"• {k['yazar']} — {k['sayfa']} ({k['lisans']})" for k in kunye))
    aciklama = (y["description"] + gorsel_notu)[:4900]
    r1 = yukle(y["title"], aciklama, y.get("tags", []), y.get("hashtags", []), uzun_video, kucuk)
    r2 = yukle((p["shorts"].get("kanca") or y["title"])[:90] + " #shorts",
               f"{p['shorts'].get('kanca', '')}\n\nBelgeselin tamamı: {r1.get('url', '')}", y.get("tags", [])[:10],
               ["#shorts"] + y.get("hashtags", [])[:3], kisa_video)
    bildir(f"🎉 Yüklendi!\nBelgesel: {r1.get('url', '')}\nShorts: {r2.get('url', '')}")


if __name__ == "__main__":
    try:
        main(sys.argv[1], sys.argv[2])
    except Exception as e:
        traceback.print_exc()
        bildir(f"❌ Üretim hatası: {str(e)[:800]}")
        sys.exit(1)
