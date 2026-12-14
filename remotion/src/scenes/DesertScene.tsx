import React from 'react';
import {lerpColor, mulberry32} from '../helpers';
import {Camel} from '../components/Camel';

const W = 1080;
const H = 1920;

export const DesertScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const rnd = mulberry32(seed);
	const sun = lerpColor(accent, [255, 245, 210], 0.6);
	const baseY = H * 0.6;
	const dunes = Array.from({length: 5}, (_, row) => ({
		y: baseY + row * 90,
		shade: lerpColor([160, 100, 60], [40, 22, 14], row * 0.22),
	}));
	const camels = [W * 0.3, W * 0.45, W * 0.6, W * 0.73];

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="desertSky" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#ffc878" />
					<stop offset="45%" stopColor="#ff965a" />
					<stop offset="100%" stopColor="#78462d" />
				</linearGradient>
				<linearGradient id="desertGround" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#be7846" />
					<stop offset="100%" stopColor="#3c2316" />
				</linearGradient>
				<radialGradient id="desertGlow">
					<stop offset="0%" stopColor={sun} stopOpacity="0.65" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H * 0.55} fill="url(#desertSky)" />
			<circle cx={W * 0.5} cy={H * 0.38} r={260} fill="url(#desertGlow)" />
			<circle cx={W * 0.5} cy={H * 0.38} r={90} fill={sun} />
			<rect y={baseY} width={W} height={H - baseY} fill="url(#desertGround)" />
			{dunes.map((d, i) => (
				<polygon key={i}
					points={`0,${d.y + 30} ${W * 0.3},${d.y} ${W * 0.7},${d.y + 40} ${W},${d.y + 10} ${W},${H} 0,${H}`}
					fill={d.shade} />
			))}
			{camels.map((x, i) => (
				<Camel key={i} x={x} baseY={baseY + 40 + i * 4} scale={110 - i * 6} color="#1e120e" phase={rnd() * 10} />
			))}
		</svg>
	);
};
