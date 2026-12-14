import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, flicker, mulberry32} from '../helpers';

const W = 1080;
const H = 1920;

export const ScrollScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const parchment = lerpColor([225, 205, 160], accent, 0.08);
	const cx = W * 0.5;
	const cy = H * 0.52;
	const seal = lerpColor(accent, [180, 30, 30], 0.55);
	const candleX = W * 0.8;
	const candleY = H * 0.34;
	const flameScale = flicker(frame, 0, 1, 0.18);
	const motes = Array.from({length: 14}, () => ({x: candleX + (rnd() - 0.5) * 160, y: candleY - rnd() * 260, phase: rnd() * 10}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="scrollBg" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#1e1409" />
					<stop offset="100%" stopColor="#412a18" />
				</linearGradient>
				<radialGradient id="candleGlow">
					<stop offset="0%" stopColor={lerpColor(accent, [255, 200, 120], 0.6)} stopOpacity="0.55" />
					<stop offset="100%" stopColor={lerpColor(accent, [255, 200, 120], 0.6)} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H} fill="url(#scrollBg)" />
			<circle cx={candleX} cy={candleY} r={300} fill="url(#candleGlow)" />
			<rect x={cx - 320} y={cy - 220} width={640} height={440} rx={24} fill={parchment} stroke="#120f0e" strokeWidth={6} />
			{[0, 1, 2, 3, 4, 5].map((i) => (
				<line key={i} x1={cx - 260} y1={cy - 170 + i * 55} x2={cx + 260} y2={cy - 170 + i * 55}
					stroke={lerpColor([225, 205, 160], [0, 0, 0], 0.12)} strokeWidth={3} />
			))}
			<ellipse cx={cx - 300} cy={cy} rx={40} ry={230} fill={lerpColor([225, 205, 160], [0, 0, 0], 0.25)} />
			<ellipse cx={cx + 300} cy={cy} rx={40} ry={230} fill={lerpColor([225, 205, 160], [0, 0, 0], 0.25)} />
			<circle cx={cx + 190} cy={cy + 160} r={40} fill={seal} stroke="#120f0e" strokeWidth={4} />
			<circle cx={cx + 190} cy={cy + 160} r={22} fill="#5a1414" opacity={0.5} />
			<line x1={cx - 260} y1={cy + 260} x2={cx - 170} y2={cy + 100} stroke="#140f0a" strokeWidth={6} />
			<polygon points={`${cx - 170},${cy + 100} ${cx - 158},${cy + 110} ${cx - 182},${cy + 118}`} fill="#e6e6dc" />
			<rect x={candleX - 14} y={candleY} width={28} height={90} fill="#ebe1c8" stroke="#120f0e" strokeWidth={4} />
			{motes.map((m, i) => (
				<circle key={i} cx={m.x} cy={m.y} r={2} fill="#ffdca0" opacity={flicker(frame, m.phase, 0.3, 0.3)} />
			))}
			<polygon
				points={`${candleX - 5},${candleY - 22} ${candleX + 5},${candleY - 22} ${candleX},${candleY - 22 - 24 * flameScale}`}
				fill="#ffc85a"
			/>
		</svg>
	);
};
