import { execFileSync } from 'node:child_process';

import { type APIRequestContext, expect, type Page } from '@playwright/test';

const MAIL = `http://localhost:${process.env.E2E_MAIL_PORT ?? '5182'}`;

export const PASSWORD = 'plum tart at noon';

type Role = 'member' | 'administrator';

const AT_ONCE = { member: 12, administrator: 4 };
const ready: Record<Role, string[]> = { member: [], administrator: [] };

/** Take an invitation. Several are made at once, because each command starts a whole program. */
export function invite(role: Role = 'member'): string {
  if (ready[role].length === 0) ready[role] = createInvitations(role, AT_ONCE[role]);
  return ready[role].pop() ?? '';
}

/** Create invitations as the operator does, from the command line of the server. */
function createInvitations(role: Role, count: number): string[] {
  const command = ['compose', '-f', '../compose.test.yaml', '--profile', 'e2e', 'exec', '-T'];
  const flags = [
    '--count',
    String(count),
    ...(role === 'administrator' ? ['--administrator'] : []),
  ];
  return execFileSync(
    'docker',
    [...command, 'api', 'python', '-m', 'app.manage', 'invite', ...flags],
    { encoding: 'utf8' },
  )
    .trim()
    .split(/\s+/);
}

/** Wait for the latest email of an address and return the link in it. */
export async function linkFromEmail(request: APIRequestContext, to: string, subject: string) {
  let link: string | undefined;
  await expect(async () => {
    const query = encodeURIComponent(`to:"${to}" subject:"${subject}"`);
    const found = await request.get(`${MAIL}/api/v1/search?query=${query}`);
    const { messages } = (await found.json()) as { messages: { ID: string }[] };
    const message = await request.get(`${MAIL}/api/v1/message/${messages[0]?.ID ?? ''}`);
    link = /http\S+/.exec(((await message.json()) as { Text: string }).Text)?.[0];
    expect(link).toBeDefined();
  }).toPass({ timeout: 15_000 });
  return link ?? '';
}

export async function signIn(page: Page, email: string, password = PASSWORD) {
  await page.goto('/sign-in');
  await page.getByLabel('Email address').fill(email);
  await page.getByLabel('Password').fill(password);
  await page.getByRole('button', { name: 'Sign in' }).click();
}

/** Register, confirm the address and sign in. Return the address. */
export async function join(page: Page, invitation: string, handle: string): Promise<string> {
  const email = `${handle}@example.com`;
  await page.goto(invitation);
  await page.getByLabel('Name to display').fill(`Cook ${handle}`);
  await page.getByLabel('Public name').fill(handle);
  await page.getByLabel('Email address').fill(email);
  await page.getByLabel('Password').fill(PASSWORD);
  await page.getByRole('button', { name: 'Create my account' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Check your inbox');

  await page.goto(await linkFromEmail(page.request, email, 'Confirm your address'));
  await page.getByRole('button', { name: 'Confirm my address' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Address confirmed');
  await signIn(page, email);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Your account');
  return email;
}

/** A name that no other test and no earlier run has used. */
export function newHandle(prefix: string): string {
  return `${prefix}_${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
}
