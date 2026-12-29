import { render, screen } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router';
import { afterEach, beforeEach, expect, test } from 'vitest';

import { useChoices } from './useChoices';

// Outside of `act`, React works as in a browser: the router updates the page a moment later.
const environment = globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean };
let before: boolean | undefined;
beforeEach(() => {
  before = environment.IS_REACT_ACT_ENVIRONMENT;
});
afterEach(() => {
  environment.IS_REACT_ACT_ENVIRONMENT = before;
});

function Sky() {
  const [choices, change] = useChoices();
  return (
    <input
      type="radio"
      aria-label="Snow"
      checked={choices.get('sky') === 'snow'}
      onChange={() => {
        change('sky', 'snow');
      }}
    />
  );
}

test('a choice shows at once, and the address follows', async () => {
  const router = createMemoryRouter([{ path: '/', element: <Sky /> }], {
    initialEntries: ['/?t=3&sky=rain'],
  });
  render(<RouterProvider router={router} />);
  const snow = screen.getByRole<HTMLInputElement>('radio', { name: 'Snow' });
  expect(snow.checked).toBe(false);

  environment.IS_REACT_ACT_ENVIRONMENT = false;
  snow.click();
  await Promise.resolve();

  expect(snow.checked).toBe(true);
  await expect.poll(() => router.state.location.search).toBe('?t=3&sky=snow');
});
