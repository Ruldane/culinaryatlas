import { useEffect, useEffectEvent, useState } from 'react';

import { language } from '@/i18n';

import { type Command, findRecognition, readCommand } from './speech';

export type ListeningError = 'not_allowed' | 'failed';

/** Listen for commands while `on`. It stops with the page, and never starts by itself. */
export function useListening(onCommand: (command: Command) => void) {
  const [on, setOn] = useState(false);
  const [heard, setHeard] = useState('');
  const [error, setError] = useState<ListeningError | null>(null);

  const hear = useEffectEvent((words: string) => {
    setHeard(words);
    const command = readCommand(words);
    if (command === 'stop') setOn(false);
    if (command) onCommand(command);
  });

  useEffect(() => {
    const Recognizer = findRecognition();
    if (!on || !Recognizer) return;
    const recognition = new Recognizer();
    recognition.lang = language;
    recognition.continuous = true;
    recognition.onresult = ({ resultIndex, results }) => {
      hear(results[resultIndex]?.[0]?.transcript ?? '');
    };
    recognition.onerror = ({ error: reason }) => {
      // Silence is normal in a kitchen.
      if (reason === 'no-speech' || reason === 'aborted') return;
      setError(/not-allowed/.test(reason) ? 'not_allowed' : 'failed');
      setOn(false);
    };
    // Browsers stop after a while. Start again until the person stops.
    recognition.onend = () => {
      recognition.start();
    };
    recognition.start();
    return () => {
      recognition.onend = null;
      recognition.onresult = null;
      recognition.abort();
    };
  }, [on]);

  return {
    supported: findRecognition() !== undefined,
    on,
    heard,
    error,
    start: () => {
      setError(null);
      setHeard('');
      setOn(true);
    },
    stop: () => {
      setOn(false);
    },
  };
}
