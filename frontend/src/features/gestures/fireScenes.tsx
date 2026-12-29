import type { ReactNode } from 'react';

import fire from './fire.module.css';
import styles from './scenes.module.css';

const late = `${fire.bubble ?? ''} ${fire.late ?? ''}`;
const later = `${fire.bubble ?? ''} ${fire.later ?? ''}`;

const FLAMES = (
  <path
    className={fire.flame}
    d="M66 118c-4-8 4-8 4-14 6 4 6 10 2 14zM96 118c-5-9 4-10 4-17 7 5 7 12 2 17zM126 118c-4-8 4-8 4-14 6 4 6 10 2 14z"
    fill="var(--paint-orange)"
  />
);

function Pan({ children }: { children: ReactNode }) {
  return (
    <>
      {FLAMES}
      {children}
      <path d="M34 72h104c0 16-10 26-26 26H60c-16 0-26-10-26-26z" fill="var(--paint-plum)" />
      <path d="M138 72h50v9h-52z" fill="var(--paint-cocoa)" />
    </>
  );
}

function Pot({ children, fill = 'var(--paint-tomato)' }: { children: ReactNode; fill?: string }) {
  return (
    <>
      {FLAMES}
      <path d="M36 62h12M152 62h12" />
      <path d="M48 46h104v38c0 10-8 16-16 16H64c-8 0-16-6-16-16z" fill={fill} />
      {children}
    </>
  );
}

const WATER = <path d="M56 58h88v24c0 6-4 10-10 10H66c-6 0-10-4-10-10z" fill="var(--paint-sea)" />;
const STEAM = (
  <path
    className={fire.steam}
    d="M80 38c-6-8 6-12 0-22M100 36c-6-8 6-12 0-22M120 38c-6-8 6-12 0-22"
  />
);

export const FIRE_SCENES: Record<string, ReactNode> = {
  sear: (
    <Pan>
      <path
        className={fire.brown}
        d="M54 72c0-18 16-26 38-24 20 0 32 8 28 24z"
        fill="var(--paint-toast)"
      />
      <path d="M66 62h12M88 60h12" />
      <path className={fire.steam} d="M70 40c-5-8 5-10 0-18M104 40c-5-8 5-10 0-18" />
    </Pan>
  ),
  saute: (
    <Pan>
      <g className={fire.jump}>
        <path d="M58 60c4-8 16-8 18 0-4 8-14 8-18 0z" fill="var(--paint-leaf)" />
        <path d="M88 48h14v12H88z" fill="var(--paint-orange)" />
        <path d="M110 62c4-10 14-8 16 0-4 6-12 6-16 0z" fill="var(--paint-tomato)" />
      </g>
    </Pan>
  ),
  deglaze: (
    <Pan>
      <path d="M16 2h26v10l14 8-6 10H16z" fill="var(--paint-sprout)" />
      <path className={styles.drop} d="M58 32c-5 8-5 12 0 12s5-4 0-12z" fill="var(--paint-plum)" />
      <path d="M44 72c10-8 74-8 84 0z" fill="var(--paint-rose)" />
      <g className={styles.turn}>
        <path d="M96 68l20-58 8 3-20 58z" fill="var(--paint-toast)" />
      </g>
    </Pan>
  ),
  reduce: (
    <Pot fill="var(--paint-white)">
      <g className={fire.sink}>
        <path d="M54 54h92v28c0 6-4 12-12 12H66c-8 0-12-6-12-12z" fill="var(--paint-tomato)" />
      </g>
      {STEAM}
    </Pot>
  ),
  caramelize: (
    <Pan>
      <path
        className={fire.brown}
        d="M46 72c4-14 14-8 22-14 8 4 14-6 24 0 10-6 16 4 22 2 8 0 12 4 12 12z"
        fill="var(--paint-toast)"
      />
      <g className={styles.turn}>
        <path d="M88 66l22-56 8 3-22 56z" fill="var(--paint-toast)" />
      </g>
    </Pan>
  ),
  simmer: (
    <Pot>
      <path d="M56 58h88v10c-12 6-20-2-30 2s-22-4-32 0-18 0-26-2z" fill="var(--paint-orange)" />
      <circle className={fire.bubble} cx="78" cy="58" r="4" fill="var(--paint-cream)" />
      <circle className={later} cx="116" cy="58" r="3" fill="var(--paint-cream)" />
      {STEAM}
    </Pot>
  ),
  poach: (
    <Pot>
      {WATER}
      <path d="M78 78c-2-10 10-14 22-13s24 4 22 13-44 10-44 0z" fill="var(--paint-white)" />
      <circle cx="100" cy="75" r="7" fill="var(--paint-lemon)" />
      <path className={fire.steam} d="M90 38c-6-8 6-12 0-22M112 38c-6-8 6-12 0-22" />
    </Pot>
  ),
  blanch: (
    <g transform="translate(-34 0)">
      <Pot>
        {WATER}
        <circle className={fire.bubble} cx="70" cy="66" r="4" fill="var(--paint-white)" />
        <circle className={late} cx="100" cy="70" r="5" fill="var(--paint-white)" />
        <circle className={later} cx="128" cy="66" r="4" fill="var(--paint-white)" />
      </Pot>
      <path d="M170 74h58c0 18-10 30-29 30s-29-12-29-30z" fill="var(--paint-white)" />
      <path d="M176 72l6-8 9 4-3 6M196 74l3-10 10 2 1 8" fill="var(--paint-sea)" />
      <g className={fire.dip}>
        <path d="M96 78l-6-22M100 78V52M104 78l7-22" stroke="var(--paint-leaf)" strokeWidth="6" />
      </g>
    </g>
  ),
  steam: (
    <Pot fill="var(--paint-toast)">
      <path d="M56 80h88v4c0 5-4 8-10 8H66c-6 0-10-3-10-8z" fill="var(--paint-sea)" />
      <path d="M52 70h96" strokeDasharray="6 7" />
      <path d="M66 68c0-14 24-14 24 0zM106 68c0-14 24-14 24 0z" fill="var(--paint-white)" />
      <path className={fire.steam} d="M82 88V74M100 88V74M118 88V74" />
      <path d="M44 46c6-18 106-18 112 0z" fill="var(--paint-cocoa)" />
      <path d="M94 30h12" strokeWidth="6" />
    </Pot>
  ),
  water_bath: (
    <Pot fill="var(--paint-white)">
      <path d="M56 78h88v6c0 5-4 8-10 8H66c-6 0-10-3-10-8z" fill="var(--paint-sea)" />
      <circle className={fire.bubble} cx="70" cy="82" r="3" fill="var(--paint-white)" />
      <circle className={later} cx="130" cy="82" r="3" fill="var(--paint-white)" />
      <path d="M40 40h120c-4 22-26 34-60 34S44 62 40 40z" fill="var(--paint-rose)" />
      <path d="M50 44c20-6 80-6 100 0-6 6-94 6-100 0z" fill="var(--paint-cocoa)" />
      <g className={styles.turn}>
        <path d="M96 42l18-40 8 3-18 40z" fill="var(--paint-toast)" />
      </g>
    </Pot>
  ),
};
