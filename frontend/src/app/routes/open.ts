import type { RouteObject } from 'react-router';

import { page } from './page';

/** What anyone can open, without an account. */
export const openRoutes: RouteObject[] = [
  page('/', () => import('@/pages/HomePage'), 'HomePage'),
  page('/atlas', () => import('@/pages/atlas/AtlasPage'), 'AtlasPage'),
  page('/atlas/:code', () => import('@/pages/atlas/CountryPage'), 'CountryPage'),
  page('/recipes', () => import('@/pages/recipes/RecipesPage'), 'RecipesPage'),
  page('/recipes/:slug', () => import('@/pages/recipes/RecipePage'), 'RecipePage'),
  page('/privacy', () => import('@/pages/legal/LegalPages'), 'PrivacyPage'),
  page('/rules', () => import('@/pages/legal/LegalPages'), 'RulesPage'),
  page('*', () => import('@/pages/NotFoundPage'), 'NotFoundPage'),
];
