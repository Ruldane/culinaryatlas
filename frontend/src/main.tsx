import '@fontsource/caprasimo';
import '@fontsource-variable/hanken-grotesk';
import '@/styles/tokens.css';
import '@/styles/base.css';

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { createBrowserRouter } from 'react-router';

import { App } from '@/app/App';
import { routes } from '@/app/routes';

const root = document.getElementById('root');
if (!root) throw new Error('index.html must contain an element with the id "root"');

createRoot(root).render(
  <StrictMode>
    <App router={createBrowserRouter(routes)} />
  </StrictMode>,
);
