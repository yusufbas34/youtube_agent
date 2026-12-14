import React from 'react';
import {lerpColor} from '../helpers';
import {Bird} from '../components/Bird';
import {Character} from '../components/Character';

const W = 1080;
const H = 1920;

export const TempleScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent}) => {
	const sun = lerpColor(accent, [255, 225, 170], 0.55);
	const baseY = H * 0.66;
	const silh = '#231610';
	const lit = lerpColor([35, 22, 16], [255, 210, 140], 0.25);
	const n = 7;
	const cols = Array.from({length: n}, (_, i) => ({
		x: W * 0.14 + i * ((W * 0.72) / (n - 1)),
		lit: i % 2 === 0,
	}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="templeSky" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#281e37" />
					<stop offset="50%" stopColor="#965f3c" />
					<stop offset="100%" stopColor="#e6aa64" />
				</linearGradient>
				<radialGradient id="templeGlow">
					<stop offset="0%" stopColor={sun} stopOpacity="0.6" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H * 0.58} fill="url(#templeSky)" />
			<rect y={H * 0.5} width={W} height={H * 0.5} fill="#140f0a" />
			<circle cx={W * 0.5} cy={H * 0.56} r={260} fill="url(#templeGlow)" />
			<rect x={W * 0.1} y={baseY} width={W * 0.8} height={36} fill={silh} stroke="#120f0e" strokeWidth={6} />
			{cols.map((c, i) => (
				<g key={i}>
					<rect x={c.x - 20} y={baseY - 280} width={40} height={280}
						fill={c.lit ? lit : silh} stroke="#120f0e" strokeWidth={4} />
					<ellipse cx={c.x} cy={baseY - 280} rx={26} ry={20}
						fill={c.lit ? lit : silh} stroke="#120f0e" strokeWidth={4} />
				</g>
			))}
			<polygon points={`${W * 0.08},${baseY - 280} ${W * 0.92},${baseY - 280} ${W * 0.96},${baseY - 320} ${W * 0.04},${baseY - 320}`}
				fill={silh} stroke="#120f0e" strokeWidth={6} />
			<Bird startX={-200} y={H * 0.15} scale={9} color="#3c2818" speed={1.2} />
			<Bird startX={-500} y={H * 0.22} scale={9} color="#3c2818" speed={0.9} />
			<Character x={W * 0.28} baseY={baseY + 30} height={100} cloth="#a03732" phase={1} walking />
			<Character x={W * 0.74} baseY={baseY + 34} height={95} cloth="#3c557d" phase={3} walking />
		</svg>
	);
};
