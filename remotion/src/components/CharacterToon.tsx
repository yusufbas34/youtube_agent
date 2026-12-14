import React from 'react';
import {useCurrentFrame} from 'remotion';
import {OUTLINE} from '../helpers';

const HEAD_SKIN = '#f0deC4';

/**
 * cizgi-short'un görsel dilinden ilham alan, ifadeli "toon" karakter:
 * büyük yuvarlak kafa, kaşlar/gözler/ağız, al yanaklar — yüzsüz
 * siluetin yerine. Sadece uzun-format (16:9) sahnelerinde kullanılır.
 */
export const CharacterToon: React.FC<{
	x: number;
	baseY: number;
	height: number;
	cloth: string;
	phase?: number;
	walking?: boolean;
	withSpear?: boolean;
	mood?: 'neutral' | 'happy' | 'determined' | 'surprised';
}> = ({x, baseY, height, cloth, phase = 0, walking = true, withSpear = false, mood = 'neutral'}) => {
	const frame = useCurrentFrame();
	const headR = height * 0.17; // cizgi-short tarzı büyük kafa oranı
	const bodyH = height * 0.4;
	const legH = height * 0.36;
	const swing = walking ? Math.sin(frame * 0.22 + phase) * headR * 0.9 : 0;
	const shoulderY = baseY - legH;
	const topY = shoulderY - bodyH;
	const headCy = topY - headR * 0.95;
	const lw = Math.max(4, headR * 0.42);
	const blink = Math.sin(frame * 0.08 + phase * 3) > 0.96;

	const brow = mood === 'surprised' ? -6 : mood === 'determined' ? 4 : 0;
	const mouthCurve = mood === 'happy' ? 6 : mood === 'surprised' ? 0 : 2;

	return (
		<g>
			{/* yumuşak zemin gölgesi — kahverengi değil, soğuk lacivert-mora kaymış */}
			<ellipse cx={x} cy={baseY + 6} rx={headR * 1.3} ry={headR * 0.35} fill="#140a28" opacity={0.3} />

			<line x1={x - headR * 0.4 - swing} y1={baseY} x2={x - headR * 0.4} y2={shoulderY}
				stroke={OUTLINE} strokeWidth={lw + 2} strokeLinecap="round" />
			<line x1={x + headR * 0.4 + swing} y1={baseY} x2={x + headR * 0.4} y2={shoulderY}
				stroke={OUTLINE} strokeWidth={lw + 2} strokeLinecap="round" />
			<line x1={x - headR * 0.4 - swing} y1={baseY} x2={x - headR * 0.4} y2={shoulderY}
				stroke={cloth} strokeWidth={lw} strokeLinecap="round" />
			<line x1={x + headR * 0.4 + swing} y1={baseY} x2={x + headR * 0.4} y2={shoulderY}
				stroke={cloth} strokeWidth={lw} strokeLinecap="round" />

			<path
				d={`M ${x - headR * 1.15} ${shoulderY} Q ${x - headR * 1.3} ${topY} ${x - headR * 0.7} ${topY} L ${x + headR * 0.7} ${topY} Q ${x + headR * 1.3} ${topY} ${x + headR * 1.15} ${shoulderY} Z`}
				fill={cloth} stroke={OUTLINE} strokeWidth={Math.max(4, headR * 0.3)} strokeLinejoin="round"
			/>

			{/* kafa */}
			<circle cx={x} cy={headCy} r={headR} fill={HEAD_SKIN} stroke={OUTLINE} strokeWidth={Math.max(4, headR * 0.22)} />

			{/* yanak */}
			<ellipse cx={x - headR * 0.5} cy={headCy + headR * 0.18} rx={headR * 0.18} ry={headR * 0.11} fill="#ff9d9d" opacity={0.55} />
			<ellipse cx={x + headR * 0.5} cy={headCy + headR * 0.18} rx={headR * 0.18} ry={headR * 0.11} fill="#ff9d9d" opacity={0.55} />

			{/* kaşlar */}
			<line x1={x - headR * 0.5} y1={headCy - headR * 0.22 + brow} x2={x - headR * 0.18} y2={headCy - headR * 0.3 + brow}
				stroke={OUTLINE} strokeWidth={headR * 0.1} strokeLinecap="round" />
			<line x1={x + headR * 0.18} y1={headCy - headR * 0.3 + brow} x2={x + headR * 0.5} y2={headCy - headR * 0.22 + brow}
				stroke={OUTLINE} strokeWidth={headR * 0.1} strokeLinecap="round" />

			{/* gözler */}
			{blink ? (
				<>
					<line x1={x - headR * 0.44} y1={headCy - headR * 0.02} x2={x - headR * 0.16} y2={headCy - headR * 0.02} stroke={OUTLINE} strokeWidth={headR * 0.08} strokeLinecap="round" />
					<line x1={x + headR * 0.16} y1={headCy - headR * 0.02} x2={x + headR * 0.44} y2={headCy - headR * 0.02} stroke={OUTLINE} strokeWidth={headR * 0.08} strokeLinecap="round" />
				</>
			) : (
				<>
					<circle cx={x - headR * 0.3} cy={headCy - headR * 0.02} r={headR * 0.11} fill={OUTLINE} />
					<circle cx={x + headR * 0.3} cy={headCy - headR * 0.02} r={headR * 0.11} fill={OUTLINE} />
				</>
			)}

			{/* ağız */}
			<path
				d={`M ${x - headR * 0.28} ${headCy + headR * 0.38} Q ${x} ${headCy + headR * 0.38 + mouthCurve} ${x + headR * 0.28} ${headCy + headR * 0.38}`}
				fill="none" stroke={OUTLINE} strokeWidth={headR * 0.08} strokeLinecap="round"
			/>

			{withSpear && (
				<g>
					<line x1={x + headR * 1.3} y1={baseY + 14} x2={x + headR * 1.3} y2={topY - height * 0.55}
						stroke={OUTLINE} strokeWidth={5} />
					<polygon
						points={`${x + headR * 1.3 - 6},${topY - height * 0.55} ${x + headR * 1.3 + 6},${topY - height * 0.55} ${x + headR * 1.3},${topY - height * 0.55 - 18}`}
						fill="#969699"
					/>
				</g>
			)}
		</g>
	);
};
