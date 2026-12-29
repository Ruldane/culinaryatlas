import { useState } from 'react';
import { useSearchParams } from 'react-router';

/**
 * Choices kept in the address, so that a page can be sent to a friend.
 *
 * The router updates the page a moment later. Without a copy here, a button or a slider would
 * jump back to its old place in between.
 */
export function useChoices() {
  const [address, setAddress] = useSearchParams();
  const [choices, setChoices] = useState(address);

  function change(name: string, value: string) {
    const next = new URLSearchParams(choices);
    next.set(name, value);
    setChoices(next);
    setAddress(next, { replace: true, preventScrollReset: true });
  }

  return [choices, change] as const;
}
