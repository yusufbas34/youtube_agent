"""
Tarih Kanalı Uzun Format (10dk, 16:9) Video Üreticisi
history_video_generator.py'nin (9:16 Shorts) yanına eklenen, dokunmadığı
ayrı bir hat. Aynı içerik üretim/TTS/yükleme altyapısını (generate_tts,
run_upload vb.) kullanır ama kendi 1920x1080 render mantığına sahiptir:
- Tüm segmentler kullanılır (Shorts'taki [:6] sınırı yok)
- Her segment için önce Remotion (SceneWide, 16:9) denenir, yoksa yerel
  illustration_generator_wide.py (PIL) devreye girer
- AI video (Seedance) denemesi YOK — kapsam basitliği için kasıtlı
"""
import os, json, re
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from moviepy.editor import (
    VideoClip, VideoFileClip, AudioFileClip, CompositeAudioClip,
    concatenate_audioclips, concatenate_videoclips
)

from platform_helper import FONT_PATHS, ensure_dirs
from illustration_generator_wide import generate_illustration_wide, pick_template
from remotion_bridge import render_remotion_scene
from history_video_generator import get_font, hex_to_rgb, generate_tts, ease_out, wrap_text, FPS

ensure_dirs()

W, H = 1920, 1080
OUTPUT_DIR       = Path("output/tarih")
NOTES_OUTPUT_DIR = Path("output/notesofhistory")


def make_fallback_image_wide(accent_hex: str, idx: int) -> Image.Image:
    palettes = [
        [(20, 5, 2), (60, 20, 8)], [(2, 8, 25), (8, 30, 60)], [(5, 2, 20), (20, 8, 50)],
        [(25, 12, 2), (60, 35, 8)], [(2, 15, 10), (8, 45, 30)],
    ]
    c1, c2 = palettes[idx % len(palettes)]
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        draw.line([(0, y), (W, y)], fill=(
            int(c1[0]*(1-t)+c2[0]*t), int(c1[1]*(1-t)+c2[1]*t), int(c1[2]*(1-t)+c2[2]*t)))
    ac = hex_to_rgb(accent_hex)
    cx, cy = W // 2, H // 2
    for radius in range(600, 0, -30):
        ratio = 1 - radius / 600
        draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill=(
            int(ac[0]*ratio*0.4+c2[0]*ratio*0.3), int(ac[1]*ratio*0.4+c2[1]*ratio*0.3), int(ac[2]*ratio*0.4+c2[2]*ratio*0.3)))
    return img


def ken_burns_wide(img: Image.Image, t: float, duration: float, zoom_in=True, direction="center") -> np.ndarray:
    p = min(1.0, t / max(duration, 0.01))
    zoom = 1.0 + 0.14*p if zoom_in else 1.14 - 0.14*p
    dirs = {
        "center": (0.5, 0.5), "left": (0.35+0.15*p, 0.5), "right": (0.65-0.15*p, 0.5),
        "up": (0.5, 0.4+0.1*p), "down": (0.5, 0.6-0.1*p),
    }
    cx, cy = dirs.get(direction, (0.5, 0.5))
    nw, nh = int(W*zoom), int(H*zoom)
    zoomed = img.resize((nw, nh), Image.LANCZOS)
    left = max(0, min(int(cx*nw - W/2), nw-W))
    top  = max(0, min(int(cy*nh - H/2), nh-H))
    return np.array(zoomed.crop((left, top, left+W, top+H)))


