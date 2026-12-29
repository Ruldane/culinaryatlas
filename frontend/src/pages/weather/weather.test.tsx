import { fireEvent, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { server } from '@/test/server';

test('the weather of the person finds the countries that know it', async () => {
  const asked: string[] = [];
  server.use(
    http.get('*/api/v1/weather', ({ request }) => {
      const query = new URL(request.url).searchParams;
      asked.push(query.toString());
      const snow = query.get('sky') === 'snow';
      return HttpResponse.json({
        countries: [
          {
            ...(snow ? { code: 'NO', name: 'Norway' } : { code: 'GB', name: 'United Kingdom' }),
            temperature: snow ? -6 : 7,
            rain: 107,
            recipes: [tagineSummary],
          },
        ],
        source: 'CRU TS.',
        credit: 'Climatic Research Unit',
        license: 'https://example.org/odbl',
      });
    }),
  );
  renderApp('/weather?t=7&sky=rain&month=11');

  expect(await screen.findByText('In November: 7 °C and 107 mm of rain.')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('radio', { name: 'Snow' }));
  fireEvent.change(screen.getByRole('slider', { name: 'Temperature' }), {
    target: { value: '-5' },
  });

  expect(await screen.findByRole('heading', { name: 'Norway' })).toBeInTheDocument();
  expect(await screen.findByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  expect(asked).toContain('temperature=-5&sky=snow&month=11');
  expect(screen.getByText(/Climatic Research Unit/)).toBeInTheDocument();
});
