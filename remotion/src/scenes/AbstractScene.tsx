import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, mulberry32} from '../helpers';

const W = 1080;
const H = 1920;

export const AbstractScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const bg1: [number, number, number] = [10, 10, 20];
	const bg2: [number, number, number] = [30, 15, 10];
	const cx = W / 2;
	const cy = H * 0.38;
	const rings = Array.from({length: 24}, (_, i) => 560 - i * 24);
	const rot = frame * 0.5;
	const lines = Array.from({length: 36}, (_, i) => {
		const ang = ((i * 10 + rot) * Math.PI) / 180;
		const r2 = 520 + Math.sin(i + frame * 0.03) * 60;
		return {
			x1: cx + 300 * Math.cos(ang), y1: cy + 300 * Math.sin(ang),
			x2: cx + r2 * Math.cos(ang), y2: cy + r2 * Math.sin(ang),
		};
	});
	const particles = Array.from({length: 40}, () => ({x: rnd() * W, y: rnd() * H, r: 1 + rnd() * 2, phase: rnd() * 10}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="abstractBg" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor={`rgb(${bg1.join(',')})`} />
					<stop offset="100%" stopColor={`rgb(${bg2.join(',')})`} />
				</linearGradient>
			</defs>
			<rect width={W} height={H} fill="url(#abstractBg)" />
			{rings.map((r, i) => (
				<circle key={i} cx={cx} cy={cy} r={r} fill={lerpColor(bg2, accent, (1 - r / 560) * 0.55)} />
			))}
			{lines.map((l, i) => (
				<line key={i} x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} stroke={lerpColor(accent, bg1, 0.5)} strokeWidth={2} />
			))}
			{particles.map((p, i) => (
				<circle key={i} cx={p.x} cy={p.y + Math.sin(frame * 0.04 + p.phase) * 10} r={p.r}
					fill={lerpColor(accent, [255, 255, 255], 0.6)} />
			))}
		</svg>
	);
};
