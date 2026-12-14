import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, flicker, mulberry32, creepTransform} from '../helpers';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const ScrollSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const parchment = lerpColor([225, 205, 160], accent, 0.08);
	const cx = W * 0.45;
	const cy = H * 0.52;
	const seal = lerpColor(accent, [180, 30, 30], 0.55);
	const candleX = W * 0.85;
	const candleY = H * 0.3;
	const flameScale = flicker(frame, 0, 1, 0.18);
	const motes = Array.from({length: 14}, () => ({x: candleX + (rnd() - 0.5) * 160, y: candleY - rnd() * 240, phase: rnd() * 10}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="scrollBgW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#3f2f4e" />
					<stop offset="100%" stopColor="#7c5c40" />
				</linearGradient>
				<radialGradient id="candleGlowW">
					<stop offset="0%" stopColor={lerpColor(accent, [255, 200, 120], 0.6)} stopOpacity="0.55" />
					<stop offset="100%" stopColor={lerpColor(accent, [255, 200, 120], 0.6)} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H} fill="url(#scrollBgW)" />
			<PaintOverlay x={0} y={0} w={W} h={H} />
			<circle cx={candleX} cy={candleY} r={300} fill="url(#candleGlowW)" />
			<rect x={cx - 340} y={cy - 200} width={680} height={400} rx={24} fill={parchment} stroke="#0b0a0c" strokeWidth={6} />
			{[0, 1, 2, 3, 4, 5].map((i) => (
				<line key={i} x1={cx - 280} y1={cy - 150 + i * 50} x2={cx + 280} y2={cy - 150 + i * 50} stroke={lerpColor([225, 205, 160], [60, 48, 72], 0.3)} strokeWidth={3} />
			))}
			<circle cx={cx + 160} cy={cy + 100} r={40} fill={seal} stroke="#0b0a0c" strokeWidth={4} />
			<circle cx={cx + 160} cy={cy + 100} r={22} fill="#801c1c" opacity={0.5} />
			<rect x={candleX - 14} y={candleY} width={28} height={80} fill="#ebe1c8" stroke="#0b0a0c" strokeWidth={4} />
			{motes.map((m, i) => (
				<circle key={i} cx={m.x} cy={m.y} r={2} fill="#ffdca0" opacity={flicker(frame, m.phase, 0.3, 0.3)} />
			))}
			<polygon points={`${candleX - 5},${candleY - 22} ${candleX + 5},${candleY - 22} ${candleX},${candleY - 22 - 24 * flameScale}`} fill="#fff06c" />
			<KeyLight x={candleX} y={candleY - 30} r={400} core={12} />
			</g>
</svg>
	);
};
