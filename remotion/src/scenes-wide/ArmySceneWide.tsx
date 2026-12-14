import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, mulberry32, flicker, creepTransform} from '../helpers';
import {Flag} from '../components/Flag';
import {CharacterToon} from '../components/CharacterToon';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const ArmySceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const baseY = H * 0.72;
	const cloths = ['#b93531', '#505f86', '#967e4c', '#6a775c', '#834e76'];
	const n = 30;
	const soldiers = Array.from({length: n}, (_, i) => ({
		x: (W * (i / (n - 1))) + (rnd() - 0.5) * 20,
		scale: 0.75 + rnd() * 0.3,
		cloth: cloths[i % cloths.length],
		phase: rnd() * 10,
	}));
	const dust = Array.from({length: 14}, () => ({x: rnd() * W, y: baseY - rnd() * 60, r: 70 + rnd() * 90, phase: rnd() * 10}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="armySkyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#3b2a55" />
					<stop offset="45%" stopColor="#773b1a" />
					<stop offset="100%" stopColor="#302754" />
				</linearGradient>
				<radialGradient id="armyGlowW">
					<stop offset="0%" stopColor={lerpColor(accent, [255, 210, 140], 0.4)} stopOpacity="0.5" />
					<stop offset="100%" stopColor={lerpColor(accent, [255, 210, 140], 0.4)} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.5} fill="url(#armySkyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.5} />
			<rect y={H * 0.45} width={W} height={H * 0.55} fill="#302754" />
			<circle cx={W * 0.82} cy={H * 0.14} r={300} fill="url(#armyGlowW)" />
			<g filter="url(#dofBlurSoft)">
				{dust.map((d, i) => (
					<ellipse key={i} cx={d.x + Math.sin(frame * 0.05 + i) * 20} cy={d.y} rx={d.r} ry={d.r * 0.28} fill="#c09a73" opacity={flicker(frame, d.phase, 0.12, 0.08)} />
				))}
			</g>
			{soldiers.map((s, i) => (
				<g key={i} filter={s.scale < 0.85 ? 'url(#dofBlurSoft)' : undefined}>
					<CharacterToon x={s.x} baseY={baseY} height={170 * s.scale} cloth={s.cloth} phase={s.phase} withSpear walking mood="determined" />
				</g>
			))}
			<Flag x={soldiers[Math.floor(n / 2)].x + 20} topY={baseY - 270} height={55} color={lerpColor(accent, [255, 230, 200], 0.3)} />
			<rect y={baseY + 14} width={W} height={H - baseY - 14} fill="#2a2450" />
			<PaintOverlay x={0} y={baseY + 14} w={W} h={H - baseY - 14} />
			<KeyLight x={W * 0.82} y={H * 0.14} r={430} core={46} />
			</g>
</svg>
	);
};
