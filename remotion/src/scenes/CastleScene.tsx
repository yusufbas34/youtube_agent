import React from 'react';
import {useCurrentFrame} from 'remotion';
import {flicker, lerpColor, mulberry32, OUTLINE} from '../helpers';
import {Flag} from '../components/Flag';
import {Bird} from '../components/Bird';
import {Character} from '../components/Character';

const W = 1080;
const H = 1920;

export const CastleScene: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const moon = lerpColor(accent, [255, 245, 215], 0.55);
	const stars = Array.from({length: 45}, () => ({
		x: rnd() * W,
		y: rnd() * H * 0.4,
		r: 0.8 + rnd() * 1.8,
		phase: rnd() * 10,
	}));
	const towers: [number, number, number][] = [
		[0.08, 0.2, 0.16], [0.3, 0.12, 0.1], [0.5, 0.26, 0.2], [0.7, 0.14, 0.11], [0.92, 0.22, 0.17],
	];
	const baseY = H * 0.62;
	const cloths = ['#aa3c37', '#465a82', '#be9646', '#5a7850'];

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#0e0818" />
					<stop offset="45%" stopColor="#3c1e2d" />
					<stop offset="62%" stopColor="#8c5037" />
					<stop offset="100%" stopColor="#0a060a" />
				</linearGradient>
				<radialGradient id="moonGlow">
					<stop offset="0%" stopColor={moon} stopOpacity="0.55" />
					<stop offset="100%" stopColor={moon} stopOpacity="0" />
				</radialGradient>
			</defs>
			<rect width={W} height={H * 0.64} fill="url(#sky)" />
			<rect y={H * 0.55} width={W} height={H * 0.45} fill="#0a0609" />
			<circle cx={W * 0.5} cy={H * 0.26} r={340} fill="url(#moonGlow)" />
			<circle cx={W * 0.5} cy={H * 0.26} r={95} fill={moon} />
			{stars.map((s, i) => (
				<circle key={i} cx={s.x} cy={s.y} r={s.r} fill="#e8eaff" opacity={flicker(frame, s.phase, 0.6, 0.4)} />
			))}
			{towers.map(([cx, w, h], i) => {
				const x = W * cx;
				const tw = W * w;
				const th = H * h;
				const windowRows = [];
				for (let wy = baseY - th + 30; wy < baseY + 20; wy += 55) {
					windowRows.push(wy);
				}
				return (
					<g key={i}>
						<rect x={x - tw / 2} y={baseY - th} width={tw} height={th + 40}
							fill="#08050c" stroke={OUTLINE} strokeWidth={7} />
						<polygon points={`${x - tw / 2 - 10},${baseY - th} ${x + tw / 2 + 10},${baseY - th} ${x},${baseY - th - th * 0.35}`}
							fill="#08050c" stroke={OUTLINE} strokeWidth={6} />
						{windowRows.map((wy, j) => (
							((i + j) % 2 === 0) && (
								<rect key={j} x={x - 6} y={wy} width={12} height={16}
									fill={lerpColor(accent, [255, 210, 110], 0.6)}
									opacity={flicker(frame, i * 3 + j, 0.75, 0.35)} />
							)
						))}
					</g>
				);
			})}
			<Flag x={W * 0.5} topY={baseY - H * towers[2][2] - H * towers[2][2] * 0.35 - 70} height={60}
				color={lerpColor(accent, [255, 255, 255], 0.2)} />
			{[0, 1, 2, 3].map((i) => (
				<Bird key={i} startX={-200 + i * 400} y={H * (0.14 + 0.04 * i)} scale={10} color="#14101a" speed={1 + i * 0.15} />
			))}
			<rect y={baseY + 20} width={W} height={H - baseY - 20} fill="#08050c" />
			{[0, 1, 2, 3].map((i) => (
				<Character key={i} x={W * 0.5 - 90 + i * 60} baseY={baseY + 32} height={95 - i * 6}
					cloth={cloths[i % cloths.length]} phase={i * 1.3} walking />
			))}
		</svg>
	);
};
