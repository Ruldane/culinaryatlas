import type { DraftContent, DraftIngredient, DraftPhoto, DraftTerm } from '@/lib/api';

/** What the boxes of the editor hold. An empty box is an empty text, never a zero. */
export interface DraftValues {
  title: string;
  description: string;
  servings: string;
  prep_minutes: string;
  cook_minutes: string;
  total_minutes: string;
  difficulty: string;
  countries: { code: string }[];
  terms: Required<DraftTerm>[];
  ingredients: LineValues[];
  steps: { instruction: string; minutes: string }[];
  photo: Required<DraftPhoto> | null;
}

export type LineValues = Record<'quantity' | 'unit' | 'name' | 'note' | 'section', string>;

export const EMPTY_LINE: LineValues = { quantity: '', unit: '', name: '', note: '', section: '' };
export const EMPTY_STEP = { instruction: '', minutes: '' };

export const UNITS = [
  'g',
  'kg',
  'ml',
  'l',
  'tsp',
  'tbsp',
  'cup',
  'oz',
  'lb',
  'clove',
  'slice',
  'sprig',
  'bunch',
  'can',
] as const;

function write(value: number | null | undefined): string {
  return value ? String(value) : '';
}

/** Read a box of the form. What is not a number stays out, and the server says what misses. */
function read(value: string): number | null {
  const number = Math.round(Number(value.replace(',', '.')));
  return Number.isFinite(number) && number > 0 ? number : null;
}

export function toForm(content: DraftContent): DraftValues {
  const { ingredients = [], steps = [], photo } = content;
  return {
    title: content.title ?? '',
    description: content.description ?? '',
    servings: write(content.servings),
    prep_minutes: write(content.prep_minutes),
    cook_minutes: write(content.cook_minutes),
    total_minutes: write(content.total_minutes),
    difficulty: content.difficulty ?? '',
    countries: (content.countries ?? []).map((code) => ({ code })),
    terms: (content.terms ?? []).map((term) => ({
      kind: term.kind ?? 'specialty',
      name: term.name ?? '',
      country: term.country ?? null,
    })),
    // One empty line invites to write.
    ingredients: ingredients.length
      ? ingredients.map((line) => ({ ...EMPTY_LINE, ...line, unit: line.unit ?? '' }))
      : [EMPTY_LINE],
    steps: steps.length
      ? steps.map((step) => ({
          instruction: step.instruction ?? '',
          minutes: step.duration_seconds
            ? String(Number((step.duration_seconds / 60).toFixed(2)))
            : '',
        }))
      : [EMPTY_STEP],
    photo: photo ? { ...emptyPhoto(photo.media_id), ...photo } : null,
  };
}

export function emptyPhoto(media_id: string): Required<DraftPhoto> {
  return {
    media_id,
    alt_text: '',
    rights: 'own',
    attribution: '',
    license: '',
    license_url: '',
    source_url: '',
  };
}

const isWritten = (row: object) => Object.values(row).some((value) => value !== '');

export function toContent(values: DraftValues): DraftContent {
  return {
    title: values.title,
    description: values.description,
    servings: read(values.servings),
    prep_minutes: read(values.prep_minutes),
    cook_minutes: read(values.cook_minutes),
    total_minutes: read(values.total_minutes),
    difficulty: (values.difficulty || null) as DraftContent['difficulty'],
    countries: values.countries.map(({ code }) => code),
    terms: values.terms.filter(({ name }) => name.trim()),
    ingredients: values.ingredients.filter(isWritten).map((line) => ({
      ...line,
      unit: (line.unit || null) as DraftIngredient['unit'],
    })),
    steps: values.steps.filter(isWritten).map(({ instruction, minutes }) => {
      const seconds = Math.round(Number(minutes.replace(',', '.')) * 60);
      return { instruction, duration_seconds: seconds > 0 ? seconds : null };
    }),
    photo: values.photo,
  };
}
