# Belgesel Video Stüdyosu

Claude Code ile tarih / gerçek olay belgeseli (YouTube 16:9) üretmek için hazır proje.
Skill: repo kökünde `.claude/skills/belgesel-video/SKILL.md` — Claude Code bu repoyu açınca otomatik yüklenir.

Klasörler: `metin/` (araştırma + metin), `gorseller/`, `ses/`, `src/` (Remotion), `out/` (render).

```bash
npm install
pip install faster-whisper numpy   # ffmpeg de gerekli
npm run studio                     # önizleme
npx remotion render src/index.ts Test out/test.mp4
```
