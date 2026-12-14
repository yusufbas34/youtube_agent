import React from 'react';

/**
 * cizgi-short'tan ilham alan ortak SVG filtreleri: alan derinliği (arka
 * plan bulanıklığı) ve boyalı/dokulu yüzey hissi. Her sahnenin <defs>
 * içine bir kez eklenir; <g filter="url(#dofBlur)"> ve <rect ...
 * filter="url(#paintTex)"> ile kullanılır.
 */
export const ToonFilterDefs: React.FC = () => (
	<>
		<filter id="dofBlur" x="-20%" y="-20%" width="140%" height="140%">
			<feGaussianBlur stdDeviation="7" />
		</filter>
		<filter id="dofBlurSoft" x="-20%" y="-20%" width="140%" height="140%">
			<feGaussianBlur stdDeviation="3.5" />
		</filter>
		<filter id="paintTex" x="-20%" y="-20%" width="140%" height="140%">
			<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="noise" />
			<feColorMatrix in="noise" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.05 0" />
		</filter>
		{/* yumurta-stili ölçümü: sıcak ışık / soğuk gölge split-tone + saf siyah
		    olmayan (lacivert/mor) vinyet. Ekrana sabit, kamera hareketinden bağımsız. */}
		<radialGradient id="gradeWarm" cx="50%" cy="36%" r="60%">
			<stop offset="0%" stopColor="#ffb347" stopOpacity="0.18" />
			<stop offset="55%" stopColor="#ffb347" stopOpacity="0.05" />
			<stop offset="100%" stopColor="#ffb347" stopOpacity="0" />
		</radialGradient>
		<radialGradient id="gradeVignette" cx="50%" cy="48%" r="72%">
			<stop offset="50%" stopColor="#0b0a14" stopOpacity="0" />
			<stop offset="100%" stopColor="#0b0a14" stopOpacity="0.5" />
		</radialGradient>
	</>
);

/** Zemin/duvar gibi büyük düz alanların üstüne hafif boyalı doku bindirir. */
export const PaintOverlay: React.FC<{x: number; y: number; w: number; h: number}> = ({x, y, w, h}) => (
	<rect x={x} y={y} width={w} height={h} filter="url(#paintTex)" style={{mixBlendMode: 'overlay'}} />
);

/** Tüm sahnenin üstüne, kameradan bağımsız sıcak/soğuk ton + vinyet bindirir.
 * creepTransform'un UYGULANMADIĞI dış katmanda, <g> kapandıktan sonra kullanılır. */
export const CinematicGrade: React.FC<{w: number; h: number}> = ({w, h}) => (
	<>
		<rect width={w} height={h} fill="url(#gradeWarm)" style={{mixBlendMode: 'soft-light'}} />
		<rect width={w} height={h} fill="url(#gradeVignette)" />
	</>
);
