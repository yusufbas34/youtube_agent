import React from 'react';
import {Composition, Folder} from 'remotion';
import {FPS, W, H} from './stil/tema';
import {TarihKarti, TarihKartiProps} from './parcalar/TarihKarti';
import {SayacKayip, YilSayaci, Sayac215} from './parcalar/Sayaclar';
import {FilmKarti, Kapanis} from './parcalar/Kartlar';
import {KucukResim} from './parcalar/KucukResim';
import {Shorts, SHORTS_KARE} from './kurgu/Shorts';
import {Belgesel, BELGESEL_KARE} from './kurgu/Belgesel';
import {HaritaRota, HaritaKiyi, HaritaKasinozaki, HaritaDonus, HaritaYasakBolge} from './parcalar/Haritalar';

const sn = (s: number) => Math.round(s * FPS);
const ortak = {fps: FPS, width: W, height: H};

const kartlar: {id: string; s: number; p: TarihKartiProps}[] = [
  {id: 'R03-kart-mart-1985', s: 4, p: {tarih: 'MART 1985', yer: 'TAHRAN'}},
  {id: 'R16-kart-7-haziran-1890', s: 4.5, p: {tarih: '7 HAZİRAN 1890', yer: 'YOKOHAMA'}},
  {id: 'R20-kart-15-eylul-1890', s: 5, p: {tarih: '15 EYLÜL 1890', uyari: 'TAYFUN UYARISI'}},
  {id: 'R29-kart-16-eylul-1890', s: 6.6, p: {tarih: '16 EYLÜL 1890', yer: 'GECE', flas: true}},
];

export const Root: React.FC = () => (
  <>
  <Composition id="Belgesel" component={Belgesel} durationInFrames={BELGESEL_KARE} {...ortak} />
  <Composition id="Shorts" component={Shorts} durationInFrames={Math.max(1, SHORTS_KARE)} fps={30} width={1080} height={1920} />
  <Composition id="KucukResim" component={KucukResim} durationInFrames={1} fps={FPS} width={1280} height={720} />
  <Folder name="Remotion-ogeleri">
    {kartlar.map((k) => (
      <Composition key={k.id} id={k.id} component={TarihKarti} durationInFrames={sn(k.s)} defaultProps={k.p} {...ortak} />
    ))}
    <Composition id="R13-harita-rota" component={HaritaRota} durationInFrames={sn(16)} {...ortak} />
    <Composition id="R22-harita-kiyi-rota" component={HaritaKiyi} durationInFrames={sn(8)} {...ortak} />
    <Composition id="R26-harita-kasinozaki" component={HaritaKasinozaki} durationInFrames={sn(9.5)} {...ortak} />
    <Composition id="R30-sayac-kayip" component={SayacKayip} durationInFrames={sn(14.5)} {...ortak} />
    <Composition id="R43-harita-donus" component={HaritaDonus} durationInFrames={sn(14.3)} {...ortak} />
    <Composition id="R49-kart-95-yil" component={YilSayaci} durationInFrames={sn(4.5)} {...ortak} />
    <Composition id="R51-harita-yasak-bolge" component={HaritaYasakBolge} durationInFrames={sn(14)} {...ortak} />
    <Composition id="R57-sayac-215" component={Sayac215} durationInFrames={sn(7.2)} {...ortak} />
    <Composition id="R61-film-karti" component={FilmKarti} durationInFrames={sn(4.5)} {...ortak} />
    <Composition id="R63-kapanis-mektup" component={Kapanis} durationInFrames={sn(8)} {...ortak} />
  </Folder>
  </>
);
