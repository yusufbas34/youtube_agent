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
		{/* Hale düşüşü rehberde ölçülmüş: 1080 genişlikte 20 px ötede tepe
		    parlaklığın 0,45'i, 40 px ötede 0,37'si — yani alışılmadık biçimde
		    DÜZ. 1920 genişlik için ~1,78 kat ölçeklendi. */}
		<radialGradient id="keyHaloWarm">
			<stop offset="0%" stopColor="#fff1c8" stopOpacity="0.95" />
			<stop offset="14%" stopColor="#ffd98a" stopOpacity="0.45" />
			<stop offset="27%" stopColor="#ffc46a" stopOpacity="0.37" />
			<stop offset="60%" stopColor="#f0a24e" stopOpacity="0.17" />
			<stop offset="100%" stopColor="#e08840" stopOpacity="0" />
		</radialGradient>
		<radialGradient id="keyHaloCool">
			<stop offset="0%" stopColor="#f2f6ff" stopOpacity="0.95" />
			<stop offset="14%" stopColor="#cddcff" stopOpacity="0.45" />
			<stop offset="27%" stopColor="#aec4f5" stopOpacity="0.37" />
			<stop offset="60%" stopColor="#7e9ad8" stopOpacity="0.17" />
			<stop offset="100%" stopColor="#5f7cc0" stopOpacity="0" />
		</radialGradient>
	</>
);

/** Zemin/duvar gibi büyük düz alanların üstüne hafif boyalı doku bindirir. */
export const PaintOverlay: React.FC<{x: number; y: number; w: number; h: number}> = ({x, y, w, h}) => (
	<rect x={x} y={y} width={w} height={h} filter="url(#paintTex)" style={{mixBlendMode: 'overlay'}} />
);

/** Sahnenin tek ana ışık kaynağı: güneş, ay, meşale, kandil. Rehber her sahnede
 * görünen bir kaynak istiyor ("karelerin dörtte üçünde ekranda parlayan bir
 * kaynak var") ve kaynağın beyazdan parlak verilmesini, çevresine geniş-düz bir
 * hale taşımasını söylüyor. Kaynak olmadan sahneler "boyanmış karton" gibi
 * düz çıkıyor ve kontrast ölçümü tutmuyor. */
export const KeyLight: React.FC<{
	x: number;
	y: number;
	r: number;
	cool?: boolean;
	/** Beyaz çekirdeğin yarıçapı; 0 ise kaynak gövdesi sahnede başka bir şeyle çiziliyor demektir. */
	core?: number;
	opacity?: number;
}> = ({x, y, r, cool = false, core = 0, opacity = 1}) => (
	<g style={{mixBlendMode: 'screen'}} opacity={opacity}>
		<circle cx={x} cy={y} r={r} fill={`url(#${cool ? 'keyHaloCool' : 'keyHaloWarm'})`} />
		{core > 0 && <circle cx={x} cy={y} r={core} fill={cool ? '#f7faff' : '#fff8e2'} />}
	</g>
);
