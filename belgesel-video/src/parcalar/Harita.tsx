import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, Easing, useCurrentFrame, useVideoConfig, spring} from 'remotion';
import {geoMercator, geoPath, geoGraticule10} from 'd3-geo';
import type {FeatureCollection} from 'geojson';
import {useSure} from '../stil/baglam';
import {renk, yazi, W, H} from '../stil/tema';
import dunya from '../veri/dunya.json';
import japonya from '../veri/japonya.json';
import kasinozaki from '../veri/kasinozaki.json';
import iran from '../veri/iran.json';
import ulkeler from '../veri/ulkeler.json';

const VERI: Record<string, FeatureCollection> = {
  dunya: dunya as unknown as FeatureCollection,
  japonya: japonya as unknown as FeatureCollection,
  kasinozaki: kasinozaki as unknown as FeatureCollection,
  iran: iran as unknown as FeatureCollection,
  ulkeler: ulkeler as unknown as FeatureCollection,
};

export type LonLat = [number, number];
export type Kutu = [LonLat, LonLat]; // [batı-güney, doğu-kuzey]

export type Isaret = {
  ad: string;
  konum: LonLat;
  sn: number; // belirdiği an
  tip?: 'nokta' | 'buyuk' | 'fener' | 'yazi' | 'carpi';
  yon?: 'sag' | 'sol' | 'ust' | 'alt';
  boy?: number;
};

export type Rota = {
  noktalar: LonLat[];
  basSn: number;
  bitisSn: number;
  renk?: string;
  ikon?: 'gemi' | 'ucak' | 'ikiGemi';
  kesikli?: boolean;
};

export type HaritaProps = {
  veri: keyof typeof VERI;
  kameraBas: Kutu;
  kameraSon?: Kutu;
  kameraSn?: [number, number];
  rotalar?: Rota[];
  isaretler?: Isaret[];
  vurgu?: {ad: string; basSn: number; bitisSn: number; merkez: LonLat};
  ust?: (sn: number, ekran: (p: LonLat) => [number, number]) => React.ReactNode;
};

