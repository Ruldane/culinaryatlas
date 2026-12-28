import { render } from '@testing-library/react';
import { createMemoryRouter } from 'react-router';

import { App } from '@/app/App';
import { routes } from '@/app/routes';

/** Render the whole application at a path, with its real routes and providers. */
export function renderApp(path = '/') {
  return render(<App router={createMemoryRouter(routes, { initialEntries: [path] })} />);
}
