import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test, vi } from 'vitest';

import { saveFile } from '@/lib/download';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs, visitor } from '@/test/server';

vi.mock('@/lib/download', () => ({ saveFile: vi.fn() }));

const PASSWORD = 'plum tart at noon';
const SETUP = { secret: 'GEZDGNBVGY3TQOJQ', address: 'otpauth://totp/x?secret=GEZDGNBVGY3TQOJQ' };

beforeEach(() => {
  signedInAs(ada);
});

function heading() {
  return screen.findByRole('heading', { level: 1 });
}

/** Remember the bodies that a route receives. */
function record(path: string, answer: () => Response) {
  const bodies: unknown[] = [];
  server.use(
    http.post(`*/api/v1${path}`, async ({ request }) => {
      bodies.push(await request.json());
      return answer();
    }),
  );
  return bodies;
}

test('signing in asks for the code only after the right password', async () => {
  server.use(http.get('*/api/v1/auth/session', () => HttpResponse.json(visitor)));
  const bodies = record('/auth/login', () =>
    bodies.length === 1
      ? refusal(401, 'code_required')
      : HttpResponse.json({ user: ada, csrf_token: 'csrf-1' }),
  );
  renderApp('/sign-in');

  await userEvent.type(await screen.findByLabelText('Email address'), ada.email);
  await userEvent.type(screen.getByLabelText('Password'), PASSWORD);
  expect(screen.queryByLabelText('Code')).not.toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Sign in' }));

  const code = await screen.findByLabelText('Code');
  expect(code).toHaveFocus();
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  await userEvent.type(code, '123456{Enter}');

  await waitFor(async () => {
    expect(await heading()).toHaveTextContent('Your account');
  });
  expect(bodies[1]).toEqual({ email: ada.email, password: PASSWORD, code: '123456' });
});

test('the second proof is set up with a picture or a key, and gives recovery codes', async () => {
  record('/me/second-factor', () => HttpResponse.json(SETUP));
  const confirmed = record('/me/second-factor/confirm', () => {
    signedInAs({ ...ada, second_factor: true });
    return HttpResponse.json({ codes: ['aaaa-bbbb-cccc-dddd', 'eeee-ffff-gggg-hhhh'] });
  });
  renderApp('/account/security');

  await userEvent.type(await screen.findByLabelText('Password'), PASSWORD);
  await userEvent.click(screen.getByRole('button', { name: 'Set it up' }));
  expect(await screen.findByRole('img', { name: /QR code/ })).toBeInTheDocument();
  expect(screen.getByText(SETUP.secret)).toBeInTheDocument();
  await userEvent.type(screen.getByLabelText('Code'), '123456');
  await userEvent.click(screen.getByRole('button', { name: 'Turn it on' }));

  expect(await screen.findByText('aaaa-bbbb-cccc-dddd')).toBeInTheDocument();
  expect(confirmed).toEqual([{ code: '123456' }]);
  await userEvent.click(screen.getByRole('button', { name: 'I have kept them' }));
  expect(await screen.findByText(/The second proof is on/)).toBeInTheDocument();
  expect(screen.queryByText('aaaa-bbbb-cccc-dddd')).not.toBeInTheDocument();
});

test('turning it off takes the password and a code', async () => {
  signedInAs({ ...ada, second_factor: true });
  const bodies = record('/me/second-factor/remove', () => refusal(401, 'code_invalid'));
  renderApp('/account/security');

  await userEvent.type(await screen.findByLabelText('Password'), PASSWORD);
  await userEvent.type(screen.getByLabelText('Code'), '000000');
  await userEvent.click(screen.getByRole('button', { name: 'Turn it off' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('This code is wrong');
  expect(bodies).toEqual([{ password: PASSWORD, code: '000000' }]);
});

test('an administrator without it is sent to the page that sets it up', async () => {
  signedInAs({ ...ada, role: 'administrator', needs_second_factor: true });
  renderApp('/admin/invitations');

  expect(await heading()).toHaveTextContent('One more lock first');
  await userEvent.click(screen.getByRole('link', { name: 'Set up the second proof' }));
  expect(await screen.findByText(/You look after other people/)).toBeInTheDocument();
});

test('an administrator is not told that pages are closed when the site leaves them open', async () => {
  signedInAs({ ...ada, role: 'administrator', needs_second_factor: false });
  renderApp('/account/security');

  expect(await screen.findByRole('button', { name: 'Set it up' })).toBeVisible();
  expect(screen.queryByText(/You look after other people/)).not.toBeInTheDocument();
});

test('the copy of the data is a file', async () => {
  server.use(
    http.get('*/api/v1/me/export', () => HttpResponse.json({ account: [{ email: ada.email }] })),
  );
  renderApp('/account/data');

  await userEvent.click(await screen.findByRole('button', { name: 'Download my data' }));

  expect(await screen.findByText('The file is in your downloads.')).toBeInTheDocument();
  expect(vi.mocked(saveFile)).toHaveBeenCalledWith(
    'culinary-atlas.json',
    expect.stringContaining(ada.email),
    'application/json',
  );
});

test('closing the account leaves nobody signed in', async () => {
  const bodies = record('/me/delete', () => {
    server.use(http.get('*/api/v1/auth/session', () => HttpResponse.json(visitor)));
    return new HttpResponse(null, { status: 204 });
  });
  renderApp('/account/data');

  await userEvent.click(await screen.findByText('Close my account'));
  const section = within(screen.getByRole('region', { name: 'Close the account' }));
  await userEvent.type(section.getByLabelText('Password'), PASSWORD);
  await userEvent.click(section.getByRole('button', { name: 'Delete everything' }));

  await waitFor(async () => {
    expect(await heading()).toHaveTextContent('Your account is closed');
  });
  expect(screen.getByRole('link', { name: 'Sign in' })).toBeInTheDocument();
  expect(bodies).toEqual([{ password: PASSWORD, code: '' }]);
});

test('the last administrator learns why the account stays', async () => {
  record('/me/delete', () => refusal(409, 'last_administrator'));
  renderApp('/account/data');

  await userEvent.click(await screen.findByText('Close my account'));
  await userEvent.type(screen.getByLabelText('Password'), PASSWORD);
  await userEvent.click(screen.getByRole('button', { name: 'Delete everything' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('You are the only administrator');
});