type Ekran = {x: number; y: number; s: number};

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export const Harita: React.FC<HaritaProps> = ({veri, kameraBas, kameraSon, kameraSn, rotalar = [], isaretler = [], vurgu, ust}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const d = useSure();
  const sn = f / fps;
  const fc = VERI[veri];

  // Temel izdüşüm: başlangıç kutusuna göre biraz geniş kadraj
  const proj = useMemo(() => {
    const [[a, b], [c, e]] = kameraBas;
    return geoMercator().fitExtent(
      [
        [0, 0],
        [W, H],
      ],
      {type: 'MultiPoint', coordinates: [[a, b], [c, e]]} as any,
    );
  }, [kameraBas]);
  const yol = useMemo(() => geoPath(proj), [proj]);
  const karaYolu = useMemo(() => fc.features.map((ft) => yol(ft as any) ?? ''), [fc, yol]);
  const izgara = useMemo(() => yol(geoGraticule10() as any) ?? '', [yol]);

  // Kamera: kutudan ekran dönüşümü (ölçek + kaydırma)
  const kutuEkran = (k: Kutu): Ekran => {
    const p0 = proj(k[0])!;
    const p1 = proj(k[1])!;
    const rw = Math.abs(p1[0] - p0[0]);
    const rh = Math.abs(p1[1] - p0[1]);
    const s = Math.min((W - 160) / rw, (H - 300) / rh); // sinema bantları ve kenar payı
    const cx = (p0[0] + p1[0]) / 2;
    const cy = (p0[1] + p1[1]) / 2;
    return {x: W / 2 - cx * s, y: H / 2 - cy * s, s};
  };
  const e0 = kutuEkran(kameraBas);
  const e1 = kameraSon ? kutuEkran(kameraSon) : e0;
  const [k0, k1] = kameraSn ?? [0, d / fps];
  const t = interpolate(sn, [k0, k1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  // Ölçeği logaritmik geçir: yakınlaşma doğal görünsün
  const s = Math.exp(lerp(Math.log(e0.s), Math.log(e1.s), t));
  const odak0 = [(W / 2 - e0.x) / e0.s, (H / 2 - e0.y) / e0.s];
  const odak1 = [(W / 2 - e1.x) / e1.s, (H / 2 - e1.y) / e1.s];
  const ox = lerp(odak0[0], odak1[0], t);
  const oy = lerp(odak0[1], odak1[1], t);
  const tx = W / 2 - ox * s;
  const ty = H / 2 - oy * s;
  const ekran = (p: LonLat): [number, number] => {
    const q = proj(p)!;
    return [q[0] * s + tx, q[1] * s + ty];
  };

  return (
    <AbsoluteFill style={{background: renk.deniz}}>
      <svg width={W} height={H}>
        <defs>
          <pattern id="tarama" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <line x1="0" y1="0" x2="0" y2="14" stroke={renk.kirmiziAcik} strokeWidth="5" opacity="0.55" />
          </pattern>
          <radialGradient id="denizIsik" cx="50%" cy="45%" r="70%">
            <stop offset="0%" stopColor="#2a221a" />
            <stop offset="100%" stopColor="#100c09" />
          </radialGradient>
        </defs>
        <rect width={W} height={H} fill="url(#denizIsik)" />
        <g transform={`translate(${tx},${ty}) scale(${s})`}>
          <path d={izgara} fill="none" stroke={renk.soluk} strokeOpacity={0.12} strokeWidth={1} vectorEffect="non-scaling-stroke" />
          {karaYolu.map((p, i) => (
            <path key={i} d={p} fill={renk.kara} stroke={renk.karaKenar} strokeWidth={1.4} vectorEffect="non-scaling-stroke" />
          ))}
          {vurgu
            ? fc.features.map((ft, i) =>
                ((ft.properties as any)?.ad === vurgu.ad || (ft.properties as any)?.en === vurgu.ad) ? (
                  <Vurgu key={i} d={karaYolu[i]} merkez={proj(vurgu.merkez)!} sn={sn} basSn={vurgu.basSn} bitisSn={vurgu.bitisSn} s={s} />
                ) : null,
              )
            : null}
        </g>
        {rotalar.map((r, i) => (
          <RotaCiz key={i} r={r} sn={sn} ekran={ekran} />
        ))}
      </svg>
      {isaretler.map((m, i) => (
        <IsaretCiz key={i} m={m} ekran={ekran} f={f} fps={fps} />
      ))}
      {ust ? ust(sn, ekran) : null}
    </AbsoluteFill>
  );
};

const Vurgu: React.FC<{d: string; merkez: [number, number]; sn: number; basSn: number; bitisSn: number; s: number}> = ({
  d,
  merkez,
  sn,
  basSn,
  bitisSn,
  s,
}) => {
  const t = interpolate(sn, [basSn, bitisSn], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad)});
  const yaricap = t * 2400 / s;
  const id = 'vurguKes';
  return (
    <>
      <clipPath id={id}>
        <circle cx={merkez[0]} cy={merkez[1]} r={yaricap} />
      </clipPath>
      <g clipPath={`url(#${id})`}>
        <path d={d} fill={renk.kirmizi} fillOpacity={0.55} />
        <path d={d} fill="url(#tarama)" />
      </g>
      <path d={d} fill="none" stroke={renk.kirmiziAcik} strokeWidth={3} strokeOpacity={t} vectorEffect="non-scaling-stroke" />
    </>
  );
};

