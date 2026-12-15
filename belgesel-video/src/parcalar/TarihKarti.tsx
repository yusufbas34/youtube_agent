import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {useSure} from '../stil/baglam';
import {renk, yazi} from '../stil/tema';
import {Film} from '../stil/Film';
import {BuildDrop, GirisCikis, KagitZemin} from './ortak';

export type TarihKartiProps = {tarih: string; yer?: string; uyari?: string; flas?: boolean};

const Icerik: React.FC<TarihKartiProps> = ({tarih, yer, uyari}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const harfAraligi = 4; // her harf 4 karede
  const gorunen = Math.min(tarih.length, Math.floor(f / harfAraligi));
  const yazmaBitti = tarih.length * harfAraligi;
  const imlec = f < yazmaBitti + 30 && Math.floor(f / 15) % 2 === 0;
  const cizgi = interpolate(f, [yazmaBitti, yazmaBitti + 30], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  const yerO = interpolate(f, [yazmaBitti + 15, yazmaBitti + 45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const damga = spring({frame: f - (yazmaBitti + 40), fps, config: {damping: 11, stiffness: 180, mass: 0.6}});
  const yaklas = interpolate(f, [0, d], [1, 1.06]);
  return (
    <AbsoluteFill>
      <KagitZemin />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `scale(${yaklas})`}}>
        <div style={{fontFamily: yazi.daktilo, fontSize: 132, color: renk.murekkep, letterSpacing: 6, whiteSpace: 'pre'}}>
          {tarih.slice(0, gorunen)}
          <span style={{opacity: imlec ? 1 : 0}}>_</span>
          <span style={{opacity: 0}}>{tarih.slice(gorunen)}</span>
        </div>
        <div style={{width: 760 * cizgi, height: 3, background: renk.altin, marginTop: 18, marginBottom: 26}} />
        {yer ? (
          <div style={{fontFamily: yazi.etiket, fontSize: 54, letterSpacing: 18, color: renk.soluk, opacity: yerO}}>{yer}</div>
        ) : null}
        {uyari ? (
          <div
            style={{
              marginTop: 40,
              fontFamily: yazi.etiket,
              fontWeight: 600,
              fontSize: 58,
              letterSpacing: 10,
              color: renk.kirmiziAcik,
              border: `6px solid ${renk.kirmiziAcik}`,
              padding: '10px 34px',
              transform: `rotate(-4deg) scale(${interpolate(damga, [0, 1], [2.2, 1])})`,
              opacity: interpolate(damga, [0, 0.3], [0, 0.9], {extrapolateRight: 'clamp'}),
            }}
          >
            {uyari}
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const TarihKarti: React.FC<TarihKartiProps> = (p) => (
  <Film>
    {p.flas ? (
      <BuildDrop>
        <GirisCikis cikis={0}>
          <Icerik {...p} />
        </GirisCikis>
      </BuildDrop>
    ) : (
      <GirisCikis>
        <Icerik {...p} />
      </GirisCikis>
    )}
  </Film>
);
