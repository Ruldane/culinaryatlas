import type { RouteObject } from 'react-router';

import { page } from './page';

/** The ten little wonders, and the pages behind their links. */
export const wondersRoutes: RouteObject[] = [
  page('/wonders', () => import('@/pages/wonders/WondersPage'), 'WondersPage'),
  page('/dinners', () => import('@/pages/dinners/DinnersPage'), 'DinnersPage'),
  page('/dinners/:id', () => import('@/pages/dinners/DinnerPage'), 'DinnerPage'),
  page('/together', () => import('@/pages/dinners/TogetherPage'), 'TogetherPage'),
  page('/postcards', () => import('@/pages/postcards/PostcardsPage'), 'PostcardsPage'),
  page('/card', () => import('@/pages/postcards/CardPage'), 'CardPage'),
  page('/time', () => import('@/pages/time/TimePage'), 'TimePage'),
  page('/lost-dish', () => import('@/pages/memories/LostDishPage'), 'LostDishPage'),
  page('/journey', () => import('@/pages/journeys/JourneyPage'), 'JourneyPage'),
  page('/duels', () => import('@/pages/duels/DuelsPage'), 'DuelsPage'),
  page('/weather', () => import('@/pages/weather/WeatherPage'), 'WeatherPage'),
  page('/restaurant', () => import('@/pages/suppers/RestaurantPage'), 'RestaurantPage'),
  page('/table-for-you', () => import('@/pages/suppers/MenuPage'), 'MenuPage'),
  page('/ghost', () => import('@/pages/ghosts/GhostPage'), 'GhostPage'),
  page('/capsules', () => import('@/pages/capsules/CapsulesPage'), 'CapsulesPage'),
  page('/capsule', () => import('@/pages/capsules/CapsulePage'), 'CapsulePage'),
];
