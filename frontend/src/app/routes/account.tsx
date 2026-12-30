import { Navigate, type RouteObject } from 'react-router';

import { page } from './page';

/** Coming in, and what belongs to the account. */
export const accountRoutes: RouteObject[] = [
  page('/sign-in', () => import('@/pages/accounts/SignInPage'), 'SignInPage'),
  { path: '/login', element: <Navigate to="/sign-in" replace /> },
  page('/register', () => import('@/pages/accounts/RegisterPage'), 'RegisterPage'),
  page('/verify-email', () => import('@/pages/accounts/EmailLinkPage'), 'EmailLinkPage', {
    key: 'verify',
    kind: 'verify',
  }),
  page('/reset-password', () => import('@/pages/accounts/EmailLinkPage'), 'EmailLinkPage', {
    key: 'reset',
    kind: 'reset',
  }),
  page('/recover', () => import('@/pages/accounts/EmailRequestPage'), 'EmailRequestPage', {
    key: 'recover',
    kind: 'recover',
  }),
  page('/resend', () => import('@/pages/accounts/EmailRequestPage'), 'EmailRequestPage', {
    key: 'resend',
    kind: 'resend',
  }),
  page('/account', () => import('@/pages/accounts/AccountPage'), 'AccountPage'),
  page('/account/tokens', () => import('@/pages/accounts/TokensPage'), 'TokensPage'),
  page('/account/security', () => import('@/pages/accounts/SecurityPage'), 'SecurityPage'),
  page('/account/data', () => import('@/pages/accounts/DataPage'), 'DataPage'),
  page('/account/community', () => import('@/pages/community/CommunityPage'), 'CommunityPage'),
  page('/account/decisions', () => import('@/pages/community/DecisionsPage'), 'DecisionsPage'),
  page('/cooks/:handle', () => import('@/pages/accounts/CookPage'), 'CookPage'),
];
