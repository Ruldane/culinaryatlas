import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const PASSWORD = 'plum tart at noon';

function heading() {
  return screen.findByRole('heading', { level: 1 });
}

test('registration without an invitation explains that it is closed', async () => {
  renderApp('/register');

  expect(await heading()).toHaveTextContent('By invitation only');
  expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
});

test('an invitation opens the form, which sends the token of the link', async () => {
  let sent: unknown;
  server.use(
    http.post('*/api/v1/auth/register', async ({ request }) => {
      sent = await request.json();
      return HttpResponse.json(null, { status: 201 });
    }),
  );
  renderApp('/register#invitation=abc');

  await userEvent.type(await screen.findByLabelText('Name to display'), 'Ada');
  await userEvent.type(screen.getByLabelText('Public name'), 'ada');
  await userEvent.type(screen.getByLabelText('Email address'), 'ada@example.com');
  await userEvent.type(screen.getByLabelText('Password'), PASSWORD);
  await userEvent.click(screen.getByRole('button', { name: 'Create my account' }));

  await waitFor(async () => {
    expect(await heading()).toHaveTextContent('Check your inbox');
  });
  expect(sent).toEqual({
    invitation: 'abc',
    email: 'ada@example.com',
    password: PASSWORD,
    handle: 'ada',
    display_name: 'Ada',
  });
});

test('a refused field is marked and explained, and what was typed stays', async () => {
  server.use(
    http.post('*/api/v1/auth/register', () => refusal(422, 'invalid_request', ['body.handle'])),
  );
  renderApp('/register#invitation=abc');
  const handle = await screen.findByLabelText('Public name');
  await userEvent.type(screen.getByLabelText('Name to display'), 'Ada');
  await userEvent.type(handle, 'admin');
  await userEvent.type(screen.getByLabelText('Email address'), 'ada@example.com');
  await userEvent.type(screen.getByLabelText('Password'), PASSWORD);
  await userEvent.click(screen.getByRole('button', { name: 'Create my account' }));

  const problem = await screen.findByRole('alert');
  expect(problem).toHaveTextContent('Check the marked fields.');
  expect(problem).toHaveFocus();
  expect(handle).toBeInvalid();
  expect(handle).toHaveAccessibleDescription(/A few names are reserved/);
  expect(handle).toHaveValue('admin');
});

test('signing in returns to the page that asked for it', async () => {
  server.use(
    http.post('*/api/v1/auth/login', () => HttpResponse.json({ user: ada, csrf_token: 'csrf-1' })),
  );
  renderApp('/account');

  await userEvent.type(await screen.findByLabelText('Email address'), 'ada@example.com');
  await userEvent.type(screen.getByLabelText('Password'), PASSWORD);
  await userEvent.click(screen.getByRole('button', { name: 'Sign in' }));

  await waitFor(async () => {
    expect(await heading()).toHaveTextContent('Your account');
  });
  expect(screen.getByRole('link', { name: 'Ada' })).toHaveAttribute('href', '/account');
});

test.each([
  ['credentials_invalid', 401, {}, 'The address or the password is wrong.'],
  ['rate_limited', 429, { 'Retry-After': '610' }, 'Too many attempts. Try again in 11 min.'],
  ['a_new_code', 400, {}, 'Something went wrong on our side. Please try again.'],
])('a refusal %s is explained in our own words', async (code, status, headers, text) => {
  server.use(http.post('*/api/v1/auth/login', () => refusal(status, code, undefined, headers)));
  renderApp('/sign-in');

  await userEvent.type(await screen.findByLabelText('Email address'), 'ada@example.com');
  await userEvent.type(screen.getByLabelText('Password'), 'wrong');
  await userEvent.click(screen.getByRole('button', { name: 'Sign in' }));

  expect(await screen.findByRole('alert')).toHaveTextContent(text);
});

