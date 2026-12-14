import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, OUTLINE} from '../helpers';
import {Flag} from '../components/Flag';
import {Bird} from '../components/Bird';

const W = 1080;
const H = 1920;

export const ShipScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent}) => {
	const frame = useCurrentFrame();
	const sun = lerpColor(accent, [255, 225, 160], 0.5);
	const baseY = H * 0.56;
	const bob = Math.sin(frame * 0.1) * 10;
	const rows = [0, 1, 2, 3, 4];

	const wavePath = (y: number, phase: number) => {
		let d = `M 0 ${y}`;
		for (let x = 0; x <= W + 60; x += 60) {
			const yy = y + Math.sin(x * 0.02 + frame * 0.08 + phase) * 16;
			d += ` L ${x} ${yy}`;
		}
		d += ` L ${W} ${H} L 0 ${H} Z`;
		return d;
	};

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="shipSky" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#08102a" />
					<stop offset="55%" stopColor="#4a4a5a" />
					<stop offset="100%" stopColor="#96703c" />
				</linearGradient>
				<radialGradient id="shipGlow">
					<stop offset="0%" stopColor={sun} stopOpacity="0.55" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H * 0.5} fill="url(#shipSky)" />
			<rect y={H * 0.5} width={W} height={H * 0.5} fill="#050c16" />
			<circle cx={W * 0.5} cy={H * 0.46} r={300} fill="url(#shipGlow)" />
			<rect x={W * 0.45} y={baseY - 4} width={W * 0.1} height={10} fill="#fff4dc" />
			{rows.map((row) => (
				<path key={row} d={wavePath(baseY + row * 62, row * 1.1)}
					fill={lerpColor([5, 12, 22], [0, 0, 0], row * 0.16)} />
			))}
			<g transform={`translate(0 ${bob})`}>
				<polygon points={`${W * 0.5 - 170},${baseY - 10} ${W * 0.5 + 170},${baseY - 10} ${W * 0.5 + 120},${baseY + 60} ${W * 0.5 - 120},${baseY + 60}`}
					fill="#04060a" stroke={OUTLINE} strokeWidth={7} />
				<line x1={W * 0.5} y1={baseY - 10} x2={W * 0.5} y2={baseY - 310} stroke="#04060a" strokeWidth={8} />
				<polygon points={`${W * 0.5},${baseY - 310} ${W * 0.5},${baseY - 70} ${W * 0.5 + 150},${baseY - 80}`}
					fill="#04060a" stroke={OUTLINE} strokeWidth={6} />
				<polygon points={`${W * 0.5},${baseY - 270} ${W * 0.5},${baseY - 70} ${W * 0.5 - 130},${baseY - 90}`}
					fill="#04060a" stroke={OUTLINE} strokeWidth={6} />
				<Flag x={W * 0.5} topY={baseY - 310} height={50} color={lerpColor(accent, [255, 255, 255], 0.25)} />
			</g>
			<Bird startX={-150} y={H * 0.12} scale={9} color="#0a0a0f" speed={1.3} />
			<Bird startX={-400} y={H * 0.18} scale={9} color="#0a0a0f" speed={1.1} />
		</svg>
	);
};
