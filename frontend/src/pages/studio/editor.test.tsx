import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import { tagine } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { refusal, server } from '@/test/server';
import { draft, openStudio } from '@/test/studio';

async function open() {
  renderApp('/studio/d1');
  return screen.findByLabelText('Name of the dish');
}

const save = () => userEvent.click(screen.getByRole('button', { name: 'Save' }));

test('changes are saved with the revision they started from', async () => {
  const saves = openStudio();
  const title = await open();
  expect(screen.getByText('Everything is saved.')).toBeInTheDocument();

  await userEvent.clear(title);
  await userEvent.type(title, 'Green lentils');
  expect(screen.getByText('You have unsaved changes.')).toBeInTheDocument();
  await save();

  expect(await screen.findByText('Saved.')).toBeInTheDocument();
  await userEvent.type(title, '!');
  await save();
  expect(await screen.findByText('Saved.')).toBeInTheDocument();
  expect(saves.map(({ revision, content }) => [revision, content.title])).toEqual([
    [3, 'Green lentils'],
    [4, 'Green lentils!'],
  ]);
});

test('ingredients are added, moved and removed without a mouse', async () => {
  const saves = openStudio();
  await open();

  await userEvent.type(screen.getAllByLabelText('Ingredient')[0] as HTMLElement, '{Enter}');
  expect(screen.getAllByLabelText('Quantity')[1]).toHaveFocus();
  await userEvent.keyboard('a pinch');
  await userEvent.type(screen.getAllByLabelText('Ingredient')[1] as HTMLElement, 'cumin');
  await userEvent.click(screen.getByRole('button', { name: 'Move ingredient 2 down' }));
  await userEvent.click(screen.getByRole('button', { name: 'Remove ingredient 1' }));
  await save();
  await screen.findByText('Saved.');

  const [sent] = saves;
  expect(sent?.content.ingredients?.map(({ quantity, name }) => [quantity, name])).toEqual([
    ['2', 'carrots'],
    ['a pinch', 'cumin'],
  ]);
});

test('what is missing is said beside each box', async () => {
  openStudio();
  server.use(
    http.post('*/api/v1/studio/recipes/d1/submit', () =>
      refusal(422, 'draft_incomplete', ['ingredients.1.quantity', 'countries']),
    ),
  );
  await open();

  await userEvent.click(screen.getByLabelText(/I wrote this text/));
  await userEvent.click(screen.getByRole('button', { name: 'Send for approval' }));

  expect(await screen.findByRole('alert')).toHaveFocus();
  const [first, second] = screen.getAllByLabelText('Quantity');
  expect(first).not.toHaveAttribute('aria-invalid');
  expect(second).toHaveAccessibleDescription(/Write 2, 1\/2 or 2-3/);
  expect(screen.getByText('Choose countries from the list.')).toBeInTheDocument();
});

test('a recipe is only sent once its cook has promised the rights', async () => {
  openStudio();
  await open();
  const send = screen.getByRole('button', { name: 'Send for approval' });

  await userEvent.click(send);
  expect(screen.queryByText('In good hands')).not.toBeInTheDocument();
  await userEvent.click(screen.getByLabelText(/I wrote this text/));
  await userEvent.click(send);

  expect(await screen.findByRole('heading', { name: 'In good hands' })).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Take it back' }));
  expect(await screen.findByLabelText('Name of the dish')).toHaveValue('Lentils');
});

test('leaving with unsaved words asks first', async () => {
  openStudio();
  const title = await open();
  await userEvent.type(title, ' soup');

  await userEvent.click(screen.getByRole('link', { name: 'Atlas' }));
  const question = await screen.findByRole('alertdialog', { name: 'Leave without saving?' });
  await userEvent.click(within(question).getByRole('button', { name: 'Stay here' }));
  expect(title).toHaveValue('Lentils soup');
  await userEvent.click(screen.getByRole('link', { name: 'Atlas' }));
  await userEvent.click(await screen.findByRole('button', { name: 'Leave anyway' }));

  expect(await screen.findByRole('link', { name: /Morocco/ })).toBeInTheDocument();
});

test('a photo is sent, prepared, then shown with its description', async () => {
  const saves = openStudio();
  let asked = 0;
  server.use(
    http.post('*/api/v1/media', () =>
      HttpResponse.json({ id: 'm1', status: 'processing' }, { status: 202 }),
    ),
    http.get('*/api/v1/media/m1', () => {
      asked += 1;
      return HttpResponse.json({ id: 'm1', status: asked > 1 ? 'ready' : 'processing' });
    }),
  );
  await open();

  const file = new File(['x'], 'dish.jpg', { type: 'image/jpeg' });
  await userEvent.upload(screen.getByLabelText('Choose a photo of the dish'), file);
  await userEvent.type(await screen.findByLabelText('What the photo shows'), 'A bowl');
  expect(
    await screen.findByText('Press the plate to change the photo.', {}, { timeout: 3000 }),
  ).toBeInTheDocument();
  await save();
  await screen.findByText('Saved.');

  expect(saves[0]?.content.photo).toMatchObject({
    media_id: 'm1',
    alt_text: 'A bowl',
    rights: 'own',
  });
});

test('a refused file says why', async () => {
  openStudio();
  server.use(http.post('*/api/v1/media', () => refusal(415, 'image_type')));
  await open();

  const file = new File(['x'], 'dish.png', { type: 'image/png' });
  await userEvent.upload(screen.getByLabelText('Choose a photo of the dish'), file);

  expect(await screen.findByText(/not a JPEG, PNG or WebP/)).toBeInTheDocument();
});

test('the words of the administrator are shown', async () => {
  openStudio({ ...draft, status: 'returned', note: 'How hot is the oven?' });
  await open();

  expect(screen.getByText(/How hot is the oven\?/)).toBeInTheDocument();
});

test('deleting asks once more', async () => {
  openStudio();
  let deleted = false;
  server.use(
    http.delete('*/api/v1/studio/recipes/d1', () => {
      deleted = true;
      return new HttpResponse(null, { status: 204 });
    }),
  );
  await open();

  await userEvent.click(screen.getByRole('button', { name: 'Delete this recipe' }));
  expect(screen.getByRole('button', { name: 'Keep it' })).toHaveFocus();
  expect(deleted).toBe(false);
  await userEvent.click(screen.getByRole('button', { name: 'Delete for good' }));

  expect(await screen.findByRole('heading', { name: 'Your studio' })).toBeInTheDocument();
  expect(deleted).toBe(true);
});

test('coming back from the preview shows the latest words, not the first ones', async () => {
  const saves = openStudio();
  server.use(
    http.post('*/api/v1/studio/recipes', () => HttpResponse.json(draft, { status: 201 })),
    http.get('*/api/v1/studio/recipes/d1/preview', () => HttpResponse.json(tagine)),
  );
  renderApp('/studio');
  await userEvent.click(await screen.findByRole('button', { name: 'Write a recipe' }));

  await userEvent.type(await screen.findByLabelText('Name of the dish'), ' soup');
  await userEvent.click(screen.getByRole('button', { name: 'Preview' }));
  await userEvent.click(await screen.findByRole('link', { name: 'Back to the editor' }));

  expect(await screen.findByLabelText('Name of the dish')).toHaveValue('Lentils soup');
  await save();
  expect(await screen.findByText('Saved.')).toBeInTheDocument();
  expect(saves.map(({ revision }) => revision)).toEqual([3, 4]);
});
