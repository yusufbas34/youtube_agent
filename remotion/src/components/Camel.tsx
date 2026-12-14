import React from 'react';
import {useCurrentFrame} from 'remotion';
import {OUTLINE} from '../helpers';

export const Camel: React.FC<{x: number; baseY: number; scale: number; color: string; phase?: number}> = ({
	x,
	baseY,
	scale,
	color,
	phase = 0,
}) => {
	const frame = useCurrentFrame();
	const legH = scale * 0.7;
	const sway = Math.sin(frame * 0.15 + phase) * scale * 0.04;
	const bodyY = baseY - legH;
	const lw = Math.max(4, scale * 0.1);
	const legs = [-scale * 0.4, -scale * 0.1, scale * 0.15, scale * 0.42];
	return (
		<g transform={`translate(0 ${sway})`}>
			{legs.map((lx, i) => (
				<line key={i} x1={x + lx} y1={baseY} x2={x + lx} y2={bodyY}
					stroke={OUTLINE} strokeWidth={lw + 2} />
			))}
			{legs.map((lx, i) => (
				<line key={`c${i}`} x1={x + lx} y1={baseY} x2={x + lx} y2={bodyY}
					stroke={color} strokeWidth={lw} />
			))}
			<ellipse cx={x - scale * 0.22} cy={bodyY - scale * 0.15} rx={scale * 0.33} ry={scale * 0.2}
				fill={color} stroke={OUTLINE} strokeWidth={4} />
			<polygon
				points={`${x - scale * 0.05},${bodyY - scale * 0.1} ${x + scale * 0.12},${bodyY - scale * 0.55} ${x + scale * 0.25},${bodyY - scale * 0.1}`}
				fill={color} stroke={OUTLINE} strokeWidth={3} />
			<line x1={x + scale * 0.3} y1={bodyY - scale * 0.2} x2={x + scale * 0.5} y2={bodyY - scale * 0.6}
				stroke={OUTLINE} strokeWidth={lw + 2} />
			<line x1={x + scale * 0.3} y1={bodyY - scale * 0.2} x2={x + scale * 0.5} y2={bodyY - scale * 0.6}
				stroke={color} strokeWidth={lw} />
			<ellipse cx={x + scale * 0.5} cy={bodyY - scale * 0.64} rx={scale * 0.08} ry={scale * 0.08}
				fill={color} stroke={OUTLINE} strokeWidth={3} />
		</g>
	);
};