test('a lost connection is not presented as a mistake of the person', async () => {
  server.use(http.post('*/api/v1/auth/recover', () => HttpResponse.error()));
  renderApp('/recover');

  await userEvent.type(await screen.findByLabelText('Email address'), 'ada@example.com');
  await userEvent.click(screen.getByRole('button', { name: 'Send the link' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('cannot be reached');
});

test('opening the email link uses nothing: the button does', async () => {
  const used: unknown[] = [];
  server.use(
    http.post('*/api/v1/auth/verify', async ({ request }) => {
      used.push(await request.json());
      return new HttpResponse(null, { status: 204 });
    }),
  );
  renderApp('/verify-email#token=xyz');
  const button = await screen.findByRole('button', { name: 'Confirm my address' });
  expect(used).toEqual([]);

  await userEvent.click(button);

  await waitFor(async () => {
    expect(await heading()).toHaveTextContent('Address confirmed');
  });
  expect(used).toEqual([{ token: 'xyz' }]);
});

test('an email link without its token offers a new one', async () => {
  renderApp('/reset-password');

  expect(await heading()).toHaveTextContent('This link is incomplete');
  expect(screen.getByRole('link', { name: 'I forgot my password' })).toBeInTheDocument();
});

test('saving the profile carries the token of the session', async () => {
  signedInAs(ada);
  let request: Request | undefined;
  server.use(
    http.patch('*/api/v1/me', async (call) => {
      request = call.request.clone();
      return HttpResponse.json({ ...ada, ...((await call.request.json()) as object) });
    }),
  );
  renderApp('/account');

  await userEvent.type(await screen.findByLabelText('About you'), 'Soups.');
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));

  expect(await screen.findByText('Saved.')).toBeInTheDocument();
  expect(request?.headers.get('x-csrf-token')).toBe('csrf-1');
  expect(await request?.json()).toEqual({ display_name: 'Ada', biography: 'Soups.' });
});

test('signing out removes the account from the screen', async () => {
  signedInAs(ada);
  server.use(http.post('*/api/v1/auth/logout', () => new HttpResponse(null, { status: 204 })));
  renderApp('/account');

  await userEvent.click(await screen.findByRole('button', { name: 'Sign out' }));

  expect(await screen.findByRole('link', { name: 'Sign in' })).toBeInTheDocument();
  expect(screen.queryByText(/ada@example.com/)).not.toBeInTheDocument();
});

test('a member cannot open the invitations', async () => {
  signedInAs(ada);
  renderApp('/admin/invitations');

  expect(await heading()).toHaveTextContent('Reserved for administrators');
});

test('an administrator creates a link and sees who used the others', async () => {
  signedInAs({ ...ada, role: 'administrator' });
  const day = '2026-01-05T10:00:00Z';
  const items = [
    { id: '1', created_at: day, expires_at: '2999-01-12T10:00:00Z', used_by: null },
    { id: '2', created_at: day, expires_at: day, used_by: 'grace' },
    { id: '3', created_at: day, expires_at: day, used_by: null },
  ];
  server.use(
    http.get('*/api/v1/admin/invitations', () => HttpResponse.json({ items })),
    http.post('*/api/v1/admin/invitations', () =>
      HttpResponse.json({ link: 'http://site/register#invitation=new' }, { status: 201 }),
    ),
  );
  renderApp('/admin/invitations');

  expect(await screen.findByText('Used by grace')).toBeInTheDocument();
  expect(screen.getByText('Works until Jan 12, 2999')).toBeInTheDocument();
  expect(screen.getByText('Expired')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Create a link' }));
  expect(await screen.findByText('http://site/register#invitation=new')).toBeInTheDocument();
});

test('the public page shows a person, or says that nobody has this name', async () => {
  server.use(
    http.get('*/api/v1/profiles/:handle', ({ params }) =>
      params.handle === 'ada'
        ? HttpResponse.json({ handle: 'ada', display_name: 'Ada', biography: 'Soups.' })
        : refusal(404, 'not_found'),
    ),
  );
  const first = renderApp('/cooks/ada');
  expect(await screen.findByText('Soups.')).toBeInTheDocument();
  expect(document.title).toBe('Ada · Culinary Atlas');
  first.unmount();

  renderApp('/cooks/nobody');
  expect(await screen.findByText('Nobody by that name')).toBeInTheDocument();
});

test('the cover of the welcome table looks away from a password', async () => {
  const { container } = renderApp('/login');
  const password = await screen.findByLabelText('Password');
  const scene = () => container.querySelector('[data-secret]');
  await userEvent.type(screen.getByLabelText('Email address'), 'ada@example.com');
  expect(container.querySelectorAll('[data-served="true"]')).toHaveLength(5);
  expect(scene()).toHaveAttribute('data-secret', 'false');

  await userEvent.click(password);

  expect(scene()).toHaveAttribute('data-secret', 'true');
});
