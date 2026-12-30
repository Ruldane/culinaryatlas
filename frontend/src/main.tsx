import '@fontsource/caprasimo';
import './styles/fonts.css';
import '@fontsource-variable/hanken-grotesk';
import '@/styles/tokens.css';
import '@/styles/base.css';

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { createBrowserRouter } from 'react-router';

import { loadOfflinePages } from '@/app/routes/offline';
import { listenForInstall } from '@/features/pocket/useInstall';
import { loadTexts } from '@/i18n';
import { startCalm } from '@/lib/calm';
import { startPocket } from '@/lib/pocket';

const root = document.getElementById('root');
if (!root) throw new Error('index.html must contain an element with the id "root"');

startCalm();
listenForInstall();
// The pages read some texts while they load, so the language comes first.
await loadTexts();
const [{ App }, { routes }] = await Promise.all([import('@/app/App'), import('@/app/routes')]);

createRoot(root).render(
  <StrictMode>
    <App router={createBrowserRouter(routes)} />
  </StrictMode>,
);

// Once the first page is there: the files for a visit without network, then their keeper.
window.addEventListener('load', prepareOffline);
if (document.readyState === 'complete') prepareOffline();

function prepareOffline() {
  loadOfflinePages().then(startPocket, startPocket);
}
