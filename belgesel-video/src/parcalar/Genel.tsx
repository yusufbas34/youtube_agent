import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {useSure} from '../stil/baglam';
import {renk, yazi} from '../stil/tema';
import {Film} from '../stil/Film';
import {GirisCikis, KagitZemin} from './ortak';
import {Harita, Kutu, LonLat, Isaret} from './Harita';

// Otomatik belgeseller için konudan bağımsız, sadece props ile çalışan öğeler.

export const GenelBaslik: React.FC<{baslik: string; alt?: string}> = ({baslik, alt}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [10, 60], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const a = interpolate(f, [70, 120], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const boy = baslik.length > 14 ? Math.max(90, 190 - (baslik.length - 14) * 8) : 190;
  return (
    <Film>
      <GirisCikis>
        <KagitZemin />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', padding: '0 120px', textAlign: 'center'}}>
          <div style={{fontFamily: yazi.baslik, fontWeight: 900, fontSize: boy, letterSpacing: boy / 7, color: renk.murekkep, opacity: o, transform: `scale(${1.05 - o * 0.05})`, lineHeight: 1.05}}>
            {baslik.toLocaleUpperCase('tr')}
          </div>
          {alt ? (
            <>
              <div style={{width: 700 * a, height: 2, background: renk.altin, margin: '20px 0 30px'}} />
              <div style={{fontFamily: yazi.etiket, fontSize: 52, letterSpacing: 18, color: renk.altin, opacity: a}}>{alt.toLocaleUpperCase('tr')}</div>
            </>
          ) : null}
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

export const GenelSayac: React.FC<{deger: number; ust?: string; alt?: string; onEk?: string; sonEk?: string; kirmizi?: boolean}> = ({deger, ust, alt, onEk = '', sonEk = '', kirmizi}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sn = f / fps;
  const k = spring({frame: f - 6, fps, config: {damping: 16, stiffness: 120}});
  const n = Math.round(interpolate(sn, [0.4, 2.6], [0, deger], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}));
  const c = kirmizi ? renk.kirmiziAcik : renk.murekkep;
  return (
    <Film>
      <GirisCikis>
        <KagitZemin />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: k, transform: `translateY(${(1 - k) * 40}px)`}}>
          {ust ? <div style={{fontFamily: yazi.etiket, fontSize: 40, letterSpacing: 12, color: renk.soluk}}>{ust.toLocaleUpperCase('tr')}</div> : null}
          <div style={{fontFamily: yazi.baslik, fontWeight: 900, fontSize: 240, color: c, lineHeight: 1.05, fontVariantNumeric: 'tabular-nums'}}>
            {onEk}
            {n.toLocaleString('tr-TR')}
            {sonEk}
          </div>
          {alt ? <div style={{fontFamily: yazi.etiket, fontSize: 48, letterSpacing: 12, color: c}}>{alt.toLocaleUpperCase('tr')}</div> : null}
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

export const Alinti: React.FC<{metin: string; kim?: string}> = ({metin, kim}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const harf = Math.floor(Math.max(0, f - 10) / Math.max(1, Math.round(fps / 30)));
  const kimO = interpolate(f, [10 + metin.length * Math.round(fps / 30), 30 + metin.length * Math.round(fps / 30)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Film>
      <GirisCikis>
        <KagitZemin ton="#30261c" />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', padding: '0 220px'}}>
          <div style={{fontFamily: yazi.baslik, fontSize: 150, color: renk.altin, lineHeight: 0.6, alignSelf: 'flex-start'}}>“</div>
          <div style={{fontFamily: yazi.daktilo, fontSize: metin.length > 120 ? 50 : 62, color: renk.murekkep, lineHeight: 1.45, textAlign: 'center'}}>{metin.slice(0, harf)}</div>
          {kim ? <div style={{fontFamily: yazi.etiket, fontSize: 36, letterSpacing: 8, color: renk.altin, marginTop: 50, opacity: kimO}}>— {kim.toLocaleUpperCase('tr')}</div> : null}
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

export const GenelKapanis: React.FC<{baslik: string; alt?: string}> = ({baslik, alt}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const o = interpolate(f, [0.3 * fps, 1.5 * fps], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const a = interpolate(f, [1.8 * fps, 3 * fps], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Film>
      <GirisCikis giris={24} cikis={Math.round(1.6 * fps)}>
        <KagitZemin ton="#33281d" />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', textAlign: 'center', padding: '0 160px', transform: `scale(${interpolate(f, [0, d], [1.04, 1])})`}}>
          <div style={{fontFamily: yazi.baslik, fontWeight: 700, fontSize: 110, color: renk.murekkep, opacity: o}}>{baslik}</div>
          {alt ? <div style={{fontFamily: yazi.daktilo, fontSize: 56, color: renk.altin, marginTop: 40, opacity: a}}>{alt}</div> : null}
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

export type GenelNokta = {ad: string; lon: number; lat: number};

// Noktalara göre kendiliğinden kadraj kuran harita; istenirse noktalar sırayla rota olur.
export const GenelHarita: React.FC<{noktalar: GenelNokta[]; rota?: boolean; ikon?: 'gemi' | 'ucak'; vurgu?: string; baslik?: string}> = ({noktalar, rota, ikon, vurgu, baslik}) => {
  const {fps} = useVideoConfig();
  const d = useSure() / fps;
  const nk = noktalar.filter((n) => Number.isFinite(n.lon) && Number.isFinite(n.lat));
  const lons = nk.map((n) => n.lon), lats = nk.map((n) => n.lat);
  const merkez: LonLat = nk.length ? [(Math.min(...lons) + Math.max(...lons)) / 2, (Math.min(...lats) + Math.max(...lats)) / 2] : [30, 40];
  const dLon = Math.max(8, nk.length ? ((Math.max(...lons) - Math.min(...lons)) / 2) * 1.6 : 30);
  const dLat = Math.max(5, nk.length ? ((Math.max(...lats) - Math.min(...lats)) / 2) * 1.4 : 20);
  const sinir = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
  const kutu = (k: number): Kutu => [
    [sinir(merkez[0] - dLon * k, -179, 179), sinir(merkez[1] - dLat * k, -70, 80)],
    [sinir(merkez[0] + dLon * k, -179, 179), sinir(merkez[1] + dLat * k, -70, 80)],
  ];
  const rotaSon = Math.max(2.5, d * 0.7);
  const isaretler: Isaret[] = nk.map((n, i) => ({
    ad: n.ad.toLocaleUpperCase('tr'),
    konum: [n.lon, n.lat],
    sn: rota && nk.length > 1 ? 0.6 + ((rotaSon - 0.6) * i) / (nk.length - 1) : 0.8 + i * 0.7,
    tip: i === 0 || i === nk.length - 1 ? 'buyuk' : 'nokta',
    yon: n.lon < merkez[0] ? 'sol' : 'sag',
  }));
  return (
    <Film sepya={0.2}>
      <GirisCikis>
        <Harita
          veri="ulkeler"
          kameraBas={kutu(1.7)}
          kameraSon={kutu(1)}
          kameraSn={[0, Math.min(4, d * 0.5)]}
          isaretler={isaretler}
          rotalar={rota && nk.length > 1 ? [{noktalar: nk.map((n) => [n.lon, n.lat] as LonLat), basSn: 0.6, bitisSn: rotaSon, ikon}] : []}
          vurgu={vurgu ? {ad: vurgu, basSn: 0.8, bitisSn: d, merkez} : undefined}
        />
        {baslik ? (
          <div style={{position: 'absolute', left: 90, bottom: 150, fontFamily: yazi.etiket, fontSize: 40, letterSpacing: 8, color: renk.murekkep, background: 'rgba(20,16,12,0.8)', padding: '10px 24px', border: `1px solid ${renk.karaKenar}`}}>
            {baslik.toLocaleUpperCase('tr')}
          </div>
        ) : null}
      </GirisCikis>
    </Film>
  );
};
