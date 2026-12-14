import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, creepTransform} from '../helpers';
import {Bird} from '../components/Bird';
import {CharacterToon} from '../components/CharacterToon';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const TempleSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent}) => {
	const frame = useCurrentFrame();
	const sun = lerpColor(accent, [255, 225, 170], 0.55);
	const baseY = H * 0.7;
	const silh = '#433159';
	const lit = lerpColor([62, 50, 84], [255, 216, 150], 0.3);
	const n = 11;
	const cols = Array.from({length: n}, (_, i) => ({
		x: W * 0.08 + i * ((W * 0.84) / (n - 1)),
		lit: i % 2 === 0,
	}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="templeSkyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#3a2b4f" />
					<stop offset="45%" stopColor="#b67449" />
					<stop offset="100%" stopColor="#ffcc78" />
				</linearGradient>
				<radialGradient id="templeGlowW">
					<stop offset="0%" stopColor={sun} stopOpacity="0.6" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.62} fill="url(#templeSkyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.62} />
			<rect y={H * 0.5} width={W} height={H * 0.5} fill="#352a52" />
			<circle cx={W * 0.5} cy={H * 0.6} r={280} fill="url(#templeGlowW)" />
			<rect x={W * 0.04} y={baseY} width={W * 0.92} height={36} fill={silh} stroke="#0b0a0c" strokeWidth={6} />
			{cols.map((c, i) => {
				const far = i < 2 || i > n - 3;
				return (
					<g key={i} filter={far ? 'url(#dofBlurSoft)' : undefined}>
						<rect x={c.x - 20} y={baseY - 260} width={40} height={260} fill={c.lit ? lit : silh} stroke="#0b0a0c" strokeWidth={4} />
						<ellipse cx={c.x} cy={baseY - 260} rx={26} ry={19} fill={c.lit ? lit : silh} stroke="#0b0a0c" strokeWidth={4} />
					</g>
				);
			})}
			<polygon points={`${W * 0.02},${baseY - 260} ${W * 0.98},${baseY - 260} ${W},${baseY - 300} 0,${baseY - 300}`} fill={silh} stroke="#0b0a0c" strokeWidth={6} />
			<g filter="url(#dofBlurSoft)">
				<Bird startX={-200} y={H * 0.15} scale={9} color="#5f4331" speed={1.2} />
				<Bird startX={-500} y={H * 0.22} scale={9} color="#5f4331" speed={0.9} />
			</g>
			<CharacterToon x={W * 0.2} baseY={baseY + 30} height={100} cloth="#cc4740" phase={1} walking mood="neutral" />
			<CharacterToon x={W * 0.82} baseY={baseY + 30} height={100} cloth="#4d6c9e" phase={3} walking mood="neutral" />
			<KeyLight x={W * 0.5} y={H * 0.62} r={450} core={34} />
			</g>
</svg>
	);
};