def add_overlay_wide(frame_arr, t, seg_text, seg_dur, accent_hex,
                      title="", period="", seg_idx=0, total=1) -> np.ndarray:
    img = Image.fromarray(frame_arr).convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    ac = hex_to_rgb(accent_hex)

    fi = ease_out(t / 0.5)
    fo = ease_out((seg_dur-t)/0.4) if t > seg_dur-0.4 else 1.0
    alpha = min(fi, fo)

    band_h = 300
    for y in range(band_h):
        a = int(190 * ease_out(1 - y/band_h) * alpha)
        draw.line([(0, H-band_h+y), (W, H-band_h+y)], fill=(0, 0, 0, a))
    for y in range(120):
        a = int(140 * ease_out(1 - y/120) * alpha)
        draw.line([(0, y), (W, y)], fill=(0, 0, 0, a))

    bw = int(W * alpha)
    draw.rectangle([(W-bw)//2, H-6, (W+bw)//2, H], fill=(*ac, int(255*alpha)))

    sp = 26; tw = total*sp; sx = (W-tw)//2; dy = H-36
    for i in range(total):
        cx = sx + i*sp + sp//2
        if i == seg_idx:
            draw.ellipse([cx-7, dy-7, cx+7, dy+7], fill=(*ac, int(255*alpha)))
        else:
            draw.ellipse([cx-3, dy-3, cx+3, dy+3], fill=(180, 180, 180, int(80*alpha)))

    slide = int(20*(1-ease_out(t/0.4)))
    mfont = get_font(46)
    lines = wrap_text(draw, seg_text, mfont, int(W*0.7))
    lh = int(46*1.35)
    th = len(lines)*lh
    ty = H - band_h + 40 + slide

    for line in lines[:4]:
        bb = draw.textbbox((0, 0), line, font=mfont)
        lw = bb[2]
        x = (W-lw)//2
        for ox, oy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
            draw.text((x+ox, ty+oy), line, font=mfont, fill=(0, 0, 0, int(220*alpha)))
        draw.text((x, ty), line, font=mfont, fill=(255, 252, 240, int(255*alpha)))
        ty += lh

    if title:
        clean = re.sub(r'[^\w\s\-\:\!\?\.\,ğüşıöçĞÜŞİÖÇ]', '', title).strip()[:70]
        tf = get_font(30)
        tb = draw.textbbox((0, 0), clean, font=tf)
        tx = (W - tb[2]) // 2
        for ox, oy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
            draw.text((tx+ox, 44+oy), clean, font=tf, fill=(0, 0, 0, int(200*alpha)))
        draw.text((tx, 44), clean, font=tf, fill=(255, 245, 200, int(230*alpha)))

    if period:
        pf = get_font(24)
        ptxt = period.upper()
        pb = draw.textbbox((0, 0), ptxt, font=pf)
        pw = pb[2]
        px = W - pw - 60
        draw.rounded_rectangle([px-12, 30, px+pw+12, 64], radius=6, fill=(0, 0, 0, int(160*alpha)))
        draw.text((px, 36), ptxt, font=pf, fill=(*ac, int(240*alpha)))

    result = Image.alpha_composite(img, overlay)
    return np.array(result.convert("RGB"))


def make_intro_clip_wide(duration: float, title: str, accent_hex: str) -> VideoClip:
    """Basit, logo'suz giriş kartı — gradyan arka plan + ortalı başlık."""
    bg = make_fallback_image_wide(accent_hex, 0)
    draw = ImageDraw.Draw(bg)
    clean = re.sub(r'[^\w\s\-\:\.\!\?\,ğüşıöçĞÜŞİÖÇ]', '', title).strip()[:80]
    fs = 64 if len(clean) < 40 else 50
    tf = get_font(fs)
    lines = wrap_text(draw, clean, tf, int(W*0.75))
    lh = int(fs*1.3)
    ty = H//2 - (len(lines)*lh)//2
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=tf)
        tx = (W - bb[2])//2
        for ox, oy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
            draw.text((tx+ox, ty+oy), line, font=tf, fill=(0, 0, 0))
        draw.text((tx, ty), line, font=tf, fill=(255, 250, 235))
        ty += lh
    frame_arr = np.array(bg)

    def make_frame(t):
        alpha = min(1.0, t/0.5) if t < 0.5 else (max(0.0, (duration-t)/0.4) if t > duration-0.4 else 1.0)
        return (frame_arr * alpha).astype(np.uint8)

    return VideoClip(make_frame, duration=duration)


def create_long_history_video(content: dict, output_path: str = None, channel: str = "tarih") -> str:
    """10 dakikalık, 16:9 uzun format video üretir. Dönüş: video dosya yolu
    (yanında aynı adla .json meta dosyası da yazılır — run_upload bunu okur)."""
    if not output_path:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        if channel == "notesofhistory":
            output_path = f"output/notesofhistory/notes_long_{ts}.mp4"
        else:
            output_path = f"output/tarih/tarih_long_{ts}.mp4"

    out_dir = NOTES_OUTPUT_DIR if channel == "notesofhistory" else OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    title      = content.get("title", "")
    segments   = content.get("segments", [])
    narration  = content.get("full_narration", title)
    period     = content.get("period", "")
    accent_hex = content.get("accent_color", "#d97706")

    print(f"\n  🎬 [UZUN] {title[:55]} — {len(segments)} segment")

    intro_text = "Notes of History" if channel == "notesofhistory" else "Tarihten Notlar — Uzun Hikaye"
    intro_dur = 3.0

    print("  🎙 Segment seslendirmeleri...")
    seg_audio_clips, seg_durations, seg_tts_paths = [], [], []
    for i, seg in enumerate(segments):
        seg_text = seg.get("narration") or seg.get("text", "")
        if not seg_text.strip():
            seg_text = narration
        tts_p = output_path.replace(".mp4", f"_seg{i}_tts.mp3")
        seg_tts_paths.append(tts_p)
        generate_tts(seg_text, tts_p, channel=channel)
        aclip = AudioFileClip(tts_p)
        sd = max(3.0, aclip.duration + 0.6)
        seg_audio_clips.append(aclip)
        seg_durations.append(sd)
        print(f"    Seg {i+1}/{len(segments)}: {sd:.1f}s")

    total_dur = sum(seg_durations)
    print(f"  ⏱ Toplam içerik: {total_dur:.1f}s ({total_dur/60:.1f} dk), {len(segments)} segment")

    dirs = ["center", "left", "right", "up", "down", "center"]
    clips = []
    remotion_clips_to_close, remotion_tmp_paths = [], []

    for i, seg in enumerate(segments):
        visual_raw = seg.get("visual", "") or seg.get("text", "")
        sd = seg_durations[i]

        remotion_video = None
        img_arr = None
        zoom_in = True
        try:
            tmpl_key = pick_template(visual_raw, i)
            seed = abs(hash((visual_raw, i, "wide"))) % 100000
            remotion_path = render_remotion_scene(tmpl_key, accent_hex, sd, seed=seed, composition="SceneWide")
            if remotion_path:
                remotion_video = VideoFileClip(remotion_path)
                remotion_clips_to_close.append(remotion_video)
                remotion_tmp_paths.append(remotion_path)
        except Exception as e:
            print(f"    ⚠ Remotion sahnesi atlandı: {e}")
            remotion_video = None

        if remotion_video is None:
            try:
                img_arr = np.array(generate_illustration_wide(visual_raw, accent_hex, i))
            except Exception as e:
                print(f"    ⚠ İllüstrasyon hatası, gradyan kullanılıyor: {e}")
                img_arr = np.array(make_fallback_image_wide(accent_hex, i))
            zoom_in = (i % 2 == 0)

        direction = dirs[i % len(dirs)]
        show_hdr = (i == 0)
        _seg_txt = seg.get("narration") or seg.get("text", "")

        if remotion_video is not None:
            def make_frame(t, _rv=remotion_video, _txt=_seg_txt, _sd=sd, _i=i, _sh=show_hdr):
                safe_t = min(t, max(0.0, _rv.duration - 1.0/FPS))
                raw = _rv.get_frame(safe_t)
                if raw.shape[1::-1] != (W, H):
                    raw = np.array(Image.fromarray(raw.astype("uint8")).resize((W, H), Image.LANCZOS))
                return add_overlay_wide(raw, t, _txt, _sd, accent_hex,
                                         title=title if _sh else "", period=period if _sh else "",
                                         seg_idx=_i, total=len(segments))
        else:
            def make_frame(t, _img=img_arr, _txt=_seg_txt, _sd=sd, _zi=zoom_in, _dir=direction, _i=i, _sh=show_hdr):
                frame = ken_burns_wide(Image.fromarray(_img), t, _sd, _zi, _dir)
                return add_overlay_wide(frame, t, _txt, _sd, accent_hex,
                                         title=title if _sh else "", period=period if _sh else "",
                                         seg_idx=_i, total=len(segments))

        _aclip = seg_audio_clips[i]
        fade_dur = min(0.5, _aclip.duration * 0.15)
        _aclip_faded = _aclip.audio_fadeout(fade_dur).audio_fadein(0.1)
        seg_audio = _aclip_faded.set_start(0.2)
        vc = VideoClip(make_frame, duration=sd).set_audio(seg_audio)
        clips.append(vc)

    intro_clip = make_intro_clip_wide(intro_dur, intro_text, accent_hex)
    outro_clip = make_intro_clip_wide(2.5, title[:60] + " — Devamı için abone ol!", accent_hex)

    content_clip = concatenate_videoclips(clips, method="chain")
    final = concatenate_videoclips([intro_clip, content_clip, outro_clip], method="chain")
    full_dur = intro_dur + total_dur + 2.5

    try:
        from music_manager import find_music_by_keywords, get_fallback_music
        music_path = find_music_by_keywords(["ozlu", "epik", "huzur", "yasam", "felsefe"])
        if not music_path:
            music_path = get_fallback_music()
        if music_path and os.path.exists(music_path):
            music = AudioFileClip(music_path)
            if music.duration < full_dur:
                loops = int(np.ceil(full_dur/music.duration)) + 1
                music = concatenate_audioclips([music]*loops)
            music = music.subclip(0, full_dur).volumex(0.06)
            existing_audio = final.audio
            audio = CompositeAudioClip([existing_audio, music]).set_end(full_dur) if existing_audio else music
            final = final.set_audio(audio)
            print(f"  🎵 Müzik eklendi: {os.path.basename(music_path)}")
    except Exception as e:
        print(f"  ⚠ Müzik: {e}")

    generated_str = datetime.now().strftime("%d.%m.%Y %H:%M")
    print(f"  💾 Kaydediliyor (~{max(1,int(full_dur*FPS/180))} dk)...")
    final.write_videofile(
        output_path, fps=FPS, codec="libx264", audio_codec="aac",
        logger=None, threads=8, preset="ultrafast", ffmpeg_params=["-crf", "26"],
    )

    for f in seg_tts_paths:
        try: os.remove(f)
        except: pass
    for rv in remotion_clips_to_close:
        try: rv.close()
        except: pass
    for f in remotion_tmp_paths:
        try: os.remove(f)
        except: pass

    # Uzun format — "#shorts" gibi kısa-video etiketleri EKLENMEZ
    base_tags = content.get("tags", [])
    extra_tags = ["tarih", "belgesel", "tarihtennotlar", "osmanlı", "dünyatarihi", "uzunvideo"]
    all_tags = list(dict.fromkeys(base_tags + extra_tags))[:30]

    base_hashtags = content.get("hashtags", [])
    extra_hashtags = ["#tarih", "#belgesel", "#tarihtennotlar", "#dünyatarihi"]
    all_hashtags = list(dict.fromkeys(base_hashtags + extra_hashtags))[:15]

    source_url = content.get("source_url")
    source_line = ""
    if source_url:
        source_line = ("\n\nKaynak: " + source_url if channel != "notesofhistory" else "\n\nSource: " + source_url)

    meta = {
        "title": content.get("title", ""),
        "description": content.get("description", "") + source_line + "\n\n" + " ".join(all_hashtags),
        "tags": all_tags,
        "hashtags": all_hashtags,
        "topic": content.get("topic", ""),
        "period": content.get("period", ""),
        "format": "longform",
        "channel": channel,
        "verified": content.get("verified", False),
        "source_url": source_url,
        "generated_at": generated_str,
    }
    with open(output_path.replace(".mp4", ".json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    mb = os.path.getsize(output_path) / (1024*1024)
    print(f"  ✅ Hazır: {output_path} ({mb:.1f} MB, {full_dur/60:.1f} dk) — {generated_str}")
    return output_path
