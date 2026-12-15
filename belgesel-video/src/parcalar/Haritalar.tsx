import React from 'react';
import {AbsoluteFill, interpolate, Easing} from 'remotion';
import {Harita, LonLat} from './Harita';
import {Film} from '../stil/Film';
import {GirisCikis} from './ortak';
import {renk, yazi} from '../stil/tema';

const KOSE: React.CSSProperties = {position: 'absolute', left: 90, bottom: 140, textAlign: 'left', background: 'rgba(10,8,6,0.72)', padding: '18px 30px', border: '1px solid rgba(201,164,92,0.4)'};

// Gidiş rotası (deniz üzerinden, yaklaşık)
const GIDIS: LonLat[] = [
  [28.98, 41.01], [26.4, 40.1], [25.8, 37.6], [27.5, 34.8], [32.3, 31.26], [32.55, 29.97], [34.5, 26.5], [38, 20.5],
  [41.5, 15.5], [43.4, 12.6], [45.03, 12.78], [55, 11.5], [68, 7.5], [79.5, 5.6], [88, 5.9], [95, 6.4], [97.8, 5.4], [99.9, 3.8],
  [101.6, 2.4], [103.5, 1.15], [104.3, 1.3], [106.5, 5], [110, 11], [113, 17], [114.2, 21.8], [118, 22.6], [119.8, 24.2],
  [121.6, 26.3], [125, 28.6], [128.5, 30.4], [131.5, 30.8], [134, 32.6], [135.8, 33.3], [138.9, 34.4], [139.75, 35.2],
  [139.65, 35.44],
];
const AYLAR = ['TEMMUZ 1889', 'AĞUSTOS', 'EYLÜL', 'EKİM', 'KASIM', 'ARALIK', 'OCAK 1890', 'ŞUBAT', 'MART', 'NİSAN', 'MAYIS', 'HAZİRAN 1890'];

// 13 — S06: İstanbul → Yokohama, 11 ay
export const HaritaRota: React.FC = () => (
  <Film sepya={0.2}>
    <GirisCikis>
      <Harita
        veri="dunya"
        kameraBas={[[14, -6], [152, 48]]}
        kameraSon={[[20, -2], [148, 46]]}
        rotalar={[{noktalar: GIDIS, basSn: 0.8, bitisSn: 13.5, ikon: 'gemi'}]}
        isaretler={[
          {ad: 'İSTANBUL', konum: [28.98, 41.01], sn: 0.4, tip: 'buyuk', yon: 'ust'},
          {ad: 'SÜVEYŞ', konum: [32.55, 29.97], sn: 2.6, yon: 'sol'},
          {ad: 'Hint Okyanusu', konum: [74, -2], sn: 5.5, tip: 'yazi', boy: 44},
          {ad: 'YOKOHAMA', konum: [139.65, 35.44], sn: 13.4, tip: 'buyuk', yon: 'ust'},
        ]}
        ust={(sn) => {
          const ay = Math.min(11, Math.floor(interpolate(sn, [0.8, 13.5], [0, 11.99], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)})));
          return (
            <div style={KOSE}>
              <div style={{fontFamily: yazi.baslik, fontWeight: 900, fontSize: 110, color: renk.murekkep, lineHeight: 1}}>{ay} <span style={{fontFamily: yazi.etiket, fontWeight: 400, fontSize: 40, letterSpacing: 10, color: renk.altin}}>AY</span></div>
              <div style={{fontFamily: yazi.daktilo, fontSize: 34, color: renk.soluk, marginTop: 10}}>{AYLAR[ay]}</div>
            </div>
          );
        }}
      />
    </GirisCikis>
  </Film>
);

// Tayfun sarmalı
const Tayfun: React.FC<{x: number; y: number; sn: number; boy: number; o: number}> = ({x, y, sn, boy, o}) => (
  <svg style={{position: 'absolute', left: 0, top: 0}} width={1920} height={1080}>
    <g transform={`translate(${x},${y}) rotate(${-sn * 60})`} opacity={o}>
      {[0, 120, 240].map((a) => (
        <path
          key={a}
          transform={`rotate(${a}) scale(${boy / 100})`}
          d="M0,0 C30,-10 60,-40 55,-80 C50,-110 20,-125 -10,-120"
          fill="none"
          stroke={renk.kirmiziAcik}
          strokeWidth={14}
          strokeLinecap="round"
          opacity={0.8}
          vectorEffect="non-scaling-stroke"
        />
      ))}
      <circle r={boy * 0.12} fill={renk.kirmiziAcik} />
    </g>
  </svg>
);

