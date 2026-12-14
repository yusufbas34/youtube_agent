import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, mulberry32, flicker} from '../helpers';
import {Flag} from '../components/Flag';
import {Character} from '../components/Character';

const W = 1080;
const H = 1920;

export const ArmyScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const baseY = H * 0.74;
	const cloths = ['#822523', '#3c4664', '#78643c', '#505a46', '#643c5a'];
	const soldiers = Array.from({length: 22}, (_, i) => ({
		x: (W * (i / 21)) + (rnd() - 0.5) * 32,
		scale: 0.85 + rnd() * 0.3,
		cloth: cloths[i % cloths.length],
		phase: rnd() * 10,
	}));
	const dust = Array.from({length: 10}, () => ({x: rnd() * W, y: baseY - rnd() * 60, r: 60 + rnd() * 80, phase: rnd() * 10}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="armySky" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#1e0e0a" />
					<stop offset="50%" stopColor="#5a2d14" />
					<stop offset="100%" stopColor="#0a0606" />
				</linearGradient>
				<radialGradient id="armyGlow">
					<stop offset="0%" stopColor={lerpColor(accent, [255, 210, 140], 0.4)} stopOpacity="0.5" />
					<stop offset="100%" stopColor={lerpColor(accent, [255, 210, 140], 0.4)} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H * 0.55} fill="url(#armySky)" />
			<rect y={H * 0.5} width={W} height={H * 0.5} fill="#0a0606" />
			<circle cx={W * 0.78} cy={H * 0.16} r={260} fill="url(#armyGlow)" />
			{dust.map((d, i) => (
				<ellipse key={i} cx={d.x + Math.sin(frame * 0.05 + i) * 20} cy={d.y} rx={d.r} ry={d.r * 0.3}
					fill="#a08060" opacity={flicker(frame, d.phase, 0.12, 0.08)} />
			))}
			{soldiers.map((s, i) => (
				<Character key={i} x={s.x} baseY={baseY} height={190 * s.scale} cloth={s.cloth} phase={s.phase} withSpear walking />
			))}
			<Flag x={soldiers[11].x + 20} topY={baseY - 300} height={60} color={lerpColor(accent, [255, 230, 200], 0.3)} />
			<rect y={baseY + 14} width={W} height={H - baseY - 14} fill="#060404" />
		</svg>
	);
};
