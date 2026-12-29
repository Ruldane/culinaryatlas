import { useEffect, useRef, useState } from 'react';

/** The server takes 5 MB: two minutes stay far under it. */
export const LONGEST = 120;

type State = 'idle' | 'recording' | 'refused';

/** Tell whether this browser can record a voice. */
export function canRecord(): boolean {
  return typeof MediaRecorder !== 'undefined' && 'mediaDevices' in navigator;
}

/** Record a voice. Nothing leaves the browser here. */
export function useRecorder(onVoice: (voice: Blob) => void) {
  const [state, setState] = useState<State>('idle');
  const [seconds, setSeconds] = useState(0);
  const recorder = useRef<MediaRecorder>(null);
  const gone = useRef(false);

  useEffect(() => {
    if (state !== 'recording') return;
    const clock = setInterval(() => {
      setSeconds((past) => past + 1);
    }, 1000);
    return () => {
      clearInterval(clock);
    };
  }, [state]);

  useEffect(() => {
    if (seconds >= LONGEST) recorder.current?.stop();
  }, [seconds]);

  // The microphone closes with the page.
  useEffect(() => {
    gone.current = false;
    return () => {
      gone.current = true;
      if (recorder.current?.state === 'recording') recorder.current.stop();
    };
  }, []);

  async function start() {
    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      setState('refused');
      return;
    }
    const parts: Blob[] = [];
    const machine = new MediaRecorder(stream, { audioBitsPerSecond: 64_000 });
    machine.ondataavailable = ({ data }) => parts.push(data);
    machine.onstop = () => {
      stream.getTracks().forEach((track) => {
        track.stop();
      });
      if (gone.current) return;
      setState('idle');
      onVoice(new Blob(parts, { type: machine.mimeType }));
    };
    recorder.current = machine;
    if (gone.current) {
      stream.getTracks().forEach((track) => {
        track.stop();
      });
      return;
    }
    machine.start();
    setSeconds(0);
    setState('recording');
  }

  return { state, seconds, start, stop: () => recorder.current?.stop() };
}
