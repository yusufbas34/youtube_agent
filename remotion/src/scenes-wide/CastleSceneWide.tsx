import React from 'react';
import {useCurrentFrame} from 'remotion';
import {flicker, lerpColor, mulberry32, OUTLINE, creepTransform} from '../helpers';
import {Flag} from '../components/Flag';
import {Bird} from '../components/Bird';
import {CharacterToon} from '../components/CharacterToon';
import {ToonFilterDefs, PaintOverlay, KeyLight} from '../components/ToonFilters';

const W = 1920;
const H = 1080;

export const CastleSceneWide: React.FC<{accent: [number, number, number]; seed: number}> = ({accent, seed}) => {
	const frame = useCurrentFrame();
	const rnd = mulberry32(seed);
	const moon = lerpColor(accent, [255, 245, 215], 0.55);
	const stars = Array.from({length: 50}, () => ({
		x: rnd() * W, y: rnd() * H * 0.45, r: 0.8 + rnd() * 1.8, phase: rnd() * 10,
	}));
	const towers: [number, number, number][] = [
		[0.1, 0.12, 0.18], [0.28, 0.08, 0.11], [0.45, 0.16, 0.24], [0.62, 0.09, 0.13],
		[0.78, 0.14, 0.2], [0.93, 0.1, 0.15],
	];
	const baseY = H * 0.66;
	const cloths = ['#d44a44', '#5670a1', '#e4b454', '#709564'];

	return (
		<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
			<defs>
				<linearGradient id="skyW" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#342a5d" />
					<stop offset="40%" stopColor="#624473" />
					<stop offset="58%" stopColor="#b06546" />
					<stop offset="100%" stopColor="#2f284f" />
				</linearGradient>
				<radialGradient id="moonGlowW">
					<stop offset="0%" stopColor={moon} stopOpacity="0.55" />
					<stop offset="100%" stopColor={moon} stopOpacity="0" />
				</radialGradient>
				<ToonFilterDefs />
			</defs>
			<rect width={W} height={H} fill="#2a2450" />
			<g transform={creepTransform(frame, W / 2, H / 2)}>
			<rect width={W} height={H * 0.68} fill="url(#skyW)" />
			<PaintOverlay x={0} y={0} w={W} h={H * 0.68} />
			<rect y={H * 0.58} width={W} height={H * 0.42} fill="#2f284f" />
			<circle cx={W * 0.18} cy={H * 0.26} r={280} fill="url(#moonGlowW)" />
			<circle cx={W * 0.18} cy={H * 0.26} r={80} fill={moon} />
			<g filter="url(#dofBlur)">
				{stars.map((s, i) => (
					<circle key={i} cx={s.x} cy={s.y} r={s.r} fill="#e8eaff" opacity={flicker(frame, s.phase, 0.6, 0.4)} />
				))}
			</g>
			{towers.map(([cx, w, h], i) => {
				const x = W * cx; const tw = W * w; const th = H * h;
				const windowRows = [];
				for (let wy = baseY - th + 25; wy < baseY + 20; wy += 45) windowRows.push(wy);
				const far = i <= 1 || i >= 4; // en uçtaki kuleler bulanık, kapıya yakın olanlar keskin
				return (
					<g key={i} filter={far ? 'url(#dofBlurSoft)' : undefined}>
						<rect x={x - tw / 2} y={baseY - th} width={tw} height={th + 40} fill="#2e2752" stroke={OUTLINE} strokeWidth={7} />
						<polygon points={`${x - tw / 2 - 10},${baseY - th} ${x + tw / 2 + 10},${baseY - th} ${x},${baseY - th - th * 0.4}`} fill="#2e2752" stroke={OUTLINE} strokeWidth={6} />
						{windowRows.map((wy, j) => ((i + j) % 2 === 0) && (
							<rect key={j} x={x - 6} y={wy} width={12} height={14} fill={lerpColor(accent, [255, 210, 110], 0.6)} opacity={flicker(frame, i * 3 + j, 0.75, 0.35)} />
						))}
					</g>
				);
			})}
			<Flag x={W * 0.45} topY={baseY - H * towers[2][2] - H * towers[2][2] * 0.4 - 60} height={55} color={lerpColor(accent, [255, 255, 255], 0.2)} />
			<g filter="url(#dofBlurSoft)">
				{[0, 1, 2, 3, 4].map((i) => (
					<Bird key={i} startX={-200 + i * 420} y={H * (0.14 + 0.035 * i)} scale={10} color="#373059" speed={1 + i * 0.12} />
				))}
			</g>
			<rect y={baseY + 20} width={W} height={H - baseY - 20} fill="#2e2752" />
			<PaintOverlay x={0} y={baseY + 20} w={W} h={H - baseY - 20} />
			{[0, 1, 2, 3].map((i) => (
				<CharacterToon key={i} x={W * towers[2][0] - 100 + i * 65} baseY={baseY + 30} height={95 - i * 5} cloth={cloths[i % cloths.length]} phase={i * 1.3} walking mood="happy" />
			))}
			<KeyLight x={W * 0.18} y={H * 0.26} r={400} core={40} />
			</g>
</svg>
	);
};
