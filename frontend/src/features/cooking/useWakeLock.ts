import { useEffect, useState } from 'react';

/** Keep the screen on while the page is open. Return whether the browser agreed. */
export function useWakeLock(): boolean {
  const [awake, setAwake] = useState(false);
  useEffect(() => {
    // Old browsers do not have it, whatever the types say.
    const wakeLock = (navigator as Partial<Navigator>).wakeLock;
    if (!wakeLock) return;
    let lock: WakeLockSentinel | undefined;
    let left = false;
    const request = async () => {
      if (document.visibilityState !== 'visible') return;
      try {
        lock = await wakeLock.request('screen');
        if (left) await lock.release();
        else setAwake(true);
      } catch {
        // Refused, for example when the battery is low. Cooking works without it.
        setAwake(false);
      }
    };
    const onVisible = () => void request();
    void request();
    // The browser takes the lock back each time the page is hidden.
    document.addEventListener('visibilitychange', onVisible);
    return () => {
      left = true;
      document.removeEventListener('visibilitychange', onVisible);
      void lock?.release();
    };
  }, []);
  return awake;
}
