import { BOWL_SCENES } from './bowlScenes';
import { FIRE_SCENES } from './fireScenes';
import { KNIFE_SCENES } from './knifeScenes';
import styles from './scenes.module.css';

const SCENES = { ...KNIFE_SCENES, ...BOWL_SCENES, ...FIRE_SCENES };

/** The gesture itself, drawn and moving. The words beside it say the same. */
export function GestureScene({ id }: { id: string }) {
  const scene = SCENES[id];
  if (!scene) return null;
  return (
    <svg viewBox="0 0 200 120" className={styles.scene} aria-hidden="true" focusable="false">
      {scene}
    </svg>
  );
}
