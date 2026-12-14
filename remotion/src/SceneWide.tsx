import React from 'react';
import {AbsoluteFill} from 'remotion';
import {hexToRgb} from './helpers';
import {CastleSceneWide} from './scenes-wide/CastleSceneWide';
import {ArmySceneWide} from './scenes-wide/ArmySceneWide';
import {ShipSceneWide} from './scenes-wide/ShipSceneWide';
import {CrownSceneWide} from './scenes-wide/CrownSceneWide';
import {TempleSceneWide} from './scenes-wide/TempleSceneWide';
import {DesertSceneWide} from './scenes-wide/DesertSceneWide';
import {ScrollSceneWide} from './scenes-wide/ScrollSceneWide';
import {FireSceneWide} from './scenes-wide/FireSceneWide';
import {AbstractSceneWide} from './scenes-wide/AbstractSceneWide';
import {SceneProps} from './Scene';

const SCENES_WIDE: Record<SceneProps['template'], React.FC<{accent: [number, number, number]; seed: number}>> = {
	castle: CastleSceneWide,
	army: ArmySceneWide,
	ship: ShipSceneWide,
	crown: CrownSceneWide,
	temple: TempleSceneWide,
	desert: DesertSceneWide,
	scroll: ScrollSceneWide,
	fire: FireSceneWide,
	abstract: AbstractSceneWide,
};

export const SceneWide: React.FC<SceneProps> = ({template, accentHex, seed}) => {
	const accent = hexToRgb(accentHex || '#d4a017');
	const Comp = SCENES_WIDE[template] || AbstractSceneWide;
	return (
		<AbsoluteFill>
			<Comp accent={accent} seed={seed} />
		</AbsoluteFill>
	);
};
