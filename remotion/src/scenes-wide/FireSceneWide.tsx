import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, flicker, mulberry32, creepTransform} from '../helpers';
import {CharacterToon} from '../components/CharacterToon';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const FireSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const fire = lerpColor(accent, [255, 120, 30], 0.65);
	const baseY = H * 0.6;
	const buildings: [number, number, number][] = [
		[0.08, 0.14, 0.2], [0.25, 0.1, 0.14], [0.4, 0.16, 0.26], [0.55, 0.1, 0.16],
		[0.7, 0.14, 0.22], [0.85, 0.09, 0.14], [0.97, 0.08, 0.1],
	];
	const flames = Array.from({length: 24}, () => ({
		x: W * 0.1 + rnd() * W * 0.8, h: 30 + rnd() * 55, phase: rnd() * 10, tint: rnd(),
	}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="fireSkyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#2a224d" />
					<stop offset="55%" stopColor="#7c3020" />
					<stop offset="100%" stopColor="#352655" />
				</linearGradient>
				<radialGradient id="fireGlowWa">
					<stop offset="0%" stopColor={fire} stopOpacity="0.6" />
					<stop offset="100%" stopColor={fire} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.58} fill="url(#fireSkyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.58} />
			<rect y={H * 0.5} width={W} height={H * 0.5} fill="#2a2450" />
			<circle cx={W * 0.22} cy={H * 0.6} r={260 * flicker(frame, 1, 1, 0.08)} fill="url(#fireGlowWa)" />
			<circle cx={W * 0.55} cy={H * 0.64} r={220 * flicker(frame, 5, 1, 0.08)} fill="url(#fireGlowWa)" />
			<circle cx={W * 0.82} cy={H * 0.6} r={200 * flicker(frame, 8, 1, 0.08)} fill="url(#fireGlowWa)" />
			<g filter="url(#dofBlur)">
				{[0, 1, 2, 3, 4].map((i) => {
					const cx = W * 0.5 + (i - 2) * 100;
					return Array.from({length: 5}, (_, j) => {
						const t = (frame * 0.4 + j * 40) % 200;
						const y = H * 0.45 - t;
						const r = 60 + t * 0.4;
						const op = Math.max(0, 0.35 - (t / 200) * 0.35);
						return <circle key={`${i}-${j}`} cx={cx} cy={y} r={r} fill="#545073" opacity={op} />;
					});
				})}
			</g>
			{buildings.map(([cx, w, h], i) => {
				const far = i <= 1 || i >= buildings.length - 2;
				return (
					<rect key={i} x={W * cx - (W * w) / 2} y={baseY - H * h} width={W * w} height={H * h + 30} fill="#302754" stroke="#0b0a0c" strokeWidth={6}
						filter={far ? 'url(#dofBlurSoft)' : undefined} />
				);
			})}
			{flames.map((f, i) => {
				const flick = flicker(frame, f.phase, 0.8, 0.4);
				return (
					<polygon key={i} points={`${f.x - 10},${baseY + 20} ${f.x + 10},${baseY + 20} ${f.x},${baseY + 20 - f.h * flick}`} fill={lerpColor(accent, [255, 220, 120], f.tint * 0.4)} />
				);
			})}
			<rect y={baseY + 20} width={W} height={H - baseY - 20} fill="#302754" />
			<PaintOverlay x={0} y={baseY + 20} w={W} h={H - baseY - 20} />
			{[W * 0.15, W * 0.4, W * 0.65, W * 0.88].map((x, i) => (
				<CharacterToon key={i} x={x} baseY={baseY + 28} height={90} cloth={['#824f48', '#5f5882', '#97784c'][i % 3]} phase={i * 2} walking mood="surprised" />
			))}
			<KeyLight x={W * 0.22} y={H * 0.6} r={330 * flicker(frame, 1, 1, 0.08)} core={18} />
			<KeyLight x={W * 0.55} y={H * 0.64} r={290 * flicker(frame, 5, 1, 0.08)} core={15} />
			<KeyLight x={W * 0.82} y={H * 0.6} r={270 * flicker(frame, 8, 1, 0.08)} core={14} />
			</g>
</svg>
	);
};
