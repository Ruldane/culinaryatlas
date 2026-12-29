import { Link } from 'react-router';

import { FoodPicture } from '@/features/pictures/FoodPicture';
import type { Food } from '@/features/pictures/foods';

import styles from './Rooms.module.css';

export type Room = readonly [path: string, name: string, text: string, drawing: Food];
export type View = 'pictures' | 'list';

interface RoomsProps {
  title: string;
  rooms: readonly Room[];
  view?: View;
  /** The title of the page itself when it holds nothing else. */
  heading?: 'h1' | 'h2';
}

/** Doors that lead to the tools, with a drawing on each one. */
export function Rooms({ title, rooms, view = 'pictures', heading: Heading = 'h2' }: RoomsProps) {
  return (
    <section aria-label={title} className={view === 'list' ? styles.list : styles.pictures}>
      <Heading>{title}</Heading>
      <ul className={styles.rooms}>
        {rooms.map(([path, name, text, drawing]) => (
          <li key={path}>
            <FoodPicture food={drawing} className={styles.drawing} />
            <Link to={path}>{name}</Link>
            {view === 'pictures' && <p>{text}</p>}
          </li>
        ))}
      </ul>
    </section>
  );
}
