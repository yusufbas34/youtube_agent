import React from 'react';
import {useCurrentFrame} from 'remotion';

export const Flag: React.FC<{x: number; topY: number; height: number; color: string; phase?: number}> = ({
	x,
	topY,
	height,
	color,
	phase = 0,
}) => {
	const frame = useCurrentFrame();
	const wave = Math.sin(frame * 0.18 + phase) * 10;
	const wave2 = Math.sin(frame * 0.18 + phase + 1.4) * 10;
	const fw = 46;
	const fh = 30;
	return (
		<g>
			<line x1={x} y1={topY} x2={x} y2={topY + height} stroke={color} strokeWidth={4} />
			<polygon
				points={`${x},${topY + 4} ${x + fw},${topY + 6 - wave} ${x + fw * 0.6},${topY + fh / 2 + wave2 * 0.3} ${x + fw},${topY + fh - wave} ${x},${topY + fh}`}
				fill={color}
			/>
		</g>
	);
};
