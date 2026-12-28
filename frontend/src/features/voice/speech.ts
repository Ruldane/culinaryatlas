/** The voice of the browser, both ways. Nothing here talks to our server. */
import { type Language, type MessageKey, t } from '@/i18n';

export type Command = 'next' | 'back' | 'repeat' | 'stop';

const COMMANDS: readonly Command[] = ['next', 'back', 'repeat', 'stop'];

/** The part of the standard that is used here. Chrome still gives it an old name. */
export interface Recognition {
  lang: string;
  continuous: boolean;
  onresult: ((event: RecognitionResult) => void) | null;
  onend: (() => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  start: () => void;
  abort: () => void;
}

export interface RecognitionResult {
  resultIndex: number;
  results: ArrayLike<ArrayLike<{ transcript: string }>>;
}

type RecognitionMaker = new () => Recognition;

export function findRecognition(): RecognitionMaker | undefined {
  const browser = window as unknown as Record<string, RecognitionMaker | undefined>;
  return browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
}

export const canSpeak = () => 'speechSynthesis' in window;

export function speak(text: string, lang: Language): void {
  if (!canSpeak()) return;
  const words = new SpeechSynthesisUtterance(text);
  words.lang = lang;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(words);
}

export function silence(): void {
  if (canSpeak()) window.speechSynthesis.cancel();
}

/**
 * Find the command in what was heard. Only a phrase that is exactly a command counts, so a
 * conversation in the kitchen, or the step being read aloud, does not turn the page.
 */
export function readCommand(heard: string): Command | null {
  const words = heard
    .toLowerCase()
    .replace(/[.,!?]/g, '')
    .trim();
  const find = (command: Command) =>
    t(`voice.commands.${command}` satisfies MessageKey)
      .split(', ')
      .includes(words);
  return COMMANDS.find(find) ?? null;
}