const RotaCiz: React.FC<{r: Rota; sn: number; ekran: (p: LonLat) => [number, number]}> = ({r, sn, ekran}) => {
  const pts = r.noktalar.map(ekran);
  const boy: number[] = [0];
  for (let i = 1; i < pts.length; i++) boy.push(boy[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const toplam = boy[boy.length - 1];
  const t = interpolate(sn, [r.basSn, r.bitisSn], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
  if (t <= 0) return null;
  const hedef = t * toplam;
  let i = 1;
  while (i < boy.length - 1 && boy[i] < hedef) i++;
  const u = (hedef - boy[i - 1]) / Math.max(1e-6, boy[i] - boy[i - 1]);
  const bas: [number, number] = [lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u)];
  const cizilen = [...pts.slice(0, i), bas];
  const d = cizilen.map((p, k) => `${k ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  const aci = (Math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]) * 180) / Math.PI;
  const c = r.renk ?? renk.kirmiziAcik;
  return (
    <g>
      <path d={d} fill="none" stroke="#000" strokeOpacity={0.5} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
      <path
        d={d}
        fill="none"
        stroke={c}
        strokeWidth={5}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={r.kesikli ? '14 12' : undefined}
      />
      {r.ikon && t < 1 ? <Ikon tip={r.ikon} x={bas[0]} y={bas[1]} aci={aci} renk={c} /> : null}
    </g>
  );
};

const Ikon: React.FC<{tip: 'gemi' | 'ucak' | 'ikiGemi'; x: number; y: number; aci: number; renk: string}> = ({tip, x, y, aci, renk: c}) => {
  if (tip === 'ucak') {
    return (
      <g transform={`translate(${x},${y}) rotate(${aci})`}>
        <path d="M22,0 L6,-4 L-4,-20 L-10,-20 L-4,-4 L-16,-3 L-21,-10 L-25,-10 L-22,0 L-25,10 L-21,10 L-16,3 L-4,4 L-10,20 L-4,20 L6,4 Z" fill={renk.murekkep} stroke="#000" strokeWidth={1.5} />
      </g>
    );
  }
  const gemi = (dy: number) => (
    <g transform={`translate(0,${dy})`}>
      <path d="M18,0 L8,-7 L-16,-7 L-18,0 L-16,7 L8,7 Z" fill={renk.murekkep} stroke="#000" strokeWidth={1.5} />
      <circle r={3} fill={c} />
    </g>
  );
  return (
    <g transform={`translate(${x},${y}) rotate(${aci})`}>
      {tip === 'ikiGemi' ? (
        <>
          {gemi(-13)}
          <g transform="translate(-30,0)">{gemi(13)}</g>
        </>
      ) : (
        gemi(0)
      )}
    </g>
  );
};

const IsaretCiz: React.FC<{m: Isaret; ekran: (p: LonLat) => [number, number]; f: number; fps: number}> = ({m, ekran, f, fps}) => {
  const k = spring({frame: f - m.sn * fps, fps, config: {damping: 14, stiffness: 160}});
  if (k <= 0.001) return null;
  const [x, y] = ekran(m.konum);
  const tip = m.tip ?? 'nokta';
  const boy = m.boy ?? (tip === 'buyuk' ? 46 : 36);
  const yon = m.yon ?? 'sag';
  const ofset = 26;
  const yaziStil: React.CSSProperties = {
    position: 'absolute',
    whiteSpace: 'nowrap',
    fontFamily: tip === 'buyuk' ? yazi.baslik : yazi.etiket,
    fontWeight: tip === 'buyuk' ? 700 : 400,
    letterSpacing: tip === 'yazi' ? 10 : 3,
    fontSize: boy,
    color: tip === 'yazi' ? renk.soluk : renk.murekkep,
    textShadow: '0 2px 10px #000, 0 0 3px #000',
    opacity: k,
    fontStyle: tip === 'yazi' ? 'italic' : 'normal',
  };
  const konum: React.CSSProperties =
    tip === 'yazi'
      ? {left: x, top: y, transform: 'translate(-50%,-50%)'}
      : yon === 'sag'
        ? {left: x + ofset, top: y, transform: 'translateY(-50%)'}
        : yon === 'sol'
          ? {left: x - ofset, top: y, transform: 'translate(-100%,-50%)'}
          : yon === 'ust'
            ? {left: x, top: y - ofset, transform: 'translate(-50%,-100%)'}
            : {left: x, top: y + ofset, transform: 'translate(-50%,0)'};
  const nabiz = 1 + 0.5 * ((f / fps) % 1.6) / 1.6;
  return (
    <>
      {tip !== 'yazi' ? (
        <svg style={{position: 'absolute', left: 0, top: 0}} width={W} height={H}>
          {tip === 'fener' ? (
            <g transform={`translate(${x},${y})`} opacity={k}>
              <circle r={60 * nabiz} fill="none" stroke={renk.altin} strokeOpacity={0.5 * (2 - nabiz)} strokeWidth={3} />
              <circle r={14} fill={renk.altin} />
              <circle r={28} fill={renk.altin} fillOpacity={0.25} />
            </g>
          ) : tip === 'carpi' ? (
            <g transform={`translate(${x},${y}) scale(${k})`} stroke={renk.kirmiziAcik} strokeWidth={8} strokeLinecap="round">
              <line x1={-18} y1={-18} x2={18} y2={18} />
              <line x1={18} y1={-18} x2={-18} y2={18} />
            </g>
          ) : (
            <g transform={`translate(${x},${y}) scale(${k})`}>
              <circle r={tip === 'buyuk' ? 13 : 10} fill={renk.murekkep} stroke="#000" strokeWidth={3} />
              <circle r={tip === 'buyuk' ? 26 * nabiz : 20 * nabiz} fill="none" stroke={renk.murekkep} strokeOpacity={0.6 * (2 - nabiz)} strokeWidth={2} />
            </g>
          )}
        </svg>
      ) : null}
      <div style={{...yaziStil, ...konum}}>{m.ad}</div>
    </>
  );
};
