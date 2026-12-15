import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {useSure} from '../stil/baglam';
import {renk, yazi, rastgele} from '../stil/tema';
import {Film} from '../stil/Film';
import {GirisCikis, KagitZemin} from './ortak';
import {Harita} from './Harita';

// İsim / yer kartı: üstte küçük etiket, ortada büyük ad, altta açıklama
export const IsimKarti: React.FC<{ust?: string; ad: string; alt?: string}> = ({ust, ad, alt}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const k = spring({frame: f - 6, fps, config: {damping: 18, stiffness: 90}});
  const a = interpolate(f, [0.7 * fps, 1.4 * fps], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Film>
      <GirisCikis>
        <KagitZemin />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `scale(${interpolate(f, [0, d], [1, 1.05])})`}}>
          {ust ? <div style={{fontFamily: yazi.etiket, fontSize: 40, letterSpacing: 14, color: renk.altin, opacity: k}}>{ust}</div> : null}
          <div style={{fontFamily: yazi.baslik, fontWeight: 700, fontSize: 124, color: renk.murekkep, letterSpacing: 6, opacity: k, transform: `translateY(${(1 - k) * 30}px)`, textAlign: 'center', maxWidth: 1600}}>{ad}</div>
          <div style={{width: 640 * a, height: 2, background: renk.altin, margin: '22px 0'}} />
          {alt ? <div style={{fontFamily: yazi.daktilo, fontSize: 44, color: renk.soluk, opacity: a, textAlign: 'center', maxWidth: 1500}}>{alt}</div> : null}
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

