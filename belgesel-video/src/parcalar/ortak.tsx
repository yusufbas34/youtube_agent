import React from 'react';
import {AbsoluteFill, interpolate, Easing, useCurrentFrame, useVideoConfig} from 'remotion';
import {useSure} from '../stil/baglam';
import {renk, rastgele} from '../stil/tema';

// Koyu, lekeli eski kâğıt zemin
export const KagitZemin: React.FC<{ton?: string}> = ({ton = renk.kagit}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, ${ton} 0%, ${renk.zemin} 75%)`}}>
    <svg width="100%" height="100%" style={{position: 'absolute', opacity: 0.35, mixBlendMode: 'multiply'}}>
      <filter id="leke">
        <feTurbulence type="fractalNoise" baseFrequency="0.006" numOctaves={4} seed={3} />
        <feColorMatrix type="matrix" values="0 0 0 0 0.1  0 0 0 0 0.07  0 0 0 0 0.04  0 0 0 1.4 -0.4" />
      </filter>
      <rect width="100%" height="100%" filter="url(#leke)" />
    </svg>
  </AbsoluteFill>
);

// Sahne başı/sonu yumuşak kararma
export const GirisCikis: React.FC<{children: React.ReactNode; giris?: number; cikis?: number}> = ({
  children,
  giris = 18,
  cikis = 18,
}) => {
  const f = useCurrentFrame();
  const d = useSure();
  const o = Math.min(
    giris ? interpolate(f, [0, giris], [0, 1], {extrapolateRight: 'clamp'}) : 1,
    cikis ? interpolate(f, [d - cikis, d], [1, 0], {extrapolateLeft: 'clamp'}) : 1,
  );
  return <AbsoluteFill style={{opacity: o}}>{children}</AbsoluteFill>;
};

// Build & drop: sonlara doğru gerilim (yaklaşma + sarsıntı), sonra beyaz flaş ve kesme siyah
export const BuildDrop: React.FC<{children: React.ReactNode; dropSaniye?: number}> = ({children, dropSaniye = 1.4}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const dropKare = d - Math.round(dropSaniye * fps);
  const gerilim = interpolate(f, [dropKare - 2.5 * fps, dropKare], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.in(Easing.cubic),
  });
  const sars = gerilim * 7;
  const dx = (rastgele(f) - 0.5) * sars;
  const dy = (rastgele(f + 50) - 0.5) * sars;
  const flas = interpolate(f, [dropKare, dropKare + 3, dropKare + 10], [0, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const siyah = f >= dropKare + 3;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `translate(${dx}px,${dy}px) scale(${1 + gerilim * 0.08})`}}>{children}</AbsoluteFill>
      {siyah ? <AbsoluteFill style={{background: '#000'}} /> : null}
      <AbsoluteFill style={{background: '#fff8ea', opacity: flas}} />
    </AbsoluteFill>
  );
};
