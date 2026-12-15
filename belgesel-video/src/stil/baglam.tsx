import React, {createContext, useContext} from 'react';
import {useVideoConfig} from 'remotion';

// Kurgu içinde: film katmanı bir kez (en dışta) uygulanır; öğelerin süresi kendi Sequence süresidir.
export const IcFilm = createContext(false);
export const SureBaglam = createContext<number | null>(null);

export const useSure = () => {
  const s = useContext(SureBaglam);
  const {durationInFrames} = useVideoConfig();
  return s ?? durationInFrames;
};

export const OgeKutusu: React.FC<{sure: number; children: React.ReactNode}> = ({sure, children}) => (
  <IcFilm.Provider value={true}>
    <SureBaglam.Provider value={sure}>{children}</SureBaglam.Provider>
  </IcFilm.Provider>
);
