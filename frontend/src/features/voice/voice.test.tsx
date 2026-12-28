import { act, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import type { Recognition } from './speech';
import { readCommand } from './speech';
import { VoiceControls } from './VoiceControls';

class FakeRecognition implements Recognition {
  static last: FakeRecognition | undefined;
  lang = '';
  continuous = false;
  onresult: Recognition['onresult'] = null;
  onend: Recognition['onend'] = null;
  onerror: Recognition['onerror'] = null;
  start = vi.fn();
  abort = vi.fn();

  constructor() {
    FakeRecognition.last = this;
  }

  hear(transcript: string) {
    act(() => this.onresult?.({ resultIndex: 0, results: [[{ transcript }]] }));
  }
}

const spoken: string[] = [];
const cancel = vi.fn();

beforeEach(() => {
  spoken.length = 0;
  FakeRecognition.last = undefined;
  vi.stubGlobal(
    'SpeechSynthesisUtterance',
    class {
      lang = '';
      constructor(readonly text: string) {}
    },
  );
  vi.stubGlobal('speechSynthesis', {
    cancel,
    speak: ({ lang, text }: { lang: string; text: string }) => spoken.push(`${lang}: ${text}`),
  });
  vi.stubGlobal('webkitSpeechRecognition', FakeRecognition);
});
afterEach(() => {
  vi.unstubAllGlobals();
});

async function listen() {
  await userEvent.click(screen.getByRole('button', { name: 'Listen to my voice' }));
  // The person reads where the sound may go, before the microphone opens.
  expect(FakeRecognition.last).toBeUndefined();
  expect(screen.getByText(/may send what it hears/)).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Start listening' }));
  const recognition = FakeRecognition.last;
  if (!recognition) throw new Error('nothing listens');
  return recognition;
}

test('only a phrase that is a command counts', () => {
  expect(['Next.', ' go back', 'repeat', 'STOP'].map(readCommand)).toEqual([
    'next',
    'back',
    'repeat',
    'stop',
  ]);
  expect(readCommand('who is next at the table')).toBeNull();
  expect(readCommand('')).toBeNull();
});

test('the steps are read aloud, and silence follows', async () => {
  const { rerender } = render(<VoiceControls text="Boil." lang="en" onMove={vi.fn()} />);
  expect(spoken).toEqual([]);

  await userEvent.click(screen.getByRole('button', { name: 'Read the steps aloud' }));
  rerender(<VoiceControls text="Servez." lang="fr" onMove={vi.fn()} />);
  expect(spoken).toEqual(['en: Boil.', 'fr: Servez.']);

  cancel.mockClear();
  await userEvent.click(screen.getByRole('button', { name: 'Read the steps aloud' }));
  expect(cancel).toHaveBeenCalled();
  expect(spoken).toHaveLength(2);
});

test('the voice changes the step, repeats and stops', async () => {
  const onMove = vi.fn();
  const { unmount } = render(<VoiceControls text="Boil." lang="en" onMove={onMove} />);
  const recognition = await listen();
  expect(recognition.start).toHaveBeenCalledOnce();

  recognition.hear('next');
  recognition.hear('and then what');
  recognition.hear('back');
  recognition.hear('repeat');

  expect(onMove.mock.calls).toEqual([[1], [-1]]);
  expect(spoken).toEqual(['en: Boil.']);
  expect(screen.getByText('Heard: repeat')).toBeInTheDocument();

  // The browser stops by itself after a while.
  recognition.onend?.();
  expect(recognition.start).toHaveBeenCalledTimes(2);

  recognition.hear('stop');
  expect(recognition.abort).toHaveBeenCalled();
  expect(screen.getByRole('button', { name: 'Listen to my voice' })).toBeInTheDocument();
  unmount();
});

test('leaving the page closes the microphone', async () => {
  const { unmount } = render(<VoiceControls text="Boil." lang="en" onMove={vi.fn()} />);
  const recognition = await listen();

  unmount();

  expect(recognition.abort).toHaveBeenCalled();
  expect(recognition.onend).toBeNull();
});

test('a refused microphone is explained, and silence is not an error', async () => {
  render(<VoiceControls text="Boil." lang="en" onMove={vi.fn()} />);
  const recognition = await listen();

  act(() => recognition.onerror?.({ error: 'no-speech' }));
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  act(() => recognition.onerror?.({ error: 'not-allowed' }));

  expect(screen.getByRole('alert')).toHaveTextContent('The microphone is not allowed.');
  expect(screen.getByRole('button', { name: 'Listen to my voice' })).toBeInTheDocument();
});

test('a browser without voice says so', () => {
  vi.unstubAllGlobals();
  render(<VoiceControls text="Boil." lang="en" onMove={vi.fn()} />);

  expect(screen.getByText('This browser cannot read aloud.')).toBeInTheDocument();
  expect(screen.getByText(/This browser cannot listen/)).toBeInTheDocument();
});
