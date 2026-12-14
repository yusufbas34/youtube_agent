import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, creepTransform} from '../helpers';
import {Bird} from '../components/Bird';
import {CharacterToon} from '../components/CharacterToon';
import {ToonFilterDefs, PaintOverlay, CinematicGrade} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const TempleSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent}) => {
	const frame = useCurrentFrame();
	const sun = lerpColor(accent, [255, 225, 170], 0.55);
	const baseY = H * 0.7;
	const silh = '#231610';
	const lit = lerpColor([35, 22, 16], [255, 210, 140], 0.25);
	const n = 11;
	const cols = Array.from({length: n}, (_, i) => ({
		x: W * 0.08 + i * ((W * 0.84) / (n - 1)),
		lit: i % 2 === 0,
	}));

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="templeSkyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#281e37" />
					<stop offset="45%" stopColor="#965f3c" />
					<stop offset="100%" stopColor="#e6aa64" />
				</linearGradient>
				<radialGradient id="templeGlowW">
					<stop offset="0%" stopColor={sun} stopOpacity="0.6" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.62} fill="url(#templeSkyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.62} />
			<rect y={H * 0.5} width={W} height={H * 0.5} fill="#140f0a" />
			<circle cx={W * 0.5} cy={H * 0.6} r={280} fill="url(#templeGlowW)" />
			<rect x={W * 0.04} y={baseY} width={W * 0.92} height={36} fill={silh} stroke="#120f0e" strokeWidth={6} />
			{cols.map((c, i) => {
				const far = i < 2 || i > n - 3;
				return (
					<g key={i} filter={far ? 'url(#dofBlurSoft)' : undefined}>
						<rect x={c.x - 20} y={baseY - 260} width={40} height={260} fill={c.lit ? lit : silh} stroke="#120f0e" strokeWidth={4} />
						<ellipse cx={c.x} cy={baseY - 260} rx={26} ry={19} fill={c.lit ? lit : silh} stroke="#120f0e" strokeWidth={4} />
					</g>
				);
			})}
			<polygon points={`${W * 0.02},${baseY - 260} ${W * 0.98},${baseY - 260} ${W},${baseY - 300} 0,${baseY - 300}`} fill={silh} stroke="#120f0e" strokeWidth={6} />
			<g filter="url(#dofBlurSoft)">
				<Bird startX={-200} y={H * 0.15} scale={9} color="#3c2818" speed={1.2} />
				<Bird startX={-500} y={H * 0.22} scale={9} color="#3c2818" speed={0.9} />
			</g>
			<CharacterToon x={W * 0.2} baseY={baseY + 30} height={100} cloth="#a03732" phase={1} walking mood="neutral" />
			<CharacterToon x={W * 0.82} baseY={baseY + 30} height={100} cloth="#3c557d" phase={3} walking mood="neutral" />
			</g>
				<CinematicGrade w={W} h={H} />
</svg>
	);
};
