import React from 'react';
import {useCurrentFrame} from 'remotion';
import {lerpColor, flicker} from '../helpers';

const W = 1080;
const H = 1920;

export const CrownScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent}) => {
	const frame = useCurrentFrame();
	const cx = W / 2;
	const cy = H * 0.42;
	const gold = lerpColor(accent, [255, 230, 150], 0.5);
	const rot = frame * 0.3;
	const rays = Array.from({length: 14}, (_, i) => {
		const ang = ((i * (360 / 14) + rot) * Math.PI) / 180;
		return {
			x1: cx + 180 * Math.cos(ang), y1: cy + 180 * Math.sin(ang),
			x2: cx + 520 * Math.cos(ang), y2: cy + 520 * Math.sin(ang),
		};
	});
	const gems = [
		[cx - 200, cy - 10], [cx - 60, cy - 120], [cx + 60, cy - 120], [cx + 200, cy - 10],
	];

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="crownBg" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#0c0614" />
					<stop offset="50%" stopColor="#2d0f23" />
					<stop offset="100%" stopColor="#120810" />
				</linearGradient>
				<radialGradient id="crownGlow">
					<stop offset="0%" stopColor={gold} stopOpacity="0.5" />
					<stop offset="100%" stopColor={gold} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H} fill="url(#crownBg)" />
			<circle cx={cx} cy={cy} r={420} fill="url(#crownGlow)" />
			{rays.map((r, i) => (
				<line key={i} x1={r.x1} y1={r.y1} x2={r.x2} y2={r.y2}
					stroke={lerpColor(accent, [18, 8, 16], 0.75)} strokeWidth={3} />
			))}
			<polygon
				points={`${cx - 200},${cy + 120} ${cx - 200},${cy - 10} ${cx - 120},${cy + 40} ${cx - 60},${cy - 120} ${cx},${cy + 10} ${cx + 60},${cy - 120} ${cx + 120},${cy + 40} ${cx + 200},${cy - 10} ${cx + 200},${cy + 120}`}
				fill={gold} stroke="#120f0e" strokeWidth={7}
			/>
			<line x1={cx - 190} y1={cy + 20} x2={cx - 70} y2={cy - 90} stroke={lerpColor(accent, [255, 255, 255], 0.5)} strokeWidth={6} />
			<rect x={cx - 200} y={cy + 120} width={400} height={50} fill={gold} stroke="#120f0e" strokeWidth={6} />
			{gems.map(([px, py], i) => (
				<g key={i}>
					<circle cx={px} cy={py} r={16} fill={lerpColor(accent, [255, 80, 80], 0.5)}
						opacity={flicker(frame, i * 2, 0.85, 0.15)} stroke="#120f0e" strokeWidth={3} />
					<circle cx={px - 4} cy={py - 6} r={4} fill="#ffdcdc" />
				</g>
			))}
			<polygon points={`${cx - 200},${cy + 190} ${cx + 200},${cy + 190} ${cx + 160},${cy + 280} ${cx - 160},${cy + 280}`}
				fill={lerpColor([18, 8, 16], accent, 0.18)} opacity={0.6} />
		</svg>
	);
};
