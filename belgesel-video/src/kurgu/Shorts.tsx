import React from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Film} from '../stil/Film';
import {OgeKutusu} from '../stil/baglam';
import {renk, yazi, W, H} from '../stil/tema';
import {KagitZemin} from '../parcalar/ortak';
import {Cekim, GENEL, Resim, Gecis} from './Belgesel';
import shorts from './shorts.json';

// Dikey (9:16) kısa video: aynı görseller/öğeler + kelime kelime büyük altyazı.
type Kelime = {w: string; s: number; e: number}; // kare

const GECIS = 8;
const SW = 1080;

const OgeDikey: React.FC<{c: Cekim; sure: number}> = ({c, sure}) => {
  const Oge = c.bilesen ? GENEL[c.bilesen] : null;
  if (!Oge) return null;
  const olcek = 0.85; // kenarlar biraz kırpılır, yazılar okunur kalır
  return (
    <AbsoluteFill>
      <KagitZemin />
      <div style={{position: 'absolute', left: (SW - W * olcek) / 2, top: 240, width: W, height: H, transform: `scale(${olcek})`, transformOrigin: 'top left'}}>
        <OgeKutusu sure={sure}>
          <Oge {...(c.props ?? {})} />
        </OgeKutusu>
      </div>
    </AbsoluteFill>
  );
};

const Altyazi: React.FC<{kelimeler: Kelime[]}> = ({kelimeler}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  // 3'erli gruplar; grup, ilk kelimesi başladığında görünür
  const gruplar: Kelime[][] = [];
  kelimeler.forEach((k, i) => {
    if (i % 3 === 0) gruplar.push([]);
    gruplar[gruplar.length - 1].push(k);
  });
  const g = gruplar.find((gr, i) => f >= gr[0].s && f < (gruplar[i + 1]?.[0].s ?? gr[gr.length - 1].e + fps));
  if (!g) return null;
  const pop = spring({frame: f - g[0].s, fps, config: {damping: 14, stiffness: 200}});
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 1180, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 26px', transform: `scale(${0.85 + 0.15 * pop})`}}>
      {g.map((k, i) => {
        const aktif = f >= k.s && f < k.e + 4;
        return (
          <span key={i} style={{fontFamily: yazi.etiket, fontWeight: 600, fontSize: 104, lineHeight: 1.15, color: aktif ? '#ffd54a' : '#fff', textShadow: '0 0 18px rgba(0,0,0,0.95), 0 6px 0 rgba(0,0,0,0.85)', WebkitTextStroke: '3px #000'}}>
            {k.w.toLocaleUpperCase('tr')}
          </span>
        );
      })}
    </div>
  );
};

const UstYazi: React.FC<{metin: string; bas: number; bit: number}> = ({metin, bas, bit}) => {
  const f = useCurrentFrame();
  const o = Math.min(interpolate(f, [bas, bas + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), interpolate(f, [bit - 10, bit], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: 250, textAlign: 'center', opacity: o}}>
      <span style={{fontFamily: yazi.baslik, fontWeight: 900, fontSize: 76, lineHeight: 1.15, color: renk.murekkep, background: 'rgba(10,7,4,0.78)', padding: '6px 22px', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>
        {metin}
      </span>
    </div>
  );
};

export const Shorts: React.FC = () => {
  const {durationInFrames} = useVideoConfig();
  const cekimler = shorts.cekimler as Cekim[];
  const kelimeler = shorts.kelimeler as Kelime[];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Film bant={false}>
        {cekimler.map((c, i) => {
          const bas = Math.max(0, c.bas - GECIS);
          const sure = c.bit - bas;
          return (
            <Sequence key={i} from={bas} durationInFrames={sure}>
              <Gecis kesme={i === 0}>{c.tur === 'oge' ? <OgeDikey c={c} sure={sure} /> : <Resim c={c} sure={sure} sira={i} />}</Gecis>
            </Sequence>
          );
        })}
      </Film>
      <Altyazi kelimeler={kelimeler} />
      {shorts.kanca ? <UstYazi metin={shorts.kanca} bas={0} bit={Math.min(durationInFrames, 3.2 * 30)} /> : null}
      {shorts.son ? <UstYazi metin={shorts.son} bas={durationInFrames - 2.6 * 30} bit={durationInFrames} /> : null}
    </AbsoluteFill>
  );
};

export const SHORTS_KARE: number = shorts.toplamKare;
