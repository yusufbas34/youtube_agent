import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, mulberry32} from '../helpers';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const AbstractSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	// Rehber: en koyu yüzey ~0,15 parlaklık, saf siyah yok; sıcak ve soğuk
	// kareyi paylaşıyor — üst lacivert, alt sıcak.
	const bg1: [number, number, number] = [26, 24, 52];
	const bg2: [number, number, number] = [72, 44, 40];
	const cx = W / 2;
	const cy = H / 2;
	const rings = Array.from({length: 26}, (_, i) => 520 - i * 20);
	const rot = frame * 0.5;
	const lines = Array.from({length: 40}, (_, i) => {
		const ang = ((i * 9 + rot) * Math.PI) / 180;
		const r2 = 560 + Math.sin(i + frame * 0.03) * 60;
		return {
			x1: cx + 280 * Math.cos(ang), y1: cy + 280 * Math.sin(ang),
			x2: cx + r2 * Math.cos(ang), y2: cy + r2 * Math.sin(ang),
		};
	});
	const particles = Array.from({length: 50}, () => ({x: rnd() * W, y: rnd() * H, r: 1 + rnd() * 2, phase: rnd() * 10}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="abstractBgW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor={`rgb(${bg1.join(',')})`} />
					<stop offset="100%" stopColor={`rgb(${bg2.join(',')})`} />
				</linearGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<rect width={W} height={H} fill="url(#abstractBgW)" />
			<PaintOverlay x={0} y={0} w={W} h={H} />
			{rings.map((r, i) => (
				<circle key={i} cx={cx} cy={cy} r={r} fill={lerpColor(bg2, accent, (1 - r / 520) * 0.55)} />
			))}
			{lines.map((l, i) => (
				<line key={i} x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} stroke={lerpColor(accent, bg1, 0.5)} strokeWidth={2} />
			))}
			{particles.map((p, i) => (
				<circle key={i} cx={p.x} cy={p.y + Math.sin(frame * 0.04 + p.phase) * 10} r={p.r} fill={lerpColor(accent, [255, 255, 255], 0.6)} />
			))}
			<KeyLight x={cx} y={cy} r={520} core={30} />
		</svg>
	);
};
