# Belgesel projeleri

Bu dal Telegram botunun belgesel projelerini saklar (kod değil, veri).
- `projeler/<slug>/proje.json` — metin, çekim planı, görsel listesi, Shorts, YouTube bilgileri
- `projeler/<slug>/gorseller/` — Telegram'dan gönderilen resimler
- `projeler/_aktif.json` — botun o anki adımı

Üretim: `.github/workflows/belgesel.yml` (main dalında).
