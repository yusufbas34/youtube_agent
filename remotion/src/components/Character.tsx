import React from 'react';
import {useCurrentFrame} from 'remotion';
import {OUTLINE} from '../helpers';

const HEAD_SKIN = '#f0deC4';

/** Yüzsüz, yuvarlak başlı, kalın ana hatlı yürüyen insan figürü. */
export const Character: React.FC<{
	x: number;
	baseY: number;
	height: number;
	cloth: string;
	phase?: number;
	walking?: boolean;
	withSpear?: boolean;
}> = ({x, baseY, height, cloth, phase = 0, walking = true, withSpear = false}) => {
	const frame = useCurrentFrame();
	const headR = height * 0.11;
	const bodyH = height * 0.46;
	const legH = height * 0.4;
	const swing = walking ? Math.sin(frame * 0.22 + phase) * headR * 1.1 : 0;
	const shoulderY = baseY - legH;
	const topY = shoulderY - bodyH;
	const lw = Math.max(4, headR * 0.55);

	return (
		<g>
			<line x1={x - headR * 0.5 - swing} y1={baseY} x2={x - headR * 0.5} y2={shoulderY}
				stroke={OUTLINE} strokeWidth={lw + 2} strokeLinecap="round" />
			<line x1={x + headR * 0.5 + swing} y1={baseY} x2={x + headR * 0.5} y2={shoulderY}
				stroke={OUTLINE} strokeWidth={lw + 2} strokeLinecap="round" />
			<line x1={x - headR * 0.5 - swing} y1={baseY} x2={x - headR * 0.5} y2={shoulderY}
				stroke={cloth} strokeWidth={lw} strokeLinecap="round" />
			<line x1={x + headR * 0.5 + swing} y1={baseY} x2={x + headR * 0.5} y2={shoulderY}
				stroke={cloth} strokeWidth={lw} strokeLinecap="round" />
			<polygon
				points={`${x - headR * 1.6},${shoulderY} ${x + headR * 1.6},${shoulderY} ${x + headR},${topY} ${x - headR},${topY}`}
				fill={cloth} stroke={OUTLINE} strokeWidth={Math.max(4, headR * 0.4)} strokeLinejoin="round"
			/>
			<ellipse cx={x} cy={topY - headR * 1.0} rx={headR} ry={headR * 1.05}
				fill={HEAD_SKIN} stroke={OUTLINE} strokeWidth={Math.max(4, headR * 0.35)} />
			{withSpear && (
				<g>
					<line x1={x + headR * 1.5} y1={baseY + 14} x2={x + headR * 1.5} y2={topY - height * 0.75}
						stroke={OUTLINE} strokeWidth={5} />
					<polygon
						points={`${x + headR * 1.5 - 6},${topY - height * 0.75} ${x + headR * 1.5 + 6},${topY - height * 0.75} ${x + headR * 1.5},${topY - height * 0.75 - 20}`}
						fill="#969699"
					/>
				</g>
			)}
		</g>
	);
};