// 22 — S09: Yokohama → Kii kıyısı, güneyden yaklaşan tayfun
export const HaritaKiyi: React.FC = () => (
  <Film sepya={0.2}>
    <GirisCikis>
      <Harita
        veri="japonya"
        kameraBas={[[132.8, 31.4], [141.6, 36.4]]}
        kameraSon={[[133.4, 31.9], [140.9, 36.0]]}
        rotalar={[
          {
            noktalar: [[139.65, 35.44], [139.75, 35.15], [139.3, 34.75], [138.9, 34.4], [137.6, 34.25], [136.6, 33.75], [136.1, 33.42], [135.92, 33.43]],
            basSn: 0.6,
            bitisSn: 6.8,
            ikon: 'gemi',
          },
        ]}
        isaretler={[
          {ad: 'YOKOHAMA', konum: [139.65, 35.44], sn: 0.2, tip: 'buyuk', yon: 'ust'},
          {ad: 'Kii Yarımadası', konum: [135.7, 34.1], sn: 3.5, tip: 'yazi', boy: 40},
          {ad: 'Pasifik Okyanusu', konum: [138.4, 32.8], sn: 1.5, tip: 'yazi', boy: 40},
        ]}
        ust={(sn, ekran) => {
          const t = interpolate(sn, [0, 8], [0, 1], {extrapolateRight: 'clamp'});
          const [x, y] = ekran([137.3 - t * 0.9, 32.2 + t * 0.9]);
          return <Tayfun x={x} y={y} sn={sn} boy={150 + t * 60} o={interpolate(sn, [1, 2.5], [0, 0.9], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} />;
        }}
      />
    </GirisCikis>
  </Film>
);

// 26 — S11: Kii Oşima, Kaşinozaki Feneri ve kayalıklar
export const HaritaKasinozaki: React.FC = () => (
  <Film sepya={0.2}>
    <GirisCikis>
      <Harita
        veri="japonya"
        kameraBas={[[134.6, 32.9], [137.0, 34.3]]}
        kameraSon={[[135.62, 33.38], [136.0, 33.56]]}
        kameraSn={[0.2, 4.5]}
        isaretler={[
          {ad: 'Kii Oşima', konum: [135.83, 33.497], sn: 1.2, tip: 'yazi', boy: 46},
          {ad: 'KAŞİNOZAKİ FENERİ', konum: [135.862, 33.4715], sn: 3.2, tip: 'fener', yon: 'sag'},
          {ad: 'KAYALIKLAR', konum: [135.858, 33.462], sn: 7.2, tip: 'carpi', yon: 'alt'},
          {ad: 'Kuşimoto', konum: [135.775, 33.474], sn: 5.2, yon: 'alt', boy: 32},
        ]}
      />
    </GirisCikis>
  </Film>
);

// 43 — S20: Japonya → İstanbul, Kongo ve Hiei
export const HaritaDonus: React.FC = () => (
  <Film sepya={0.2}>
    <GirisCikis>
      <Harita
        veri="dunya"
        kameraBas={[[20, -2], [148, 46]]}
        kameraSon={[[14, -6], [152, 48]]}
        rotalar={[{noktalar: [...GIDIS].reverse(), basSn: 0.4, bitisSn: 9.4, ikon: 'ikiGemi', renk: renk.altin}]}
        isaretler={[
          {ad: 'KOBE', konum: [135.19, 34.69], sn: 0.2, yon: 'ust'},
          {ad: 'İSTANBUL', konum: [28.98, 41.01], sn: 9.3, tip: 'buyuk', yon: 'ust'},
        ]}
        ust={(sn) => (
          <div style={KOSE}>
            <div style={{fontFamily: yazi.daktilo, fontSize: 46, color: renk.murekkep, opacity: interpolate(sn, [0.4, 1.2], [0, 1], {extrapolateRight: 'clamp'})}}>
              EKİM 1890 → OCAK 1891
            </div>
            <div style={{fontFamily: yazi.etiket, fontSize: 40, letterSpacing: 10, color: renk.altin, marginTop: 12, opacity: interpolate(sn, [7.6, 8.4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
              KONGO · HİEİ
            </div>
          </div>
        )}
      />
    </GirisCikis>
  </Film>
);

// 51 — S25: İran hava sahası yasak bölge
export const HaritaYasakBolge: React.FC = () => (
  <Film sepya={0.2}>
    <GirisCikis>
      <Harita
        veri="iran"
        kameraBas={[[32, 21], [68, 44]]}
        kameraSon={[[36, 23], [66, 42.5]]}
        vurgu={{ad: 'Iran', basSn: 0.6, bitisSn: 3.0, merkez: [51.39, 35.69]}}
        isaretler={[
          {ad: 'IRAK', konum: [43.8, 33.0], sn: 0.2, tip: 'yazi', boy: 46},
          {ad: 'İRAN', konum: [55.5, 32.0], sn: 1.2, tip: 'yazi', boy: 64},
          {ad: 'TÜRKİYE', konum: [37.5, 39.5], sn: 0.2, tip: 'yazi', boy: 40},
          {ad: 'TAHRAN', konum: [51.39, 35.69], sn: 9.8, tip: 'buyuk', yon: 'ust'},
        ]}
        ust={(sn) => {
          const o = interpolate(sn, [2.0, 2.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return (
            <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 150}}>
              <div style={{fontFamily: yazi.etiket, fontWeight: 600, fontSize: 64, letterSpacing: 14, color: renk.kirmiziAcik, opacity: o, border: `5px solid ${renk.kirmiziAcik}`, padding: '8px 30px', background: 'rgba(0,0,0,0.5)'}}>
                YASAK HAVA SAHASI
              </div>
              <div style={{fontFamily: yazi.daktilo, fontSize: 40, color: renk.murekkep, marginTop: 14, opacity: o}}>17 MART 1985</div>
            </AbsoluteFill>
          );
        }}
      />
    </GirisCikis>
  </Film>
);
