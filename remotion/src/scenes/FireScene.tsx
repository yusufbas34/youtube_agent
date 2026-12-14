import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, flicker, mulberry32} from '../helpers';
import {Character} from '../components/Character';

const W = 1080;
const H = 1920;

export const FireScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const fire = lerpColor(accent, [255, 120, 30], 0.65);
	const baseY = H * 0.64;
	const buildings: [number, number, number][] = [
		[0.12, 0.18, 0.22], [0.35, 0.14, 0.14], [0.55, 0.2, 0.26], [0.78, 0.15, 0.17], [0.95, 0.12, 0.12],
	];
	const flames = Array.from({length: 18}, () => ({
		x: W * 0.15 + rnd() * W * 0.7,
		h: 30 + rnd() * 60,
		phase: rnd() * 10,
		tint: rnd(),
	}));
	const smokeCols = Array.from({length: 4}, (_, i) => i);

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="fireSky" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#0f080a" />
					<stop offset="60%" stopColor="#3c140c" />
					<stop offset="100%" stopColor="#0f0604" />
				</linearGradient>
				<radialGradient id="fireGlowA">
					<stop offset="0%" stopColor={fire} stopOpacity="0.6" />
					<stop offset="100%" stopColor={fire} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H * 0.62} fill="url(#fireSky)" />
			<rect y={H * 0.55} width={W} height={H * 0.45} fill="#080404" />
			<circle cx={W * 0.3} cy={H * 0.64} r={260 * flicker(frame, 1, 1, 0.08)} fill="url(#fireGlowA)" />
			<circle cx={W * 0.7} cy={H * 0.68} r={220 * flicker(frame, 5, 1, 0.08)} fill="url(#fireGlowA)" />
			{smokeCols.map((i) => {
				const cx = W * 0.5 + (i - 1.5) * 60;
				return Array.from({length: 5}, (_, j) => {
					const t = (frame * 0.4 + j * 40) % 200;
					const y = H * 0.5 - t;
					const r = 60 + t * 0.4;
					const op = Math.max(0, 0.35 - t / 200 * 0.35);
					return <circle key={`${i}-${j}`} cx={cx} cy={y} r={r} fill="#2c2828" opacity={op} />;
				});
			})}
			{buildings.map(([cx, w, h], i) => (
				<rect key={i} x={W * cx - (W * w) / 2} y={baseY - H * h} width={W * w} height={H * h + 30}
					fill="#0a0606" stroke="#120f0e" strokeWidth={6} />
			))}
			{flames.map((f, i) => {
				const flick = flicker(frame, f.phase, 0.8, 0.4);
				return (
					<polygon key={i}
						points={`${f.x - 10},${baseY + 20} ${f.x + 10},${baseY + 20} ${f.x},${baseY + 20 - f.h * flick}`}
						fill={lerpColor(accent, [255, 220, 120], f.tint * 0.4)}
					/>
				);
			})}
			<rect y={baseY + 20} width={W} height={H - baseY - 20} fill="#0a0606" />
			{[W * 0.22, W * 0.5, W * 0.82].map((x, i) => (
				<Character key={i} x={x} baseY={baseY + 30} height={90} cloth={['#5a3732', '#464160', '#785f3c'][i]} phase={i * 2} walking />
			))}
		</svg>
	);
};
