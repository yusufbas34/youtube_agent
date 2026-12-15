---
name: belgesel-video
description: Tarih ya da gerçek olay belgeseli videosu (YouTube, 16:9) yaparken kullan; konu seçmekten araştırmaya, metne, görsel listesine, seslendirmeye ve Remotion ile kurguya kadar adım adım.
---

# Belgesel videosu (Claude Code ile)

Kullanıcı kurgu bilmiyor. Her aşamada ona sadece seçim yaptır, işi sen yap. Her aşama bitince kısa bir özet ver ve onay iste.

## 0. Kurulum (ilk mesajda, kendin yap)
- Proje klasörü: repo kökündeki `belgesel-video/` (aşağıdaki tüm yollar buna göre). Üretim hattının `remotion/` klasörüne dokunma.
- Node 20+, `npx create-video@latest` yerine boş bir Remotion projesi kur: `npm i remotion @remotion/cli @remotion/google-fonts`.
- ffmpeg ve Python (numpy) hazır olsun. Eksikse kur, kullanıcıya sorma.
- Klasörler: `metin/`, `gorseller/`, `ses/`, `src/`, `out/`.

## 1. Konu listesi
- Merak uyandıran 8 belgesel konusu öner: gerçek, kaynağı bulunan, az bilinen ama tanıdık (ör. "küçük bir geminin bir donanmayı durdurması").
- Her konuya tek cümlelik kanca yaz. Kullanıcı beğenmezse yeni liste ver, eskileri tekrar etme.

## 2. Araştırma (asla atlama)
- Tarihleri, yerleri, kişileri, sayıları ve olay sırasını internetten topla; her bilginin yanına kaynağını yaz (`metin/arastirma.md`).
- Emin olmadığın bilgiyi metne koyma. Uydurma kişi, tarih ya da sayı yasak. Aynı bilgiyi iki kaynakta doğrula.

## 3. Süre ve metin
- Kullanıcıya süre sor (2, 5, 10 dk). Dakikada ~140 kelime say.
- Yapı: ilk cümle merak sorusu ya da sahne ("Mart 1915, ay ışığı bile yok."), sonra gerilim yükselir, en büyük an ortanın sonunda, kapanışta tek cümlelik anlam.
- Kısa ve uzun cümleleri karıştır. Her paragraf bir görsel sahnedir. Metni `metin/metin.md`'ye yaz, beğenene kadar düzelt.

## 4. Görsel listesi
- Her paragraf için 1-3 görsel planla, sırayla numarala: `01_nusret_gece.jpg` gibi.
- Her görselin yanına ya **YZ KOMUTU** (görsel üretici için hazır İngilizce komut, "1915 archival photo style, film grain, sepia" gibi) ya da **İNTERNETTE ARA** (tam arama terimi + önerilen site: Wikimedia Commons, kütüphane arşivleri) yaz.
- Arşiv fotoğraflarında lisansı kontrol et (kamu malı tercih).
- Kullanıcı görselleri bu isimlerle kaydedip parça parça yükler (tek mesajda yükleme sınırı var).

## 5. Seslendirme
- ElevenLabs bağlıysa metni cümle cümle ya da 2-3 cümlelik parçalarla okut; ağır, gerilimli belgesel tonu, gerekirse ton etiketi ekle.
- Bağlı değilse kullanıcının kendi kaydını iste. Her parçayı `ses/` içine sırayla koy.
- Kelime zamanlarını çıkar (faster-whisper) ve sahne geçişlerini kelimelere bağla.

## 6. Kurgu (Remotion, 60 fps)
- Sinema bantları (üst/alt siyah), film greni, hafif titreşim, vinyet, sepya renk.
- Arşiv fotoğrafları Ken Burns ile yavaşça yaklaşır; hiçbir kare durmaz.
- Olay bir yerde geçiyorsa stilize animasyonlu harita çiz: kıyılar, yer adları, rotalar, sayılar (ör. 26 mayın tek tek yerleşir).
- Tarih kartları ("18 MART 1915"), sayaçlar ve etiketler kısa ve büyük.
- Patlama gibi büyük anlarda: önce müzik 0,4 sn susar, sonra beyaz flaş + patlama sesi (build and drop). Videoda en fazla 2-3 kez.
- Müzik konuşmanın ~11 dB altında, final -14 LUFS.

## 7. Parça parça üret
- Uzun videoyu tek seferde yapma: metni ve sesi ~2 dakikalık parçalara böl, her seferinde bir parça kurgula ve render et, sonra birleştir.
- Her video için YENİ sohbet aç ve bu skill'i tekrar ver; uzun sohbet kullanım hakkını ve hafızayı yer.

## 8. Düzeltme
- Kullanıcı bir yeri beğenmezse (renk, ses efekti, geçiş, hareket) sadece o sahneyi değiştir ve sadece o parçayı yeniden render et.
