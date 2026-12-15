import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, Easing, staticFile, useCurrentFrame} from 'remotion';
import {Film} from '../stil/Film';
import {OgeKutusu} from '../stil/baglam';
import {renk, yazi} from '../stil/tema';
import {TarihKarti} from '../parcalar/TarihKarti';
import {SayacKayip, YilSayaci, Sayac215} from '../parcalar/Sayaclar';
import {FilmKarti, Kapanis, IkiBayrak} from '../parcalar/Kartlar';
import {HaritaRota, HaritaKiyi, HaritaKasinozaki, HaritaDonus, HaritaYasakBolge} from '../parcalar/Haritalar';
import {GirisCikis, KagitZemin} from '../parcalar/ortak';
import {IsimKarti, KalkisTahtasi, UcakSiluet, IranIrakSavas} from '../parcalar/Ek';
import {GenelBaslik, GenelSayac, Alinti, GenelKapanis, GenelHarita} from '../parcalar/Genel';
import zaman from './zaman.json';

export type Cekim = {
  bas: number;
  bit: number;
  tur: 'resim' | 'oge';
  kaynak: string;
  hareket?: 'yakin' | 'uzak' | 'sol' | 'sag' | 'yukari' | 'asagi';
  sigdir?: boolean;
  sepya?: number;
  kesme?: boolean; // geçişsiz sert kesme
  odak?: [number, number]; // yakınlaşma merkezi (yüzde)
  altyazi?: string; // köşede küçük not (ör. 'Temsilî görsel')
  bilesen?: string; // otomatik belgeseller: genel öğe adı
  props?: any;
  not?: string;
};

const GECIS = 18; // çapraz geçiş (kare)

// Başlık kartı (S02 sonrası)
const Baslik: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [10, 60], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const alt = interpolate(f, [70, 120], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <GirisCikis>
      <KagitZemin />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
        <div style={{fontFamily: yazi.baslik, fontWeight: 900, fontSize: 190, letterSpacing: 30, color: renk.murekkep, opacity: o, transform: `scale(${1.05 - o * 0.05})`}}>ERTUĞRUL</div>
        <div style={{width: 700 * alt, height: 2, background: renk.altin, margin: '20px 0 30px'}} />
        <div style={{fontFamily: yazi.etiket, fontSize: 52, letterSpacing: 22, color: renk.altin, opacity: alt}}>95 YILLIK BORÇ</div>
      </AbsoluteFill>
    </GirisCikis>
  );
};

// Otomatik belgeseller: çekim listesinde {bilesen, props} ile seçilen genel öğeler
export const GENEL: Record<string, React.FC<any>> = {
  tarih: TarihKarti,
  isim: IsimKarti,
  harita: GenelHarita,
  sayac: GenelSayac,
  alinti: Alinti,
  baslik: GenelBaslik,
  kapanis: GenelKapanis,
};

const OGELER: Record<string, React.FC> = {
  baslik: Baslik,
  'R03-kart-mart-1985': () => <TarihKarti tarih="MART 1985" yer="TAHRAN" />,
  'R16-kart-7-haziran-1890': () => <TarihKarti tarih="7 HAZİRAN 1890" yer="YOKOHAMA" />,
  'R20-kart-15-eylul-1890': () => <TarihKarti tarih="15 EYLÜL 1890" uyari="TAYFUN UYARISI" />,
  'R29-kart-16-eylul-1890': () => <TarihKarti tarih="16 EYLÜL 1890" yer="GECE" flas />,
  'R13-harita-rota': HaritaRota,
  'R22-harita-kiyi-rota': HaritaKiyi,
  'R26-harita-kasinozaki': HaritaKasinozaki,
  'R30-sayac-kayip': SayacKayip,
  'R43-harita-donus': HaritaDonus,
  'R49-kart-95-yil': YilSayaci,
  'R51-harita-yasak-bolge': HaritaYasakBolge,
  'R57-sayac-215': Sayac215,
  'R61-film-karti': FilmKarti,
  'R63-kapanis-mektup': Kapanis,
  'R48-iki-bayrak': IkiBayrak,
  'E-kalkis-tahtasi': KalkisTahtasi,
  'E-ucak-inis': () => <UcakSiluet yon="inis" />,
  'E-ucak-kalkis': () => <UcakSiluet yon="kalkis" />,
  'E-iran-irak-savas': IranIrakSavas,
  'E-osman-pasa': () => <IsimKarti ust="HEYET BAŞKANI" ad="Ali Osman Paşa" alt="Ertuğrul Fırkateyni · 1889" />,
  'E-ozal': () => <IsimKarti ust="ANKARA · MART 1985" ad="Başbakan Turgut Özal" alt="Talimat: THY Tahran'a gidecek" />,
  'E-yamada': () => <IsimKarti ust="JAPONYA" ad="Yamada Torajiro" alt="Bağışları İstanbul'a getiren Japon" />,
  'E-anit': () => <IsimKarti ust="KAŞİNOZAKİ · 15 EYLÜL 1891" ad="Ertuğrul Şehitleri Anıtı" alt="Enkaza birkaç yüz metre mesafede" />,
  'E-kazi': () => <IsimKarti ust="KUŞİMOTO" ad="Ertuğrul Enkazı Kazıları" alt="Top mermileri ve gemi parçaları" />,
  'E-muze': () => <IsimKarti ust="KUŞİMOTO" ad="Türk Müzesi ve Şehitler Anıtı" alt="Geminin battığı kıyıda" />,
};

