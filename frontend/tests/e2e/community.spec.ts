import AxeBuilder from '@axe-core/playwright';
import { type Browser, expect, type Page, test } from '@playwright/test';

import { publish, unpublish } from './dishes';
import { invite, join, newHandle } from './people';

// The invitation comes first: its command stops this process, and with it a page that loads.
async function arrive(browser: Browser, prefix: string, invitation: string) {
  const handle = newHandle(prefix);
  const page = await (await browser.newContext()).newPage();
  await join(page, invitation, handle);
  return { page, handle, name: `Cook ${handle}` };
}

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

test('a reader follows a cook, comments, and they write to each other', async ({ browser }) => {
  test.setTimeout(150_000);
  const [ada, bob, eve, chief] = await Promise.all([
    arrive(browser, 'ada', invite()),
    arrive(browser, 'bob', invite()),
    arrive(browser, 'eve', invite()),
    arrive(browser, 'chief', invite('administrator')),
  ]);
  const dish = `Lentils of ${ada.handle}`;
  const address = await publish(ada.page, chief.page, dish);

  await bob.page.goto(address);
  await bob.page.getByRole('button', { name: 'Cooked it: 0' }).click();
  await expect(bob.page.getByRole('button', { name: 'Cooked it: 1' })).toBeVisible();
  await bob.page.getByLabel('What would you tell the next cook?').fill('Better <i>with</i> mint.');
  await bob.page.getByRole('button', { name: 'Publish' }).click();
  await expect(bob.page.getByText('Better <i>with</i> mint.')).toBeVisible();
  await expectAccessible(bob.page);

  // Following is not enough to write: Ada has not accepted messages yet.
  await bob.page.goto(`/cooks/${ada.handle}`);
  await expect(bob.page.getByRole('link', { name: dish })).toBeVisible();
  await bob.page.getByRole('button', { name: 'Follow' }).click();
  await expect(bob.page.getByRole('button', { name: 'Following' })).toBeVisible();
  await expect(bob.page.getByText('1 follower')).toBeVisible();
  await expect(bob.page.getByRole('link', { name: 'Write a message' })).toHaveCount(0);
  await bob.page.goto('/feed');
  await expect(bob.page.getByRole('link', { name: dish })).toBeVisible();
  await expectAccessible(bob.page);

  await ada.page.goto('/kitchen');
  await ada.page.getByRole('link', { name: 'News, 3 unread' }).click();
  await expect(ada.page.getByText(`${bob.name} follows you.`)).toBeVisible();
  await expect(ada.page.getByText(`${bob.name} commented on ${dish}.`)).toBeVisible();
  await expectAccessible(ada.page);
  await ada.page.getByRole('link', { name: 'Messages, news and blocks' }).click();
  await ada.page.getByLabel('Who can write to me').selectOption('The people who follow me');
  await ada.page.getByRole('button', { name: 'Save' }).click();
  await expect(ada.page.getByText('Saved.')).toBeVisible();
  await expectAccessible(ada.page);

  await bob.page.goto(`/cooks/${ada.handle}`);
  await bob.page.getByRole('link', { name: 'Write a message' }).click();
  await bob.page.getByLabel('Your message').fill('Which lentils do you buy?');
  await bob.page.getByRole('button', { name: 'Send' }).click();
  await expect(bob.page.getByText('Which lentils do you buy?')).toBeVisible();

  await ada.page.goto('/messages');
  await expect(ada.page.getByText('1 new')).toBeVisible();
  await ada.page.getByRole('link', { name: bob.name }).click();
  await ada.page.getByLabel('Your message').fill('The green ones.');
  await ada.page.getByRole('button', { name: 'Send' }).click();
  // The page of Bob asks for the answer by itself.
  await expect(bob.page.getByText('The green ones.')).toBeVisible({ timeout: 20_000 });
  await expectAccessible(bob.page);

  await eve.page.goto(`/messages/${ada.handle}`);
  await expect(eve.page.getByText('You cannot write to this person now.')).toBeVisible();
  await expect(eve.page.getByText('Which lentils do you buy?')).toHaveCount(0);

  await ada.page.goto(`/cooks/${bob.handle}`);
  await ada.page.getByRole('button', { name: 'Block' }).click();
  await ada.page.getByRole('button', { name: 'Block this person' }).click();
  await expect(ada.page.getByText('You have blocked this person.')).toBeVisible();
  await bob.page.reload();
  await expect(bob.page.getByText('You cannot write to this person now.')).toBeVisible();
  await expect(bob.page.getByText('The green ones.')).toBeVisible();
  await bob.page.goto('/feed');
  await expect(bob.page.getByText('Nothing here yet.', { exact: false })).toBeVisible();

  await unpublish(ada.page, dish);
});

