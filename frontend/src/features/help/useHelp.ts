import { type RefObject, useEffect, useState } from 'react';

import { readStored, store } from '@/lib/stored';
import { isNarrow } from '@/lib/screen';

import type { Tool } from './tools';

/**
 * The help on the page of a tool. It is open at the first visit, until the person closes it.
 * On a phone it waits to be asked: it would push the tool itself off the screen.
 */
export function useHelp(tool: Tool, button: RefObject<HTMLButtonElement | null>) {
  const name = `understood-${tool}`;
  const [open, setOpen] = useState(() => !isNarrow() && readStored(name) === null);

  function close() {
    store(name, 'yes');
    setOpen(false);
  }

  useEffect(() => {
    if (!open) return;
    const listen = ({ key }: KeyboardEvent) => {
      if (key === 'Escape') close();
    };
    document.addEventListener('keydown', listen);
    return () => {
      document.removeEventListener('keydown', listen);
    };
  });

  return {
    open,
    toggle: () => {
      if (open) close();
      else setOpen(true);
    },
    /** The words vanish with their button, so the focus goes back to the one that stays. */
    understand: () => {
      close();
      button.current?.focus();
    },
  };
}
