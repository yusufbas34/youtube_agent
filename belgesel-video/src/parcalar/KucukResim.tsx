import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {renk, yazi} from '../stil/tema';

// YouTube küçük resmi (1280x720): fırtınadaki gemi + büyük başlık
export type KucukResimProps = {resim?: string; ust?: string; baslik?: string; vurgu?: string; slogan?: string};

export const KucukResim: React.FC<KucukResimProps> = ({
  resim = 'gorseller/28_gemi_parcalaniyor.jpg',
  ust = '1890 · 1985',
  baslik = 'ERTUĞRUL',
  vurgu = '95 YILLIK BORÇ',
  slogan = 'Japonya bu iyiliği\nhiç unutmadı.',
}) => (
  <AbsoluteFill style={{background: renk.zemin}}>
    <Img src={staticFile(resim)}
      style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover',
        filter: 'sepia(0.75) contrast(1.25) brightness(0.8)', transform: 'scale(1.16)', transformOrigin: '35% 50%'}} />
    <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(10,7,4,0.92) 0%, rgba(10,7,4,0.7) 45%, rgba(10,7,4,0.05) 80%)'}} />
    <AbsoluteFill style={{boxShadow: 'inset 0 0 220px rgba(0,0,0,0.9)'}} />
    <div style={{position: 'absolute', left: 70, top: 120, width: 760}}>
      <div style={{fontFamily: yazi.etiket, color: renk.altin, fontSize: 40, letterSpacing: 10}}>{ust}</div>
      <div style={{fontFamily: yazi.baslik, color: renk.murekkep, fontSize: baslik.length > 10 ? Math.max(80, 150 - (baslik.length - 10) * 9) : 150, fontWeight: 900, lineHeight: 1.0,
        marginTop: 10, textShadow: '0 6px 30px rgba(0,0,0,0.9)'}}>{baslik}</div>
      <div style={{display: 'inline-block', marginTop: 26, background: renk.kirmizi, color: '#fff',
        fontFamily: yazi.etiket, fontWeight: 700, fontSize: 64, letterSpacing: 4, padding: '8px 26px',
        transform: 'rotate(-2deg)'}}>{vurgu}</div>
      <div style={{fontFamily: yazi.daktilo, color: renk.murekkep, fontSize: 34, marginTop: 34, lineHeight: 1.35,
        textShadow: '0 2px 12px #000', whiteSpace: 'pre-line'}}>{slogan}</div>
    </div>
  </AbsoluteFill>
);
