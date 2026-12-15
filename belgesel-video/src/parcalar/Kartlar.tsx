import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {useSure} from '../stil/baglam';
import {renk, yazi} from '../stil/tema';
import {Film} from '../stil/Film';
import {GirisCikis, KagitZemin} from './ortak';

// S31: telifli afiş yerine film yazı kartı
export const FilmKarti: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const ac = interpolate(f, [0, 1.2 * fps], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const alt = interpolate(f, [1.0 * fps, 1.8 * fps], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Film>
      <GirisCikis>
        <KagitZemin />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `scale(${interpolate(f, [0, d], [1, 1.05])})`}}>
          <div style={{width: 900 * ac, height: 2, background: renk.altin, marginBottom: 30}} />
          <div style={{fontFamily: yazi.baslik, fontWeight: 700, fontSize: 150, letterSpacing: 26 * ac + 4, color: renk.murekkep, opacity: ac}}>ERTUĞRUL 1890</div>
          <div style={{width: 900 * ac, height: 2, background: renk.altin, marginTop: 30}} />
          <div style={{fontFamily: yazi.etiket, fontSize: 44, letterSpacing: 12, color: renk.soluk, marginTop: 40, opacity: alt}}>
            TÜRKİYE – JAPONYA ORTAK YAPIMI · 2015
          </div>
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

// S32: kapanış — mühürlü mektup ve 1890 — 1985
export const Kapanis: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const sn = f / fps;
  const muhur = spring({frame: (sn - 0.4) * fps, fps, config: {damping: 13, stiffness: 140, mass: 0.8}});
  const tarih1 = interpolate(sn, [2.6, 3.4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const tarih2 = interpolate(sn, [4.4, 5.2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cizgi = interpolate(sn, [3.2, 4.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  return (
    <Film>
      <GirisCikis giris={24} cikis={Math.round(1.6 * fps)}>
        <KagitZemin ton="#33281d" />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `scale(${interpolate(f, [0, d], [1.04, 1])})`}}>
          {/* Zarf */}
          <svg width={900} height={520} viewBox="0 0 900 520" style={{position: 'absolute', top: 170}}>
            <rect x={20} y={20} width={860} height={480} fill="#d8c39a" stroke="#8a7356" strokeWidth={4} />
            <path d="M20,20 L450,300 L880,20" fill="none" stroke="#8a7356" strokeWidth={4} />
            <path d="M20,500 L360,240 M880,500 L540,240" fill="none" stroke="#a8916c" strokeWidth={3} />
            <g transform={`translate(450,300) scale(${interpolate(muhur, [0, 1], [2.2, 1])}) rotate(${(1 - muhur) * -25})`} opacity={interpolate(muhur, [0, 0.25], [0, 1], {extrapolateRight: 'clamp'})}>
              <path
                d="M0,-92 C30,-96 52,-80 70,-62 C92,-40 96,-14 92,12 C88,44 66,72 36,86 C8,98 -28,96 -54,80 C-82,62 -96,32 -94,0 C-92,-34 -72,-66 -42,-84 C-28,-90 -14,-92 0,-92 Z"
                fill="#8e1b16"
              />
              <circle r={66} fill="none" stroke="#5e100c" strokeWidth={5} />
              {/* Hilal ve yıldız */}
              <path d="M-10,-40 A42,42 0 1,0 -10,40 A33,33 0 1,1 -10,-40 Z" fill="#c0392b" stroke="#5e100c" strokeWidth={2} />
              <polygon
                points={Array.from({length: 10})
                  .map((_, i) => {
                    const r = i % 2 ? 9 : 22;
                    const a = (Math.PI / 5) * i - Math.PI / 2;
                    return `${28 + r * Math.cos(a)},${r * Math.sin(a)}`;
                  })
                  .join(' ')}
                fill="#c0392b"
                stroke="#5e100c"
                strokeWidth={2}
              />
            </g>
          </svg>
          <div style={{position: 'absolute', top: 760, display: 'flex', alignItems: 'center', gap: 40}}>
            <div style={{fontFamily: yazi.daktilo, fontSize: 96, color: renk.murekkep, opacity: tarih1}}>1890</div>
            <div style={{width: 260 * cizgi, height: 3, background: renk.altin}} />
            <div style={{fontFamily: yazi.daktilo, fontSize: 96, color: renk.murekkep, opacity: tarih2}}>1985</div>
          </div>
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};

// S23: Osmanlı ve Japon bayrakları yan yana, hafif dalgalanarak
const Bayrak: React.FC<{tur: 'osmanli' | 'japon'; f: number}> = ({tur, f}) => {
  const W2 = 560, H2 = 380, N = 28;
  const dal = (x: number) => Math.sin(x / 70 - f / 14) * (x / W2) * 16;
  const ust = Array.from({length: N + 1}, (_, i) => {
    const x = (i / N) * W2;
    return `${x},${dal(x)}`;
  });
  const alt = Array.from({length: N + 1}, (_, i) => {
    const x = W2 - (i / N) * W2;
    return `${x},${H2 + dal(x)}`;
  });
  const id = `bayrak-${tur}`;
  const golge = Array.from({length: 8}, (_, i) => (
    <rect key={i} x={(i * W2) / 8} y={-30} width={W2 / 8} height={H2 + 60} fill="#000" opacity={0.12 * (1 + Math.sin((i * W2) / 8 / 70 - f / 14)) / 2} />
  ));
  return (
    <svg width={W2 + 20} height={H2 + 60} viewBox={`-10 -30 ${W2 + 20} ${H2 + 60}`}>
      <clipPath id={id}>
        <polygon points={[...ust, ...alt].join(' ')} />
      </clipPath>
      <g clipPath={`url(#${id})`}>
        {tur === 'osmanli' ? (
          <>
            <rect x={-10} y={-30} width={W2 + 20} height={H2 + 60} fill="#b3261e" />
            <circle cx={230} cy={H2 / 2} r={95} fill="#f4ead6" />
            <circle cx={258} cy={H2 / 2} r={78} fill="#b3261e" />
            <polygon
              points={Array.from({length: 10}, (_, i) => {
                const r = i % 2 ? 18 : 44;
                const a = (Math.PI / 5) * i - Math.PI / 2 + 0.3;
                return `${330 + r * Math.cos(a)},${H2 / 2 + r * Math.sin(a)}`;
              }).join(' ')}
              fill="#f4ead6"
            />
          </>
        ) : (
          <>
            <rect x={-10} y={-30} width={W2 + 20} height={H2 + 60} fill="#f1e8d6" />
            <circle cx={W2 / 2} cy={H2 / 2} r={114} fill="#b3261e" />
          </>
        )}
        {golge}
      </g>
    </svg>
  );
};

export const IkiBayrak: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const g = (bas: number) => interpolate(f, [bas * fps, bas * fps + 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Film>
      <GirisCikis>
        <KagitZemin ton="#3a2e22" />
        <AbsoluteFill style={{flexDirection: 'row', justifyContent: 'center', alignItems: 'center', gap: 70, transform: `scale(${interpolate(f, [0, d], [1, 1.06])})`}}>
          <div style={{opacity: g(0.2), filter: 'sepia(0.35) contrast(0.95)'}}>
            <Bayrak tur="osmanli" f={f} />
          </div>
          <div style={{opacity: g(0.8), filter: 'sepia(0.35) contrast(0.95)'}}>
            <Bayrak tur="japon" f={f + 20} />
          </div>
        </AbsoluteFill>
      </GirisCikis>
    </Film>
  );
};
