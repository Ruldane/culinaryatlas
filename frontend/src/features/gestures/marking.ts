import type { Gesture } from '@/lib/api';

type Known = Pick<Gesture, 'id' | 'words'>;

/** A part of a text, with the gesture that its words name. */
export interface Part {
  text: string;
  gesture?: string;
}

const escape = (word: string) => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Find the gestures that a step names. Each one is marked once, at its first word. */
export function markGestures(text: string, gestures: readonly Known[]): Part[] {
  const owners = new Map(gestures.flatMap(({ id, words }) => words.map((word) => [word, id])));
  if (owners.size === 0) return [{ text }];
  // The longest first: "over simmering water" is a water bath, not a simmer.
  const words = [...owners.keys()].sort((one, other) => other.length - one.length);
  const pattern = new RegExp(`(?<!\\p{L})(?:${words.map(escape).join('|')})(?!\\p{L})`, 'giu');
  const parts: Part[] = [];
  const seen = new Set<string>();
  let end = 0;
  for (const { 0: word, index } of text.matchAll(pattern)) {
    const gesture = owners.get(word.toLowerCase());
    if (!gesture || seen.has(gesture)) continue;
    seen.add(gesture);
    if (index > end) parts.push({ text: text.slice(end, index) });
    parts.push({ text: word, gesture });
    end = index + word.length;
  }
  if (end < text.length) parts.push({ text: text.slice(end) });
  return parts;
}
