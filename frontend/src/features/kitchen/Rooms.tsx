import { Link } from 'react-router';

import { DoorHelp } from '@/features/help/DoorHelp';
import { toolAt } from '@/features/help/tools';
import { FoodPicture } from '@/features/pictures/FoodPicture';

import type { Room, Tone } from './map';
import styles from './Rooms.module.css';
import tones from './tones.module.css';
import type { View } from './ViewChoice';

interface RoomsProps {
  title: string;
  /** One line about what these doors have in common. */
  text?: string;
  tone: Tone;
  rooms: readonly Room[];
  view?: View;
  /** `sheet`: the lines of one sheet. `tiles`: a wall of colored doors. */
  shape?: 'sheet' | 'tiles';
  /** False when the page already says the title. */
  titled?: boolean;
}

/** Doors that lead to the tools, with a drawing on each one. */
export function Rooms(props: RoomsProps) {
  const { title, text, tone, rooms, view = 'pictures', shape = 'sheet', titled = true } = props;
  return (
    <section
      aria-label={title}
      className={[styles.group, styles[shape], styles[view], tones[tone]].join(' ')}
    >
      {titled && (
        <div className={styles.head}>
          <h2>{title}</h2>
          {text && <p>{text}</p>}
        </div>
      )}
      <ul className={styles.rooms}>
        {rooms.map(([path, name, about, drawing]) => (
          <li key={path}>
            <FoodPicture food={drawing} className={styles.drawing} />
            <Link to={path}>{name}</Link>
            {view === 'pictures' && <p>{about}</p>}
            <Help path={path} name={name} />
          </li>
        ))}
      </ul>
    </section>
  );
}

function Help({ path, name }: { path: string; name: string }) {
  const tool = toolAt(path);
  return tool ? <DoorHelp tool={tool} name={name} /> : null;
}
