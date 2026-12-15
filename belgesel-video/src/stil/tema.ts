import {loadFont as loadPlayfair} from '@remotion/google-fonts/PlayfairDisplay';
import {loadFont as loadElite} from '@remotion/google-fonts/SpecialElite';
import {loadFont as loadOswald} from '@remotion/google-fonts/Oswald';

const baslik = loadPlayfair('normal', {weights: ['400', '700', '900'], subsets: ['latin', 'latin-ext']});
const daktilo = loadElite('normal', {weights: ['400'], subsets: ['latin', 'latin-ext']});
const etiket = loadOswald('normal', {weights: ['400', '600'], subsets: ['latin', 'latin-ext']});

export const FPS = 60;
export const W = 1920;
export const H = 1080;

export const renk = {
  zemin: '#14100c',
  kagit: '#2a2119',
  kara: '#4a3c2c',
  karaKenar: '#8a7356',
  deniz: '#1a1612',
  murekkep: '#e8d9b5',
  soluk: '#a8957a',
  kirmizi: '#b3261e',
  kirmiziAcik: '#d9463b',
  altin: '#c9a45c',
};

export const yazi = {
  baslik: baslik.fontFamily,
  daktilo: daktilo.fontFamily,
  etiket: etiket.fontFamily,
};

// Kare başına deterministik sözde-rastgele sayı (0..1)
export const rastgele = (n: number) => {
  const x = Math.sin(n * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};
