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
	</>
);

/** Zemin/duvar gibi büyük düz alanların üstüne hafif boyalı doku bindirir. */
export const PaintOverlay: React.FC<{x: number; y: number; w: number; h: number}> = ({x, y, w, h}) => (
	<rect x={x} y={y} width={w} height={h} filter="url(#paintTex)" style={{mixBlendMode: 'overlay'}} />
);
