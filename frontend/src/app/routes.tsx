import type { RouteObject } from 'react-router';

import { AccountPage } from '@/pages/accounts/AccountPage';
import { CookPage } from '@/pages/accounts/CookPage';
import { EmailLinkPage } from '@/pages/accounts/EmailLinkPage';
import { EmailRequestPage } from '@/pages/accounts/EmailRequestPage';
import { RegisterPage } from '@/pages/accounts/RegisterPage';
import { TokensPage } from '@/pages/accounts/TokensPage';
import { SignInPage } from '@/pages/accounts/SignInPage';
import { ImportsPage } from '@/pages/admin/ImportsPage';
import { InvitationsPage } from '@/pages/admin/InvitationsPage';
import { ReviewPage } from '@/pages/admin/ReviewPage';
import { ReviewsPage } from '@/pages/admin/ReviewsPage';
import { AssistantPage } from '@/pages/assistant/AssistantPage';
import { AtlasPage } from '@/pages/atlas/AtlasPage';
import { CountryPage } from '@/pages/atlas/CountryPage';
import { HomePage } from '@/pages/HomePage';
import { MatchPage } from '@/pages/household/MatchPage';
import { PreferencesPage } from '@/pages/household/PreferencesPage';
import { KitchenPage } from '@/pages/KitchenPage';
import { CollectionPage } from '@/pages/library/CollectionPage';
import { SavedPage } from '@/pages/library/SavedPage';
import { NotFoundPage } from '@/pages/NotFoundPage';
import { CookingPage } from '@/pages/recipes/CookingPage';
import { RecipePage } from '@/pages/recipes/RecipePage';
import { RecipesPage } from '@/pages/recipes/RecipesPage';
import { DraftPage } from '@/pages/studio/DraftPage';
import { PreviewPage } from '@/pages/studio/PreviewPage';
import { StudioPage } from '@/pages/studio/StudioPage';

import { Layout } from './Layout';
import { RouteError } from './RouteError';

export const routes: RouteObject[] = [
  {
    element: <Layout />,
    errorElement: <RouteError />,
    children: [
      { path: '/', element: <HomePage /> },
      { path: '/atlas', element: <AtlasPage /> },
      { path: '/atlas/:code', element: <CountryPage /> },
      { path: '/recipes', element: <RecipesPage /> },
      { path: '/recipes/:slug', element: <RecipePage /> },
      { path: '/sign-in', element: <SignInPage /> },
      { path: '/register', element: <RegisterPage /> },
      { path: '/verify-email', element: <EmailLinkPage key="verify" kind="verify" /> },
      { path: '/reset-password', element: <EmailLinkPage key="reset" kind="reset" /> },
      { path: '/recover', element: <EmailRequestPage key="recover" kind="recover" /> },
      { path: '/resend', element: <EmailRequestPage key="resend" kind="resend" /> },
      { path: '/account', element: <AccountPage /> },
      { path: '/account/tokens', element: <TokensPage /> },
      { path: '/cooks/:handle', element: <CookPage /> },
      { path: '/kitchen', element: <KitchenPage /> },
      { path: '/assistant', element: <AssistantPage key="new" /> },
      { path: '/assistant/:id', element: <AssistantPage key="thread" /> },
      { path: '/match', element: <MatchPage /> },
      { path: '/preferences', element: <PreferencesPage /> },
      { path: '/saved', element: <SavedPage /> },
      { path: '/saved/:id', element: <CollectionPage /> },
      { path: '/studio', element: <StudioPage /> },
      { path: '/studio/:id', element: <DraftPage /> },
      { path: '/studio/:id/preview', element: <PreviewPage /> },
      { path: '/admin/imports', element: <ImportsPage /> },
      { path: '/admin/invitations', element: <InvitationsPage /> },
      { path: '/admin/reviews', element: <ReviewsPage /> },
      { path: '/admin/reviews/:id', element: <ReviewPage /> },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
  // Outside the layout: in the kitchen, only the step matters.
  { path: '/recipes/:slug/cook', element: <CookingPage />, errorElement: <RouteError /> },
];