export const Resim: React.FC<{c: Cekim; sure: number; sira: number}> = ({c, sure, sira}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, sure], [0, 1], {easing: Easing.inOut(Easing.sin)});
  const h = c.hareket ?? (['yakin', 'sag', 'uzak', 'sol'] as const)[sira % 4];
  const S = 1.13;
  let s = 1.04, x = 0, y = 0;
  if (h === 'yakin') s = interpolate(t, [0, 1], [1.02, S]);
  if (h === 'uzak') s = interpolate(t, [0, 1], [S, 1.02]);
  if (h === 'sol' || h === 'sag') {
    s = 1.1;
    x = interpolate(t, [0, 1], h === 'sag' ? [-3.5, 3.5] : [3.5, -3.5]);
  }
  if (h === 'yukari' || h === 'asagi') {
    s = 1.1;
    y = interpolate(t, [0, 1], h === 'asagi' ? [-3.5, 3.5] : [3.5, -3.5]);
  }
  const src = staticFile(`gorseller/${c.kaynak}`);
  const odak = c.odak ? `${c.odak[0]}% ${c.odak[1]}%` : '50% 50%';
  const tr = `scale(${s}) translate(${x}%, ${y}%)`;
  return (
    <AbsoluteFill style={{background: '#000', filter: c.sepya !== undefined ? `sepia(${c.sepya})` : undefined}}>
      {c.sigdir ? (
        <>
          <Img src={src} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.45)', transform: 'scale(1.2)'}} />
          <AbsoluteFill style={{transform: tr, transformOrigin: odak}}>
            <Img src={src} style={{width: '100%', height: '100%', objectFit: 'contain', padding: '120px 0'}} />
          </AbsoluteFill>
        </>
      ) : (
        <Img src={src} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: odak, transform: tr, transformOrigin: odak}} />
      )}
      {c.altyazi ? (
        <div style={{position: 'absolute', right: 70, bottom: 130, fontFamily: yazi.etiket, fontSize: 26, letterSpacing: 4, color: 'rgba(232,217,181,0.75)', textShadow: '0 1px 6px #000'}}>{c.altyazi}</div>
      ) : null}
    </AbsoluteFill>
  );
};

export const Gecis: React.FC<{children: React.ReactNode; kesme?: boolean}> = ({children, kesme}) => {
  const f = useCurrentFrame();
  const o = kesme ? 1 : interpolate(f, [0, GECIS], [0, 1], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{opacity: o}}>{children}</AbsoluteFill>;
};

export const Belgesel: React.FC = () => {
  const cekimler = zaman.cekimler as Cekim[];
  return (
    <Film>
      <AbsoluteFill style={{background: '#000'}}>
        {cekimler.map((c, i) => {
          const bas = Math.max(0, c.bas - (c.kesme ? 0 : GECIS));
          const sure = c.bit - bas;
          const Genel = c.tur === 'oge' && c.bilesen ? GENEL[c.bilesen] : null;
          const Oge = c.tur === 'oge' && !c.bilesen ? OGELER[c.kaynak] : null;
          return (
            <Sequence key={i} from={bas} durationInFrames={sure} name={`${c.kaynak}`}>
              <Gecis kesme={c.kesme}>
                {Genel ? (
                  <OgeKutusu sure={sure}>
                    <Genel {...(c.props ?? {})} />
                  </OgeKutusu>
                ) : Oge ? (
                  <OgeKutusu sure={sure}>
                    <Oge />
                  </OgeKutusu>
                ) : (
                  <Resim c={c} sure={sure} sira={i} />
                )}
              </Gecis>
            </Sequence>
          );
        })}
      </AbsoluteFill>
    </Film>
  );
};

export const BELGESEL_KARE: number = zaman.toplamKare;
export const BOLUMLER: {ad: string; bas: number; bit: number}[] = zaman.bolumler;
