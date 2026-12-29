import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

import { HowItWorks } from './HowItWorks';
import { TOOLS } from './tools';

const RESULT = /Nothing enters your week before you say yes/;

test('the help of a tool opens and closes with the keyboard', async () => {
  render(<HowItWorks tool="waste" />);
  const button = screen.getByRole('button', { name: 'How it works' });
  expect(button).toHaveAttribute('aria-expanded', 'false');

  await userEvent.tab();
  await userEvent.keyboard('{Enter}');
  expect(button).toHaveAttribute('aria-expanded', 'true');
  expect(screen.getByText(RESULT)).toBeInTheDocument();

  await userEvent.keyboard('{Escape}');
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();
  expect(button).toHaveFocus();
});

test('a mouse shows it in passing, and a click keeps it', async () => {
  render(<HowItWorks tool="waste" />);
  const button = screen.getByRole('button', { name: 'How it works' });

  await userEvent.hover(button);
  expect(screen.getByText(RESULT)).toBeInTheDocument();
  await userEvent.hover(screen.getByText(RESULT));
  expect(screen.getByText(RESULT)).toBeInTheDocument();
  await userEvent.unhover(screen.getByText(RESULT));
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();

  await userEvent.click(button);
  await userEvent.unhover(button);
  expect(screen.getByText(RESULT)).toBeInTheDocument();
});

test.each(Object.entries(TOOLS))('the tool %s explains itself', async (_tool, path) => {
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/me/preferences', () =>
      HttpResponse.json({
        excluded_groups: [],
        excluded_foods: [],
        household_size: null,
        appliances: [],
      }),
    ),
  );
  renderApp(path);

  expect(await screen.findByRole('button', { name: 'How it works' })).toBeInTheDocument();
});
