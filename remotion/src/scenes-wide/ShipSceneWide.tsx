import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, OUTLINE, creepTransform} from '../helpers';
import {Flag} from '../components/Flag';
import {Bird} from '../components/Bird';
import {ToonFilterDefs, PaintOverlay, CinematicGrade} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const ShipSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent}) => {
	const frame = useCurrentFrame();
	const sun = lerpColor(accent, [255, 225, 160], 0.5);
	const baseY = H * 0.5;
	const bob = Math.sin(frame * 0.1) * 9;
	const rows = [0, 1, 2, 3, 4];

	const wavePath = (y: number, phase: number) => {
		let d = `M 0 ${y}`;
		for (let x = 0; x <= W + 80; x += 80) {
			const yy = y + Math.sin(x * 0.015 + frame * 0.08 + phase) * 16;
			d += ` L ${x} ${yy}`;
		}
		d += ` L ${W} ${H} L 0 ${H} Z`;
		return d;
	};

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="shipSkyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#08102a" />
					<stop offset="50%" stopColor="#4a4a5a" />
					<stop offset="100%" stopColor="#96703c" />
				</linearGradient>
				<radialGradient id="shipGlowW">
					<stop offset="0%" stopColor={sun} stopOpacity="0.55" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.46} fill="url(#shipSkyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.46} />
			<rect y={H * 0.46} width={W} height={H * 0.54} fill="#050c16" />
			<circle cx={W * 0.5} cy={H * 0.42} r={280} fill="url(#shipGlowW)" />
			<rect x={W * 0.48} y={baseY - 4} width={W * 0.04} height={8} fill="#fff4dc" />
			<g filter="url(#dofBlurSoft)">
				<path d={wavePath(baseY, 0)} fill={lerpColor([5, 12, 22], [0, 0, 0], 0)} />
			</g>
			{rows.slice(1).map((row) => (
				<path key={row} d={wavePath(baseY + row * 70, row * 1.1)} fill={lerpColor([5, 12, 22], [0, 0, 0], row * 0.16)} />
			))}
			<g transform={`translate(0 ${bob})`}>
				<polygon points={`${W * 0.45 - 190},${baseY - 10} ${W * 0.45 + 190},${baseY - 10} ${W * 0.45 + 135},${baseY + 70} ${W * 0.45 - 135},${baseY + 70}`} fill="#04060a" stroke={OUTLINE} strokeWidth={7} />
				<line x1={W * 0.45} y1={baseY - 10} x2={W * 0.45} y2={baseY - 300} stroke="#04060a" strokeWidth={8} />
				<polygon points={`${W * 0.45},${baseY - 300} ${W * 0.45},${baseY - 70} ${W * 0.45 + 160},${baseY - 80}`} fill="#04060a" stroke={OUTLINE} strokeWidth={6} />
				<polygon points={`${W * 0.45},${baseY - 260} ${W * 0.45},${baseY - 70} ${W * 0.45 - 140},${baseY - 90}`} fill="#04060a" stroke={OUTLINE} strokeWidth={6} />
				<Flag x={W * 0.45} topY={baseY - 300} height={50} color={lerpColor(accent, [255, 255, 255], 0.25)} />
			</g>
			<g filter="url(#dofBlurSoft)">
				<Bird startX={-150} y={H * 0.1} scale={9} color="#0a0a0f" speed={1.3} />
				<Bird startX={-400} y={H * 0.16} scale={9} color="#0a0a0f" speed={1.1} />
			</g>
			</g>
				<CinematicGrade w={W} h={H} />
</svg>
	);
};