test('a reported comment is hidden, and its author answers', async ({ browser }) => {
  test.setTimeout(150_000);
  const [ada, bob, chief] = await Promise.all([
    arrive(browser, 'ada', invite()),
    arrive(browser, 'bob', invite()),
    arrive(browser, 'chief', invite('administrator')),
  ]);
  const dish = `Soup of ${ada.handle}`;
  const address = await publish(ada.page, chief.page, dish);
  const words = `Only a goat would eat this, ${ada.handle}.`;
  await bob.page.goto(address);
  await bob.page.getByLabel('What would you tell the next cook?').fill(words);
  await bob.page.getByRole('button', { name: 'Publish' }).click();
  await expect(bob.page.getByText(words)).toBeVisible();

  await ada.page.goto(address);
  const comment = ada.page.getByRole('listitem').filter({ hasText: words });
  await comment.getByText('Report', { exact: true }).click();
  await comment.getByLabel('What is wrong?').selectOption('It attacks someone');
  await comment.getByRole('button', { name: 'Send to an administrator' }).click();
  await expect(comment.getByText('Thank you.', { exact: false })).toBeVisible();

  await chief.page.goto('/admin/moderation');
  const report = chief.page.getByRole('region', { name: 'Waiting' }).getByRole('listitem');
  await report.filter({ hasText: words }).getByText('Decide').click();
  await expectAccessible(chief.page);
  await report
    .filter({ hasText: words })
    .getByLabel('What to do')
    .selectOption('Hide it from everyone');
  await report
    .filter({ hasText: words })
    .getByLabel('Why')
    .fill('Speak of the dish, not of people.');
  await report
    .filter({ hasText: words })
    .getByRole('button', { name: 'Record the decision' })
    .click();
  await expect(report.filter({ hasText: words })).toHaveCount(0);
  await ada.page.reload();
  await expect(ada.page.getByText('Nobody has said anything yet.')).toBeVisible();

  await bob.page.goto('/news');
  await bob.page.getByRole('link', { name: 'There is a decision', exact: false }).click();
  await expect(bob.page.getByText('Speak of the dish, not of people.')).toBeVisible();
  await bob.page.getByText('Answer this decision').click();
  await bob.page.getByLabel('Why should it change?').fill('It is a joke between us.');
  await bob.page.getByRole('button', { name: 'Send my answer' }).click();
  await expect(bob.page.getByText('It is a joke between us.')).toBeVisible();
  await expectAccessible(bob.page);

  await chief.page.reload();
  const answers = chief.page.getByRole('region', { name: 'Answers to a decision' });
  const answer = answers.getByRole('listitem').filter({ hasText: words });
  await answer.getByText('Decide').click();
  await answer.getByLabel('What to do').selectOption('Undo the decision');
  await answer.getByLabel('Why').fill('Understood.');
  await answer.getByRole('button', { name: 'Record the decision' }).click();
  await expect(answer).toHaveCount(0);
  await ada.page.reload();
  await expect(ada.page.getByText(words)).toBeVisible();

  await unpublish(ada.page, dish);
});
