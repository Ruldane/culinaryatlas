import { Link } from 'react-router';

import { HowItWorks } from '@/features/help/HowItWorks';
import { toolAt } from '@/features/help/tools';
import { FoodPicture } from '@/features/pictures/FoodPicture';
import type { Food } from '@/features/pictures/foods';

import styles from './Rooms.module.css';

export type Room = readonly [path: string, name: string, text: string, drawing: Food];
export type View = 'pictures' | 'list';

interface RoomsProps {
  title: string;
  rooms: readonly Room[];
  view?: View;
  /** False when the page already says the title. */
  titled?: boolean;
}

/** Doors that lead to the tools, with a drawing on each one. */
export function Rooms({ title, rooms, view = 'pictures', titled = true }: RoomsProps) {
  return (
    <section aria-label={title} className={view === 'list' ? styles.list : styles.pictures}>
      {titled && <h2>{title}</h2>}
      <ul className={styles.rooms}>
        {rooms.map(([path, name, text, drawing]) => (
          <li key={path}>
            <FoodPicture food={drawing} className={styles.drawing} />
            <Link to={path}>{name}</Link>
            {view === 'pictures' && <p>{text}</p>}
            <DoorHelp path={path} name={name} />
          </li>
        ))}
      </ul>
    </section>
  );
}

function DoorHelp({ path, name }: { path: string; name: string }) {
  const tool = toolAt(path);
  return tool ? <HowItWorks tool={tool} door={name} /> : null;
}
