import React, {useContext} from 'react';
import {IcFilm} from './baglam';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {rastgele} from './tema';

// Belgesel film görünümü: hafif titreme, sepya, gren, vinyet, ışık titremesi, sinema bantları.
export const Film: React.FC<{
  children: React.ReactNode;
  sepya?: number;
  bant?: boolean;
  titreme?: number;
}> = ({children, sepya = 0.35, bant = true, titreme = 1}) => {
  const ic = useContext(IcFilm);
  const f = useCurrentFrame();
  if (ic) return <AbsoluteFill>{children}</AbsoluteFill>;
  const adim = Math.floor(f / 2); // 30 değişim/sn: elde çekilmiş projektör hissi
  const dx = (rastgele(adim) - 0.5) * 2.4 * titreme;
  const dy = (rastgele(adim + 99) - 0.5) * 2.4 * titreme;
  const isik = 1 + (rastgele(adim + 7) - 0.5) * 0.05;
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          transform: `translate(${dx}px, ${dy}px) scale(1.01)`,
          filter: `sepia(${sepya}) brightness(${isik}) contrast(1.05)`,
        }}
      >
        {children}
      </AbsoluteFill>
      {/* Gren */}
      <AbsoluteFill style={{mixBlendMode: 'overlay', opacity: 0.32, pointerEvents: 'none'}}>
        <svg width="100%" height="100%">
          <filter id={`gren${adim % 8}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={adim % 8} />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#gren${adim % 8})`} />
        </svg>
      </AbsoluteFill>
      {/* Ara sıra beliren çizik */}
      {rastgele(adim * 3.1) > 0.93 ? (
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          <div
            style={{
              position: 'absolute',
              left: `${rastgele(adim + 5) * 100}%`,
              top: 0,
              width: 1.5,
              height: '100%',
              background: 'rgba(240,230,210,0.25)',
            }}
          />
        </AbsoluteFill>
      ) : null}
      {/* Vinyet */}
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.75) 100%)',
          pointerEvents: 'none',
        }}
      />
      {bant ? (
        <>
          <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 110, background: '#000'}} />
          <div style={{position: 'absolute', bottom: 0, left: 0, right: 0, height: 110, background: '#000'}} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};
