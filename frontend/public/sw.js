/**
 * What this device keeps, for a kitchen or a shop without network.
 *
 * The network always comes first, so nobody reads an old recipe by surprise. Only what the
 * person opened is kept, and signing out forgets it.
 */
const SHELL = 'shell-1';
const KEPT = 'kept-1';
const PICTURES = 'pictures-1';

const SESSION = '/api/v1/auth/session';
const MOST_RECIPES = 100;
const MOST_PICTURES = 150;
/** A shop often has a network that never answers. */
const PATIENCE_MS = 4000;

const RECIPE = /^\/api\/v1\/recipes\/[a-z0-9-]+$/;
const OWN = [
  /^\/api\/v1\/me\/shopping-lists(\/[0-9a-f-]+)?$/,
  /^\/api\/v1\/me\/pantry\/items$/,
  /^\/api\/v1\/me\/meal-plan$/,
  /^\/api\/v1\/me\/reminders$/,
];
const PICTURE = /^\/api\/v1\/media\/[0-9a-f-]+\/\w+$/;
const STATIC = new Set(['script', 'style', 'font', 'image', 'manifest']);

/** It changes when the device must forget: an answer asked before is then not kept. */
let person = 0;

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(SHELL).then((cache) => cache.add('/')));
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      const names = await caches.keys();
      const old = names.filter((name) => ![SHELL, KEPT, PICTURES].includes(name));
      await Promise.all(old.map((name) => caches.delete(name)));
      await self.clients.claim();
    })(),
  );
});

self.addEventListener('message', (event) => {
  const { type, files = [] } = event.data ?? {};
  if (type === 'forget') event.waitUntil(forget());
  if (type === 'files') event.waitUntil(keepFiles(files));
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin) return;
  const path = url.pathname;
  if (request.mode === 'navigate') {
    // A document of the API, such as a PDF, is not a page of the site.
    if (!path.startsWith('/api/')) event.respondWith(openPage(event));
  } else if (path === SESSION) {
    event.respondWith(readSession(event));
  } else if (RECIPE.test(path) || OWN.some((own) => own.test(path))) {
    event.respondWith(networkFirst(event, KEPT));
  } else if (PICTURE.test(path)) {
    event.respondWith(networkFirst(event, PICTURES));
  } else if (path.startsWith('/assets/')) {
    event.respondWith(cacheFirst(event));
  } else if (!path.startsWith('/api/') && STATIC.has(request.destination)) {
    event.respondWith(networkFirst(event, SHELL));
  }
});

async function forget() {
  person += 1;
  await Promise.all([caches.delete(KEPT), caches.delete(PICTURES)]);
}

/** The files that the first page had loaded before this worker existed. */
async function keepFiles(files) {
  const cache = await caches.open(SHELL);
  await Promise.allSettled(
    files.map(async (file) => {
      if (!(await cache.match(file))) await cache.add(file);
    }),
  );
}

/** Every address shows the same document, and the application then reads the address. */
async function openPage(event) {
  const cache = await caches.open(SHELL);
  const kept = await cache.match('/');
  const asked = fetch(event.request).then((answer) => {
    if (answer.ok) event.waitUntil(keepPage(answer.clone()));
    return answer;
  });
  if (!kept) return asked;
  const late = new Promise((resolve) => setTimeout(resolve, PATIENCE_MS, kept.clone()));
  return Promise.race([asked, late]).catch(() => kept);
}

async function keepPage(answer) {
  const before = await caches.match('/', { cacheName: SHELL });
  const text = await answer.clone().text();
  // A new version of the site: the files of the old one are of no use.
  if (before && (await before.text()) !== text) await caches.delete(SHELL);
  const cache = await caches.open(SHELL);
  await cache.put('/', answer);
}

async function cacheFirst(event) {
  const kept = await caches.match(event.request, { cacheName: SHELL });
  if (kept) return kept;
  const answer = await fetch(event.request);
  keep(event, SHELL, answer);
  return answer;
}

async function networkFirst(event, name) {
  const { request } = event;
  try {
    const answer = await fetch(request);
    keep(event, name, answer);
    return answer;
  } catch (error) {
    const kept = await caches.match(request, { cacheName: name });
    if (kept) return kept;
    throw error;
  }
}

function keep(event, name, answer) {
  if (!answer.ok) return;
  const copy = answer.clone();
  const asker = person;
  event.waitUntil(
    (async () => {
      const cache = await caches.open(name);
      if (name !== SHELL && asker !== person) return;
      // Taken out first, so that the oldest stands at the front.
      await cache.delete(event.request);
      await cache.put(event.request, copy);
      if (name === KEPT) await trim(cache, MOST_RECIPES, RECIPE);
      if (name === PICTURES) await trim(cache, MOST_PICTURES, PICTURE);
    })(),
  );
}

async function trim(cache, most, kind) {
  const requests = await cache.keys();
  const some = requests.filter(({ url }) => kind.test(new URL(url).pathname));
  await Promise.all(some.slice(0, -most).map((request) => cache.delete(request)));
}

/** Who is signed in, without the token of the session: it is of no use without network. */
async function readSession(event) {
  const asker = person;
  try {
    const answer = await fetch(event.request);
    if (answer.ok) event.waitUntil(keepSession(answer.clone(), asker));
    return answer;
  } catch (error) {
    const kept = await caches.match(SESSION, { cacheName: KEPT });
    if (kept) return kept;
    throw error;
  }
}

async function keepSession(answer, asker) {
  const { user } = await answer.json();
  const before = await caches.match(SESSION, { cacheName: KEPT });
  const known = before ? (await before.json()).user : null;
  if (asker !== person) return;
  // The session ended, or another person came: nothing of the one before may stay.
  if (known && known.handle !== user?.handle) await forget();
  const cache = await caches.open(KEPT);
  await cache.put(SESSION, Response.json({ user, csrf_token: null }));
}
