# yumurta — uzun format görsel motoru

Uzun format (16:9) tarih videolarının görsellerini üreten motor. Düz SVG şablonların
yerine gerçek bir 3B dünya (three.js) + Canvas 2D ile çizilen yumurta kafa karakterler
kullanır; kareler Chrome üzerinden tek tek yakalanır.

Motor `github.com/kodlaciz/yumurta-stili` reposundan alındı (MIT, bkz.
`LICENSE.yumurta-stili`). Hikâye, karakterler ve ses bize ait — referans repo yalnızca
motor ve ölçülmüş stil hedefleri için kullanılıyor.

## Bizim eklediğimiz değişiklikler

- **16:9 desteği**: kare ölçüsü artık hikâyeden geliyor (`export const W = 1920, H = 1080`).
  Motor aslen 1080x1920 dikey Shorts için yazılmıştı.
- **Seslendirmesiz render**: `words.json` / `env.json` yoksa sahne yine render ediliyor
  (görsel kurarken gerekiyor).
- **Konteyner uyumu**: root kullanıcıda Chrome sandbox'ı kapatıldı, konteynerdeki
  Chromium yolu arama listesine eklendi.

## Kullanım

```bash
cd yumurta/engine && npm install
node render.mjs tarih-bej --stills=1,4,7      # kontakt sayfası
node render.mjs tarih-bej                      # tam video
```

## Durum

`stories/tarih-bej` ilk sahne: bej taş divan, pencereden gerçek gölge düşüren gün ışığı,
sıcak kandil. Henüz içerik hattına bağlı değil — senaryo/seslendirme ile eşleştirme ve
segment başına sahne seçimi yapılacak.

**Render süresi**: yarı çözünürlükte kare başına ~0,9 sn. 10 dakikalık bir video
(18.000 kare) saatler sürer; haftalık otomatik cron'a uygun değildir.
