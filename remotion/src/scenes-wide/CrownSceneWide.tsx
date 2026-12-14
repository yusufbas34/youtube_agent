import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, flicker, creepTransform} from '../helpers';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const CrownSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent}) => {
	const frame = useCurrentFrame();
	const cx = W / 2;
	const cy = H * 0.46;
	const gold = lerpColor(accent, [255, 230, 150], 0.5);
	const rot = frame * 0.3;
	const rays = Array.from({length: 16}, (_, i) => {
		const ang = ((i * (360 / 16) + rot) * Math.PI) / 180;
		return {
			x1: cx + 190 * Math.cos(ang), y1: cy + 190 * Math.sin(ang),
			x2: cx + 560 * Math.cos(ang), y2: cy + 560 * Math.sin(ang),
		};
	});
	const gems = [[cx - 200, cy - 10], [cx - 60, cy - 120], [cx + 60, cy - 120], [cx + 200, cy - 10]];

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="crownBgW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#322859" />
					<stop offset="50%" stopColor="#4c2a59" />
					<stop offset="100%" stopColor="#352852" />
				</linearGradient>
				<radialGradient id="crownGlowW">
					<stop offset="0%" stopColor={gold} stopOpacity="0.5" />
					<stop offset="100%" stopColor={gold} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H} fill="url(#crownBgW)" />
			<PaintOverlay x={0} y={0} w={W} h={H} />
			<circle cx={cx} cy={cy} r={460} fill="url(#crownGlowW)" />
			<g filter="url(#dofBlurSoft)">
				{rays.map((r, i) => (
					<line key={i} x1={r.x1} y1={r.y1} x2={r.x2} y2={r.y2} stroke={lerpColor(accent, [18, 8, 16], 0.75)} strokeWidth={3} />
				))}
			</g>
			<polygon points={`${cx - 200},${cy + 120} ${cx - 200},${cy - 10} ${cx - 120},${cy + 40} ${cx - 60},${cy - 120} ${cx},${cy + 10} ${cx + 60},${cy - 120} ${cx + 120},${cy + 40} ${cx + 200},${cy - 10} ${cx + 200},${cy + 120}`} fill={gold} stroke="#0b0a0c" strokeWidth={7} />
			<line x1={cx - 190} y1={cy + 20} x2={cx - 70} y2={cy - 90} stroke={lerpColor(accent, [255, 255, 255], 0.5)} strokeWidth={6} />
			<rect x={cx - 200} y={cy + 120} width={400} height={50} fill={gold} stroke="#0b0a0c" strokeWidth={6} />
			{gems.map(([px, py], i) => (
				<g key={i}>
					<circle cx={px} cy={py} r={16} fill={lerpColor(accent, [255, 80, 80], 0.5)} opacity={flicker(frame, i * 2, 0.85, 0.15)} stroke="#0b0a0c" strokeWidth={3} />
					<circle cx={px - 4} cy={py - 6} r={4} fill="#ffdcdc" />
				</g>
			))}
			<KeyLight x={cx} y={cy - 120} r={430} core={26} />
			</g>
</svg>
	);
};
