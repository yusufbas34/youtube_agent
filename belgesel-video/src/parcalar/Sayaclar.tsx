import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {renk, yazi, rastgele} from '../stil/tema';
import {Film} from '../stil/Film';
import {BuildDrop, GirisCikis, KagitZemin} from './ortak';

const say = (sn: number, bas: number, bit: number, hedef: number, basDeger = 0) =>
  Math.round(
    interpolate(sn, [bas, bit], [basDeger, hedef], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}),
  );

const Kutu: React.FC<{sn: number; bas: number; ust: string; deger: string; alt: string; c: string; buyuk?: boolean}> = ({sn, bas, ust, deger, alt, c, buyuk}) => {
  const {fps} = useVideoConfig();
  const k = spring({frame: (sn - bas) * fps, fps, config: {damping: 16, stiffness: 120}});
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: k, transform: `translateY(${(1 - k) * 40}px)`, width: 520}}>
      <div style={{fontFamily: yazi.etiket, fontSize: 36, letterSpacing: 10, color: renk.soluk}}>{ust}</div>
      <div style={{fontFamily: yazi.baslik, fontWeight: 900, fontSize: buyuk ? 250 : 190, color: c, lineHeight: 1.05, fontVariantNumeric: 'tabular-nums'}}>
        {deger}
      </div>
      <div style={{fontFamily: yazi.etiket, fontSize: 44, letterSpacing: 12, color: c}}>{alt}</div>
    </div>
  );
};

// S13: gemideki ~600 kişi → 500+ kayıp → 69 kurtulan
export const SayacKayip: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sn = f / fps;
  const solukla = interpolate(sn, [12.6, 13.4], [1, 0.35], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Film>
      <GirisCikis>
        <KagitZemin />
        <AbsoluteFill style={{flexDirection: 'row', justifyContent: 'center', alignItems: 'center', gap: 40}}>
          <div style={{opacity: solukla, display: 'flex', gap: 40}}>
            <Kutu sn={sn} bas={0.3} ust="GEMİDE" deger={`~${say(sn, 0.5, 2.4, 600)}`} alt="KİŞİ" c={renk.murekkep} />
            <Kutu sn={sn} bas={3.5} ust="O GECE" deger={`${say(sn, 3.7, 5.8, 500)}+`} alt="KAYIP" c={renk.kirmiziAcik} />
          </div>
          <Kutu sn={sn} bas={12.9} ust="HAYATTA KALAN" deger={`${say(sn, 12.95, 13.7, 69)}`} alt="KİŞİ" c={renk.altin} buyuk />
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

// S24: 1890 → 1985 yıl sayacı, "95 YIL SONRA"
export const YilSayaci: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sn = f / fps;
  const yil = say(sn, 0.2, 2.4, 1985, 1890);
  const k = spring({frame: (sn - 2.5) * fps, fps, config: {damping: 11, stiffness: 170, mass: 0.6}});
  const bulanik = interpolate(sn, [0.2, 0.6, 2.0, 2.4], [0, 4, 4, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Film>
      <GirisCikis>
        <KagitZemin />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
          <div style={{fontFamily: yazi.daktilo, fontSize: 240, color: renk.murekkep, letterSpacing: 12, filter: `blur(${bulanik}px)`}}>{yil}</div>
          <div
            style={{
              fontFamily: yazi.etiket,
              fontWeight: 600,
              fontSize: 72,
              letterSpacing: 22,
              color: renk.altin,
              opacity: interpolate(k, [0, 0.3], [0, 1], {extrapolateRight: 'clamp'}),
              transform: `scale(${interpolate(k, [0, 1], [1.8, 1])})`,
            }}
          >
            95 YIL SONRA
          </div>
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

// S28: 0 → 215 yolcu + işleyen saat ve azalan süre çubuğu (build & drop #2)
const Saat: React.FC<{sn: number}> = ({sn}) => {
  const tik = Math.floor(sn * 2) / 2; // yarım saniyede bir tık
  const yelkovan = tik * 48;
  const akrep = tik * 4;
  return (
    <svg width={300} height={300} viewBox="-150 -150 300 300">
      <circle r={135} fill="none" stroke={renk.murekkep} strokeWidth={6} />
      {Array.from({length: 12}).map((_, i) => (
        <line key={i} x1={0} y1={-118} x2={0} y2={-100} stroke={renk.murekkep} strokeWidth={i % 3 ? 3 : 7} transform={`rotate(${i * 30})`} />
      ))}
      <line x1={0} y1={0} x2={0} y2={-60} stroke={renk.murekkep} strokeWidth={10} strokeLinecap="round" transform={`rotate(${akrep + 250})`} />
      <line x1={0} y1={20} x2={0} y2={-105} stroke={renk.kirmiziAcik} strokeWidth={5} strokeLinecap="round" transform={`rotate(${yelkovan})`} />
      <circle r={9} fill={renk.kirmiziAcik} />
    </svg>
  );
};

export const Sayac215: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sn = f / fps;
  const kalan = interpolate(sn, [0, 6.2], [0.62, 0.015], {extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
  const yanip = kalan < 0.2 && Math.floor(f / 8) % 2 === 0;
  return (
    <Film>
      <BuildDrop dropSaniye={1.0}>
        <GirisCikis cikis={0} giris={10}>
          <KagitZemin />
          <AbsoluteFill style={{flexDirection: 'row', justifyContent: 'center', alignItems: 'center', gap: 160}}>
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <div style={{fontFamily: yazi.baslik, fontWeight: 900, fontSize: 260, color: renk.murekkep, lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>
                {say(sn, 0.05, 1.9, 215)}
              </div>
              <div style={{fontFamily: yazi.etiket, fontSize: 48, letterSpacing: 14, color: renk.altin}}>JAPON YOLCU</div>
            </div>
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26}}>
              <Saat sn={sn + rastgele(1) * 3} />
              <div style={{width: 420, height: 22, border: `3px solid ${renk.murekkep}`, padding: 3}}>
                <div style={{width: `${kalan * 100}%`, height: '100%', background: yanip ? renk.kirmiziAcik : renk.kirmizi}} />
              </div>
              <div style={{fontFamily: yazi.etiket, fontSize: 40, letterSpacing: 12, color: kalan < 0.2 ? renk.kirmiziAcik : renk.soluk}}>SÜRE DOLMADAN</div>
            </div>
          </AbsoluteFill>
        </GirisCikis>
      </BuildDrop>
    </Film>
  );
};
