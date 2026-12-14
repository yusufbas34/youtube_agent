import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, OUTLINE, creepTransform} from '../helpers';
import {Flag} from '../components/Flag';
import {Bird} from '../components/Bird';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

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
					<stop offset="0%" stopColor="#233c76" />
					<stop offset="50%" stopColor="#626278" />
					<stop offset="100%" stopColor="#b48648" />
				</linearGradient>
				<radialGradient id="shipGlowW">
					<stop offset="0%" stopColor={sun} stopOpacity="0.55" />
					<stop offset="100%" stopColor={sun} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.46} fill="url(#shipSkyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.46} />
			<rect y={H * 0.46} width={W} height={H * 0.54} fill="#1f406a" />
			<circle cx={W * 0.5} cy={H * 0.42} r={280} fill="url(#shipGlowW)" />
			<rect x={W * 0.48} y={baseY - 4} width={W * 0.04} height={8} fill="#fff4dc" />
			<g filter="url(#dofBlurSoft)">
				<path d={wavePath(baseY, 0)} fill={lerpColor([30, 56, 92], [86, 120, 158], 0.35)} />
			</g>
			{rows.slice(1).map((row) => (
				<path key={row} d={wavePath(baseY + row * 70, row * 1.1)} fill={lerpColor([34, 62, 100], [20, 38, 66], row * 0.2)} />
			))}
			<g transform={`translate(0 ${bob})`}>
				<polygon points={`${W * 0.45 - 190},${baseY - 10} ${W * 0.45 + 190},${baseY - 10} ${W * 0.45 + 135},${baseY + 70} ${W * 0.45 - 135},${baseY + 70}`} fill="#28305c" stroke={OUTLINE} strokeWidth={7} />
				<line x1={W * 0.45} y1={baseY - 10} x2={W * 0.45} y2={baseY - 300} stroke="#28305c" strokeWidth={8} />
				<polygon points={`${W * 0.45},${baseY - 300} ${W * 0.45},${baseY - 70} ${W * 0.45 + 160},${baseY - 80}`} fill="#28305c" stroke={OUTLINE} strokeWidth={6} />
				<polygon points={`${W * 0.45},${baseY - 260} ${W * 0.45},${baseY - 70} ${W * 0.45 - 140},${baseY - 90}`} fill="#28305c" stroke={OUTLINE} strokeWidth={6} />
				<Flag x={W * 0.45} topY={baseY - 300} height={50} color={lerpColor(accent, [255, 255, 255], 0.25)} />
			</g>
			<g filter="url(#dofBlurSoft)">
				<Bird startX={-150} y={H * 0.1} scale={9} color="#2a2a41" speed={1.3} />
				<Bird startX={-400} y={H * 0.16} scale={9} color="#2a2a41" speed={1.1} />
			</g>
			<KeyLight x={W * 0.5} y={H * 0.42} r={420} core={44} />
			</g>
</svg>
	);
};
