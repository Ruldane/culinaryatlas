import { expect, test } from 'vitest';

import { addDays, daysBetween, formatDay, formatWeekday, isDay, weekOf } from './days';

test('a week goes from Monday to Sunday, across the years', () => {
  const week = weekOf('2027-01-01');

  expect([week[0], week[6]]).toEqual(['2026-12-28', '2027-01-03']);
  expect(weekOf('2027-01-03')).toEqual(week);
  expect(weekOf('2027-01-04')[0]).toBe('2027-01-04');
});

test('days are counted across a change of clocks', () => {
  expect(addDays('2027-03-27', 2)).toBe('2027-03-29');
  expect(daysBetween('2027-03-27', '2027-03-29')).toBe(2);
  expect(daysBetween('2027-01-04', '2027-01-01')).toBe(-3);
});

test('only real days are accepted from an address', () => {
  expect(isDay('2027-02-28')).toBe(true);
  expect([null, '2027-02-30', 'monday', '2027-1-1'].some(isDay)).toBe(false);
});

test('a day is written in words', () => {
  expect([formatWeekday('2027-01-04'), formatDay('2027-01-04')]).toEqual(['Monday', 'January 4']);
});
