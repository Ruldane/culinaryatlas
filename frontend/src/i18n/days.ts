/** Days without a time, written "2027-01-04", in the calendar of the reader. */
import { language } from '@/i18n';

export function toDay(date: Date): string {
  const [month, day] = [date.getMonth() + 1, date.getDate()];
  return [date.getFullYear(), String(month).padStart(2, '0'), String(day).padStart(2, '0')].join(
    '-',
  );
}

export function today(): string {
  return toDay(new Date());
}

function toDate(day: string): Date {
  const [year = 0, month = 1, date = 1] = day.split('-').map(Number);
  return new Date(year, month - 1, date);
}

export function isDay(text: string | null): text is string {
  return text !== null && /^\d{4}-\d{2}-\d{2}$/.test(text) && toDay(toDate(text)) === text;
}

export function addDays(day: string, count: number): string {
  const date = toDate(day);
  date.setDate(date.getDate() + count);
  return toDay(date);
}

/** Return the seven days of the week that holds this day, from Monday. */
export function weekOf(day: string): string[] {
  const monday = addDays(day, -((toDate(day).getDay() + 6) % 7));
  return Array.from({ length: 7 }, (_, index) => addDays(monday, index));
}

/** Count the days from one to the other. */
export function daysBetween(from: string, to: string): number {
  return Math.round((toDate(to).getTime() - toDate(from).getTime()) / 86_400_000);
}

export function formatDay(day: string): string {
  return new Intl.DateTimeFormat(language, { day: 'numeric', month: 'long' }).format(toDate(day));
}

/** Write a day that can be years away. */
export function formatLongDay(day: string): string {
  return new Intl.DateTimeFormat(language, { dateStyle: 'long' }).format(toDate(day));
}

export function formatWeekday(day: string): string {
  return new Intl.DateTimeFormat(language, { weekday: 'long' }).format(toDate(day));
}
