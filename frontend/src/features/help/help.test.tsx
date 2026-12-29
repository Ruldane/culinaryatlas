import { fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

import { HowItWorks } from './HowItWorks';
import { TOOLS } from './tools';

beforeEach(() => {
  localStorage.clear();
});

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

const HIDES = 'It hides the name of a recipe, and you find it.';

test('a wonder explains itself when it opens, until the person has understood', async () => {
  const { unmount } = render(<HowItWorks tool="ghosts" />);
  expect(screen.getByText(HIDES)).toBeInTheDocument();
  unmount();
  const again = render(<HowItWorks tool="ghosts" />);
  expect(screen.getByText(HIDES)).toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: 'Got it' }));

  expect(screen.queryByText(HIDES)).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'How it works' })).toHaveFocus();
  again.unmount();
  const later = render(<HowItWorks tool="ghosts" />);
  expect(screen.queryByText(HIDES)).not.toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'How it works' }));
  expect(screen.getByText(HIDES)).toBeInTheDocument();
  later.unmount();
  // Each wonder is new once.
  render(<HowItWorks tool="weather" />);
  expect(screen.getByRole('button', { name: 'Got it' })).toBeInTheDocument();
});

test('on a door the help waits to be asked', () => {
  render(<HowItWorks tool="ghosts" door="The ghost recipe" />);

  expect(screen.queryByText(HIDES)).not.toBeInTheDocument();
});

test('a page that slides under a mouse at rest opens nothing', async () => {
  render(<HowItWorks tool="waste" />);
  const button = screen.getByRole('button', { name: 'How it works' });

  fireEvent.pointerOver(button, { pointerType: 'mouse' });
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();

  fireEvent.pointerMove(button, { pointerType: 'mouse' });
  expect(screen.getByText(RESULT)).toBeInTheDocument();

  // Once put away, it stays away until the mouse leaves and comes back.
  await userEvent.keyboard('{Escape}');
  fireEvent.pointerMove(button, { pointerType: 'mouse' });
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();
});

test('put away from under the mouse, it opens again at the next visit', async () => {
  render(<HowItWorks tool="waste" />);
  const button = screen.getByRole('button', { name: 'How it works' });
  fireEvent.pointerMove(button, { pointerType: 'mouse' });
  fireEvent.pointerMove(screen.getByText(RESULT), { pointerType: 'mouse' });

  // The words vanish under the mouse: no browser says that it left them.
  await userEvent.keyboard('{Escape}');
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();

  fireEvent.pointerMove(button, { pointerType: 'mouse' });
  expect(screen.getByText(RESULT)).toBeInTheDocument();
});
