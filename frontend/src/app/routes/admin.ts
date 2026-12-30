import type { RouteObject } from 'react-router';

import { page } from './page';

/** The office of the administrators. */
export const adminRoutes: RouteObject[] = [
  page('/admin/imports', () => import('@/pages/admin/ImportsPage'), 'ImportsPage'),
  page('/admin/invitations', () => import('@/pages/admin/InvitationsPage'), 'InvitationsPage'),
  page('/admin/moderation', () => import('@/pages/admin/ModerationPage'), 'ModerationPage'),
  page('/admin/reviews', () => import('@/pages/admin/ReviewsPage'), 'ReviewsPage'),
  page('/admin/reviews/:id', () => import('@/pages/admin/ReviewPage'), 'ReviewPage'),
  page('/admin/design', () => import('@/pages/admin/DesignPage'), 'DesignPage'),
  page('/admin/status', () => import('@/pages/admin/StatusPage'), 'StatusPage'),
];
