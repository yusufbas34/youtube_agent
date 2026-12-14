import React from 'react';
import {useCurrentFrame} from 'remotion';

export const Bird: React.FC<{startX: number; y: number; scale: number; color: string; speed?: number}> = ({
	startX,
	y,
	scale,
	color,
	speed = 1.2,
}) => {
	const frame = useCurrentFrame();
	const x = startX + frame * speed;
	const flap = Math.sin(frame * 0.4) * scale * 0.5;
	return (
		<path
			d={`M ${x - scale} ${y} Q ${x} ${y - scale - flap} ${x} ${y} Q ${x} ${y - scale - flap} ${x + scale} ${y}`}
			stroke={color}
			strokeWidth={Math.max(2, scale * 0.18)}
			fill="none"
			strokeLinecap="round"
		/>
	);
};
