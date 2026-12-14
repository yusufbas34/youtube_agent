import React from 'react';
import {AbsoluteFill} from 'remotion';
import {hexToRgb} from './helpers';
import {CastleScene} from './scenes/CastleScene';
import {ArmyScene} from './scenes/ArmyScene';
import {ShipScene} from './scenes/ShipScene';
import {CrownScene} from './scenes/CrownScene';
import {TempleScene} from './scenes/TempleScene';
import {DesertScene} from './scenes/DesertScene';
import {ScrollScene} from './scenes/ScrollScene';
import {FireScene} from './scenes/FireScene';
import {AbstractScene} from './scenes/AbstractScene';

export type SceneProps = {
	template:
		| 'castle'
		| 'army'
		| 'ship'
		| 'crown'
		| 'temple'
		| 'desert'
		| 'scroll'
		| 'fire'
		| 'abstract';
	accentHex: string;
	seed: number;
	durationInSeconds: number;
};

const SCENES: Record<SceneProps['template'], React.FC<{accent: [number, number, number]; seed: number}>> = {
	castle: CastleScene,
	army: ArmyScene,
	ship: ShipScene,
	crown: CrownScene,
	temple: TempleScene,
	desert: DesertScene,
	scroll: ScrollScene,
	fire: FireScene,
	abstract: AbstractScene,
};

export const Scene: React.FC<SceneProps> = ({template, accentHex, seed}) => {
	const accent = hexToRgb(accentHex || '#d4a017');
	const Comp = SCENES[template] || AbstractScene;
	return (
		<AbsoluteFill>
			<Comp accent={accent} seed={seed} />
		</AbsoluteFill>
	);
};
