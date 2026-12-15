import React from 'react';
import {Composition, AbsoluteFill, useCurrentFrame, interpolate} from 'remotion';

const Test: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#1a1410', color: '#e8d9b5', justifyContent: 'center', alignItems: 'center', fontSize: 120, fontFamily: 'serif', opacity: interpolate(f, [0, 30], [0, 1])}}>
      BELGESEL HAZIR
    </AbsoluteFill>
  );
};

export const Root: React.FC = () => (
  <Composition id="Test" component={Test} durationInFrames={60} fps={60} width={1920} height={1080} />
);
