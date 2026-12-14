import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, mulberry32, creepTransform} from '../helpers';
import {Camel} from '../components/Camel';
import {ToonFilterDefs, PaintOverlay, CinematicGrade} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const DesertSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const sun = lerpColor(accent, [255, 245, 210], 0.6);
	const baseY = H * 0.56;
	const dunes = Array.from({length: 5}, (_, row) => ({
		y: baseY + row * 80,
		shade: lerpColor([160, 100, 60], [40, 22, 14], row * 0.22),
	}));
	const camels = [W * 0.2, W * 0.35, W * 0.5, W * 0.63, W * 0.78];

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="desertSkyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#ffc878" />
					<stop offset="40%" stopColor="#ff965a" />
					<stop offset="100%" stopColor="#78462d" />
				</linearGradient>
				<linearGradient id="desertGroundW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#be7846" />
					<stop offset="100%" stopColor="#3c2316" />
				</linearGradient>
				<radialGradient id="desertGlowW">
					<stop offset="0%" stopColor={sun} stopOpacity="0.65" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.52} fill="url(#desertSkyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.52} />
			<circle cx={W * 0.5} cy={H * 0.34} r={280} fill="url(#desertGlowW)" />
			<circle cx={W * 0.5} cy={H * 0.34} r={85} fill={sun} />
			<rect y={baseY} width={W} height={H - baseY} fill="url(#desertGroundW)" />
			{dunes.map((d, i) => (
				<polygon key={i} points={`0,${d.y + 25} ${W * 0.3},${d.y} ${W * 0.7},${d.y + 35} ${W},${d.y + 8} ${W},${H} 0,${H}`} fill={d.shade}
					filter={i === 0 ? 'url(#dofBlurSoft)' : undefined} />
			))}
			{camels.map((x, i) => (
				<g key={i} filter={i === 0 ? 'url(#dofBlurSoft)' : undefined}>
					<Camel x={x} baseY={baseY + 35 + i * 3} scale={100 - i * 4} color="#1e120e" phase={rnd() * 10} />
				</g>
			))}
			</g>
				<CinematicGrade w={W} h={H} />
</svg>
	);
};