// 1985 kalkış tahtası: satırlar tek tek "İPTAL"e döner
const SATIRLAR = [
  ['TK 0879', 'İSTANBUL', '18:40'],
  ['JL 0442', 'TOKYO', '19:15'],
  ['LH 0601', 'FRANKFURT', '19:55'],
  ['AF 0171', 'PARİS', '20:10'],
  ['BA 0102', 'LONDRA', '20:30'],
  ['SR 0331', 'ZÜRİH', '21:05'],
];
export const KalkisTahtasi: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  return (
    <Film sepya={0.15}>
      <GirisCikis>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #1d1a16 0%, #080706 80%)', justifyContent: 'center', alignItems: 'center'}}>
          <div style={{transform: `scale(${interpolate(f, [0, d], [1.0, 1.08])}) perspective(1600px) rotateY(-8deg)`, background: '#0d0c0a', padding: '36px 50px', border: '6px solid #2b2620', boxShadow: '0 30px 80px #000'}}>
            <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: yazi.etiket, fontSize: 34, letterSpacing: 8, color: '#d8b24a', marginBottom: 22}}>
              <span>KALKIŞ · DEPARTURES</span>
              <span>MEHRABAD · TAHRAN</span>
            </div>
            {SATIRLAR.map(([kod, yer, saat], i) => {
              const donus = (0.8 + i * 0.55) * fps;
              const iptal = f > donus;
              const cevir = f > donus - 8 && f <= donus;
              const durum = iptal ? 'İPTAL' : 'ZAMANINDA';
              return (
                <div key={kod} style={{display: 'flex', gap: 40, fontFamily: '"Courier New", monospace', fontWeight: 700, fontSize: 52, color: '#f1d27a', padding: '10px 0', borderTop: '2px solid #2b2620', letterSpacing: 4}}>
                  <span style={{width: 250}}>{kod}</span>
                  <span style={{width: 420}}>{yer}</span>
                  <span style={{width: 180}}>{saat}</span>
                  <span style={{width: 340, color: iptal ? renk.kirmiziAcik : '#9fd08a', opacity: cevir ? rastgele(f) : 1, filter: cevir ? 'blur(2px)' : undefined}}>
                    {cevir ? '▒▒▒▒▒▒' : durum}
                  </span>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

// Alacakaranlıkta üç motorlu geniş gövdeli uçak silueti (DC-10 tipi: kuyrukta üçüncü motor)
const Ucak: React.FC<{olcek: number}> = ({olcek}) => (
  <svg width={900 * olcek} height={300 * olcek} viewBox="0 0 900 300">
    <g fill="#0b0907">
      <path d="M40,160 C60,140 120,132 200,130 L760,124 C800,124 840,132 860,146 C868,152 866,160 856,164 C830,172 790,176 760,176 L200,176 C120,176 60,174 40,160 Z" />
      <path d="M380,150 L520,150 L330,290 L270,290 Z" />
      <path d="M380,140 L500,140 L360,40 L320,40 Z" opacity="0.7" />
      <path d="M720,128 L790,128 L850,20 L815,20 Z" />
      <rect x="760" y="70" width="80" height="26" rx="12" />
      <path d="M700,160 L760,160 L800,210 L770,210 Z" />
      <rect x="330" y="206" width="70" height="26" rx="12" />
    </g>
  </svg>
);
export const UcakSiluet: React.FC<{yon?: 'inis' | 'kalkis'}> = ({yon = 'inis'}) => {
  const f = useCurrentFrame();
  const d = useSure();
  const t = interpolate(f, [0, d], [0, 1]);
  const x = yon === 'inis' ? interpolate(t, [0, 1], [-900, 1500]) : interpolate(t, [0, 1], [-700, 1700]);
  const y = yon === 'inis' ? interpolate(t, [0, 1], [180, 560], {easing: Easing.out(Easing.quad)}) : interpolate(t, [0, 1], [600, 160], {easing: Easing.in(Easing.quad)});
  const aci = yon === 'inis' ? 6 : -9;
  return (
    <Film sepya={0.1}>
      <GirisCikis>
        <AbsoluteFill style={{background: 'linear-gradient(180deg, #2a2b3a 0%, #6a4a3a 45%, #c7773e 70%, #e7a95a 78%, #3a2a20 79%, #120d0a 100%)'}}>
          <AbsoluteFill style={{background: 'radial-gradient(circle at 70% 74%, rgba(255,220,150,0.65) 0%, rgba(255,180,90,0) 22%)'}} />
          {Array.from({length: 14}).map((_, i) => (
            <div key={i} style={{position: 'absolute', left: i * 150 - ((f * 6) % 150), top: 852, width: 70, height: 6, background: '#f5d9a0', opacity: 0.55}} />
          ))}
          <div style={{position: 'absolute', left: x, top: y, transform: `rotate(${aci}deg)`, filter: 'blur(0.6px)'}}>
            <Ucak olcek={0.9} />
          </div>
          <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(255,200,120,0.12), rgba(0,0,0,0))', mixBlendMode: 'screen'}} />
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

// İran–Irak savaşı: iki ülke, sınır boyunca yanıp sönen çatışma noktaları
export const IranIrakSavas: React.FC = () => (
  <Film sepya={0.2}>
    <GirisCikis>
      <Harita
        veri="iran"
        kameraBas={[[38, 26], [60, 40]]}
        kameraSon={[[41, 28], [56, 38]]}
        isaretler={[
          {ad: 'İRAN', konum: [53.5, 32.5], sn: 0.2, tip: 'yazi', boy: 64},
          {ad: 'IRAK', konum: [43.2, 33.0], sn: 0.2, tip: 'yazi', boy: 56},
          {ad: 'TAHRAN', konum: [51.39, 35.69], sn: 1.0, yon: 'ust'},
          {ad: 'BAĞDAT', konum: [44.37, 33.31], sn: 1.2, yon: 'sol'},
        ]}
        ust={(sn, ekran) => (
          <svg style={{position: 'absolute', left: 0, top: 0}} width={1920} height={1080}>
            {[[48.3, 30.4], [47.7, 31.5], [46.0, 33.6], [45.6, 35.1], [48.7, 31.3], [47.0, 34.3], [49.6, 37.2], [51.4, 35.7], [44.4, 33.3], [48.5, 34.8]].map(([lon, lat], i) => {
              const [x, y] = ekran([lon, lat]);
              const faz = ((sn + i * 0.37) % 1.4) / 1.4;
              const gor = sn > 0.8 + i * 0.35 + (i > 6 ? 3 : 0);
              return gor ? (
                <g key={i} transform={`translate(${x},${y})`}>
                  <circle r={8 + faz * 42} fill="none" stroke={renk.kirmiziAcik} strokeWidth={4} opacity={1 - faz} />
                  <circle r={9} fill={renk.kirmiziAcik} opacity={0.6 + 0.4 * Math.sin(sn * 9 + i)} />
                </g>
              ) : null;
            })}
          </svg>
        )}
      />
    </GirisCikis>
  </Film>
);
