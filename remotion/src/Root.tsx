import React from 'react';
import {Composition} from 'remotion';
import {Scene, SceneProps} from './Scene';
import {SceneWide} from './SceneWide';

const FPS = 20;

const defaultProps: SceneProps = {
	template: 'castle',
	accentHex: '#d4a017',
	seed: 0,
	durationInSeconds: 6,
};

export const RemotionRoot: React.FC = () => {
	return (
		<>
			<Composition
				id="Scene"
				component={Scene}
				fps={FPS}
				width={1080}
				height={1920}
				durationInFrames={Math.round(defaultProps.durationInSeconds * FPS)}
				defaultProps={defaultProps}
				calculateMetadata={async ({props}) => ({
					durationInFrames: Math.max(1, Math.round((props.durationInSeconds || 6) * FPS)),
				})}
			/>
			{/* Uzun format (16:9, 10dk) videolar için yatay kompozisyon — aynı prop şekli */}
			<Composition
				id="SceneWide"
				component={SceneWide}
				fps={FPS}
				width={1920}
				height={1080}
				durationInFrames={Math.round(defaultProps.durationInSeconds * FPS)}
				defaultProps={defaultProps}
				calculateMetadata={async ({props}) => ({
					durationInFrames: Math.max(1, Math.round((props.durationInSeconds || 6) * FPS)),
				})}
			/>
		</>
	);
};
