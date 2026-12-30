import type { RouteObject } from 'react-router';

import { Waiting } from '@/components/ui/Waiting';

import { Layout } from '../Layout';
import { RouteError } from '../RouteError';
import { accountRoutes } from './account';
import { adminRoutes } from './admin';
import { kitchenRoutes } from './kitchen';
import { openRoutes } from './open';
import { page } from './page';
import { wondersRoutes } from './wonders';

export const routes: RouteObject[] = [
  {
    element: <Layout />,
    errorElement: <RouteError />,
    hydrateFallbackElement: <Waiting />,
    children: [...openRoutes, ...accountRoutes, ...kitchenRoutes, ...wondersRoutes, ...adminRoutes],
  },
  {
    // Outside the layout: in the kitchen, only the step matters.
    ...page('/recipes/:slug/cook', () => import('@/pages/recipes/CookingPage'), 'CookingPage'),
    errorElement: <RouteError />,
    hydrateFallbackElement: <Waiting />,
  },
];
