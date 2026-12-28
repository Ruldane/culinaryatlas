import type { RouteObject } from 'react-router';

import { AccountPage } from '@/pages/accounts/AccountPage';
import { CookPage } from '@/pages/accounts/CookPage';
import { EmailLinkPage } from '@/pages/accounts/EmailLinkPage';
import { EmailRequestPage } from '@/pages/accounts/EmailRequestPage';
import { RegisterPage } from '@/pages/accounts/RegisterPage';
import { SignInPage } from '@/pages/accounts/SignInPage';
import { InvitationsPage } from '@/pages/admin/InvitationsPage';
import { HomePage } from '@/pages/HomePage';
import { NotFoundPage } from '@/pages/NotFoundPage';
import { RecipePage } from '@/pages/recipes/RecipePage';

import { Layout } from './Layout';
import { RouteError } from './RouteError';

export const routes: RouteObject[] = [
  {
    element: <Layout />,
    errorElement: <RouteError />,
    children: [
      { path: '/', element: <HomePage /> },
      { path: '/recipes/:slug', element: <RecipePage /> },
      { path: '/sign-in', element: <SignInPage /> },
      { path: '/register', element: <RegisterPage /> },
      { path: '/verify-email', element: <EmailLinkPage key="verify" kind="verify" /> },
      { path: '/reset-password', element: <EmailLinkPage key="reset" kind="reset" /> },
      { path: '/recover', element: <EmailRequestPage key="recover" kind="recover" /> },
      { path: '/resend', element: <EmailRequestPage key="resend" kind="resend" /> },
      { path: '/account', element: <AccountPage /> },
      { path: '/cooks/:handle', element: <CookPage /> },
      { path: '/admin/invitations', element: <InvitationsPage /> },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
];
