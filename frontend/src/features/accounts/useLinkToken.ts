import { useState } from 'react';
import { useLocation } from 'react-router';

/**
 * Read the secret of a link, such as `#token=…`. It stands after the `#`, so the browser
 * never sends it to the web server by itself.
 */
export function useLinkToken(name: 'token' | 'invitation'): string | null {
  const { hash } = useLocation();
  const [token] = useState(() => new URLSearchParams(hash.slice(1)).get(name));
  return token;
}
