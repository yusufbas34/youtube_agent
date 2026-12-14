import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, mulberry32, creepTransform} from '../helpers';
import {Camel} from '../components/Camel';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const DesertSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const sun = lerpColor(accent, [255, 245, 210], 0.6);
	const baseY = H * 0.56;
	const dunes = Array.from({length: 5}, (_, row) => ({
		y: baseY + row * 80,
		shade: lerpColor([176, 116, 74], [84, 64, 96], row * 0.22),
	}));
	const camels = [W * 0.2, W * 0.35, W * 0.5, W * 0.63, W * 0.78];

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="desertSkyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#4c84ca" />
					<stop offset="42%" stopColor="#f0b997" />
					<stop offset="72%" stopColor="#ffb46c" />
					<stop offset="100%" stopColor="#a15e3c" />
				</linearGradient>
				<linearGradient id="desertGroundW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#e49054" />
					<stop offset="100%" stopColor="#77543c" />
				</linearGradient>
				<radialGradient id="desertGlowW">
					<stop offset="0%" stopColor={sun} stopOpacity="0.65" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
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
					<Camel x={x} baseY={baseY + 35 + i * 3} scale={100 - i * 4} color="#3c2d58" phase={rnd() * 10} />
				</g>
			))}
			<KeyLight x={W * 0.5} y={H * 0.34} r={440} core={52} />
			</g>
</svg>
	);
};
