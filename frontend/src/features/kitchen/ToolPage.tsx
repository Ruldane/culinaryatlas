import { type ReactNode, useId, useRef } from 'react';

import { Page } from '@/components/ui/Page';
import { PageHeader } from '@/components/ui/PageHeader';
import { HelpButton, HelpStrip } from '@/features/help/ToolHelp';
import { type Tool, TOOLS } from '@/features/help/tools';
import { useHelp } from '@/features/help/useHelp';
import { FoodPicture } from '@/features/pictures/FoodPicture';

import { placeAt } from './map';
import tones from './tones.module.css';
import styles from './ToolPage.module.css';

interface ToolPageProps {
  tool: Tool;
  title: string;
  /** One line that says what the page is for. */
  text?: ReactNode;
  /** What can be done with the whole page, beside its help. */
  actions?: ReactNode;
  /** Notes and other ways on, beside the tool on a wide screen and after it on a phone. */
  aside?: ReactNode;
  children: ReactNode;
  className?: string;
}

/** The page of a tool. They all start the same way: the drawing of the door, what it is, help. */
export function ToolPage(props: ToolPageProps) {
  const { tool, title, text, actions, aside, children, className } = props;
  const place = placeAt(TOOLS[tool]);
  const helpButton = useRef<HTMLButtonElement>(null);
  const help = useHelp(tool, helpButton);
  const id = useId();
  return (
    <Page title={title} className={place && tones[place.tone]}>
      <PageHeader
        title={title}
        text={text}
        picture={
          place && (
            <div className={styles.disc}>
              <FoodPicture food={place.room[3]} />
            </div>
          )
        }
        actions={
          <>
            {actions}
            <HelpButton ref={helpButton} open={help.open} controls={id} onToggle={help.toggle} />
          </>
        }
      >
        <HelpStrip id={id} tool={tool} open={help.open} onUnderstood={help.understand} />
      </PageHeader>
      {aside ? (
        <div className={styles.sides}>
          <div className={className}>{children}</div>
          <aside className={styles.aside}>{aside}</aside>
        </div>
      ) : className ? (
        <div className={className}>{children}</div>
      ) : (
        children
      )}
    </Page>
  );
}
