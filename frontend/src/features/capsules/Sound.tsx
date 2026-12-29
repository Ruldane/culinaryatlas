import { useEffect, useRef } from 'react';

interface SoundProps {
  voice: Blob;
  label: string;
}

/** A recording that is already in the browser. */
export function Sound({ voice, label }: SoundProps) {
  const player = useRef<HTMLAudioElement>(null);
  useEffect(() => {
    const address = URL.createObjectURL(voice);
    if (player.current) player.current.src = address;
    return () => {
      URL.revokeObjectURL(address);
    };
  }, [voice]);
  // A voice that a person recorded has no captions: their written words stand next to it.
  // eslint-disable-next-line jsx-a11y/media-has-caption
  return <audio ref={player} controls aria-label={label} />;
}
