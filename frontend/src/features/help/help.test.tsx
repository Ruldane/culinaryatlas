import { fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

import { DoorHelp } from './DoorHelp';
import { TOOLS } from './tools';

beforeEach(() => {
  localStorage.clear();
});

const RESULT = /Nothing enters your week before you say yes/;

function renderDoor() {
  render(<DoorHelp tool="waste" name="Nothing wasted" />);
  return screen.getByRole('button', { name: 'How it works: Nothing wasted' });
}

test('the help of a door waits to be asked, and works with the keyboard', async () => {
  const button = renderDoor();
  expect(button).toHaveAttribute('aria-expanded', 'false');
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();

  await userEvent.tab();
  await userEvent.keyboard('{Enter}');
  expect(button).toHaveAttribute('aria-expanded', 'true');
  expect(screen.getByText(RESULT)).toBeInTheDocument();

  await userEvent.keyboard('{Escape}');
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();
  expect(button).toHaveFocus();
});

test('a mouse shows it in passing, and a click keeps it', async () => {
  const button = renderDoor();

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

test('a page that slides under a mouse at rest opens nothing', async () => {
  const button = renderDoor();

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
  const button = renderDoor();
  fireEvent.pointerMove(button, { pointerType: 'mouse' });
  fireEvent.pointerMove(screen.getByText(RESULT), { pointerType: 'mouse' });

  // The words vanish under the mouse: no browser says that it left them.
  await userEvent.keyboard('{Escape}');
  expect(screen.queryByText(RESULT)).not.toBeInTheDocument();

  fireEvent.pointerMove(button, { pointerType: 'mouse' });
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

  const button = await screen.findByRole('button', { name: 'How it works' });
  expect(button).toHaveAttribute('aria-expanded', 'true');
  expect(screen.getByText('What it does')).toBeInTheDocument();
});

const HIDES = 'It hides the name of a recipe, and you find it.';

test('a tool explains itself until the person has understood, then waits', async () => {
  signedInAs(ada);
  const { unmount } = renderApp('/ghost');
  expect(await screen.findByText(HIDES)).toBeInTheDocument();
  unmount();
  const again = renderApp('/ghost');
  expect(await screen.findByText(HIDES)).toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: 'Got it' }));

  expect(screen.queryByText(HIDES)).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'How it works' })).toHaveFocus();
  again.unmount();
  const later = renderApp('/ghost');
  await userEvent.click(await screen.findByRole('button', { name: 'How it works' }));
  expect(screen.getByText(HIDES)).toBeInTheDocument();
  await userEvent.keyboard('{Escape}');
  expect(screen.queryByText(HIDES)).not.toBeInTheDocument();
  later.unmount();
  // Each tool is new once.
  renderApp('/weather');
  expect(await screen.findByRole('button', { name: 'Got it' })).toBeInTheDocument();
});
