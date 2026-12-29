import { Navigate, type RouteObject } from 'react-router';

import { AccountPage } from '@/pages/accounts/AccountPage';
import { CookPage } from '@/pages/accounts/CookPage';
import { DataPage } from '@/pages/accounts/DataPage';
import { EmailLinkPage } from '@/pages/accounts/EmailLinkPage';
import { EmailRequestPage } from '@/pages/accounts/EmailRequestPage';
import { RegisterPage } from '@/pages/accounts/RegisterPage';
import { SecurityPage } from '@/pages/accounts/SecurityPage';
import { TokensPage } from '@/pages/accounts/TokensPage';
import { SignInPage } from '@/pages/accounts/SignInPage';
import { ImportsPage } from '@/pages/admin/ImportsPage';
import { InvitationsPage } from '@/pages/admin/InvitationsPage';
import { ModerationPage } from '@/pages/admin/ModerationPage';
import { ReviewPage } from '@/pages/admin/ReviewPage';
import { ReviewsPage } from '@/pages/admin/ReviewsPage';
import { StatusPage } from '@/pages/admin/StatusPage';
import { AssistantPage } from '@/pages/assistant/AssistantPage';
import { AtlasPage } from '@/pages/atlas/AtlasPage';
import { CountryPage } from '@/pages/atlas/CountryPage';
import { CommunityPage } from '@/pages/community/CommunityPage';
import { DecisionsPage } from '@/pages/community/DecisionsPage';
import { FeedPage } from '@/pages/community/FeedPage';
import { NewsPage } from '@/pages/community/NewsPage';
import { BasketPage } from '@/pages/basket/BasketPage';
import { HomePage } from '@/pages/HomePage';
import { JoinPage } from '@/pages/homes/JoinPage';
import { OurHomePage } from '@/pages/homes/OurHomePage';
import { VotePage } from '@/pages/homes/VotePage';
import { MatchPage } from '@/pages/household/MatchPage';
import { PreferencesPage } from '@/pages/household/PreferencesPage';
import { NextBuysPage } from '@/pages/ideas/NextBuysPage';
import { TablePage } from '@/pages/ideas/TablePage';
import { TimelinePage } from '@/pages/ideas/TimelinePage';
import { WastePage } from '@/pages/ideas/WastePage';
import { FamilyPage } from '@/pages/journal/FamilyPage';
import { JournalPage } from '@/pages/journal/JournalPage';
import { PassportPage } from '@/pages/journal/PassportPage';
import { KitchenPage } from '@/pages/KitchenPage';
import { PrivacyPage, RulesPage } from '@/pages/legal/LegalPages';
import { CollectionPage } from '@/pages/library/CollectionPage';
import { SavedPage } from '@/pages/library/SavedPage';
import { ConversationPage } from '@/pages/messages/ConversationPage';
import { MessagesPage } from '@/pages/messages/MessagesPage';
import { NotFoundPage } from '@/pages/NotFoundPage';
import { LittleChefsPage } from '@/pages/lessons/LittleChefsPage';
import { SchoolPage } from '@/pages/lessons/SchoolPage';
import { BookPage } from '@/pages/journal/BookPage';
import { BatchPage } from '@/pages/planning/BatchPage';
import { DiscoverPage } from '@/pages/planning/DiscoverPage';
import { PantryPage } from '@/pages/planning/PantryPage';
import { PlanPage } from '@/pages/planning/PlanPage';
import { PocketPage } from '@/pages/pocket/PocketPage';
import { ReceiptPage } from '@/pages/planning/ReceiptPage';
import { RemindersPage } from '@/pages/planning/RemindersPage';
import { ShelfPhotoPage } from '@/pages/planning/ShelfPhotoPage';
import { ShoppingListPage } from '@/pages/planning/ShoppingListPage';
import { ShoppingPage } from '@/pages/planning/ShoppingPage';
import { CookingPage } from '@/pages/recipes/CookingPage';
import { RecipePage } from '@/pages/recipes/RecipePage';
import { RecipesPage } from '@/pages/recipes/RecipesPage';
import { DraftPage } from '@/pages/studio/DraftPage';
import { PreviewPage } from '@/pages/studio/PreviewPage';
import { StudioPage } from '@/pages/studio/StudioPage';
import { DinnersPage } from '@/pages/dinners/DinnersPage';
import { DinnerPage } from '@/pages/dinners/DinnerPage';
import { TogetherPage } from '@/pages/dinners/TogetherPage';
import { PostcardsPage } from '@/pages/postcards/PostcardsPage';
import { CardPage } from '@/pages/postcards/CardPage';
import { TimePage } from '@/pages/time/TimePage';
import { LostDishPage } from '@/pages/memories/LostDishPage';
import { JourneyPage } from '@/pages/journeys/JourneyPage';
import { DuelsPage } from '@/pages/duels/DuelsPage';
import { WondersPage } from '@/pages/wonders/WondersPage';
import { WeatherPage } from '@/pages/weather/WeatherPage';
import { MenuPage } from '@/pages/suppers/MenuPage';
import { RestaurantPage } from '@/pages/suppers/RestaurantPage';
import { GhostPage } from '@/pages/ghosts/GhostPage';
import { CapsulesPage } from '@/pages/capsules/CapsulesPage';
import { CapsulePage } from '@/pages/capsules/CapsulePage';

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
      { path: '/login', element: <Navigate to="/sign-in" replace /> },
      { path: '/register', element: <RegisterPage /> },
      { path: '/verify-email', element: <EmailLinkPage key="verify" kind="verify" /> },
      { path: '/reset-password', element: <EmailLinkPage key="reset" kind="reset" /> },
      { path: '/recover', element: <EmailRequestPage key="recover" kind="recover" /> },
      { path: '/resend', element: <EmailRequestPage key="resend" kind="resend" /> },
      { path: '/account', element: <AccountPage /> },
      { path: '/account/tokens', element: <TokensPage /> },
      { path: '/account/security', element: <SecurityPage /> },
      { path: '/account/data', element: <DataPage /> },
      { path: '/account/community', element: <CommunityPage /> },
      { path: '/account/decisions', element: <DecisionsPage /> },
      { path: '/feed', element: <FeedPage /> },
      { path: '/news', element: <NewsPage /> },
      { path: '/messages', element: <MessagesPage /> },
      { path: '/messages/:handle', element: <ConversationPage /> },
      { path: '/cooks/:handle', element: <CookPage /> },
      { path: '/wonders', element: <WondersPage /> },
      { path: '/kitchen', element: <KitchenPage /> },
      { path: '/assistant', element: <AssistantPage key="new" /> },
      { path: '/assistant/:id', element: <AssistantPage key="thread" /> },
      { path: '/match', element: <MatchPage /> },
      { path: '/our-home', element: <OurHomePage /> },
      { path: '/join', element: <JoinPage /> },
      { path: '/vote', element: <VotePage /> },
      { path: '/pantry', element: <PantryPage /> },
      { path: '/pantry/photo', element: <ShelfPhotoPage /> },
      { path: '/plan', element: <PlanPage /> },
      { path: '/pocket', element: <PocketPage /> },
      { path: '/receipt', element: <ReceiptPage /> },
      { path: '/little-chefs', element: <LittleChefsPage /> },
      { path: '/school', element: <SchoolPage /> },
      { path: '/book', element: <BookPage /> },
      { path: '/batch', element: <BatchPage /> },
      { path: '/reminders', element: <RemindersPage /> },
      { path: '/shopping', element: <ShoppingPage /> },
      { path: '/shopping/:id', element: <ShoppingListPage key="list" /> },
      { path: '/discover', element: <DiscoverPage /> },
      { path: '/basket', element: <BasketPage /> },
      { path: '/waste', element: <WastePage /> },
      { path: '/next-buys', element: <NextBuysPage /> },
      { path: '/table', element: <TablePage /> },
      { path: '/timeline', element: <TimelinePage /> },
      { path: '/journal', element: <JournalPage /> },
      { path: '/passport', element: <PassportPage /> },
      { path: '/family', element: <FamilyPage /> },
      { path: '/dinners', element: <DinnersPage /> },
      { path: '/dinners/:id', element: <DinnerPage /> },
      { path: '/together', element: <TogetherPage /> },
      { path: '/postcards', element: <PostcardsPage /> },
      { path: '/card', element: <CardPage /> },
      { path: '/time', element: <TimePage /> },
      { path: '/lost-dish', element: <LostDishPage /> },
      { path: '/journey', element: <JourneyPage /> },
      { path: '/duels', element: <DuelsPage /> },
      { path: '/weather', element: <WeatherPage /> },
      { path: '/restaurant', element: <RestaurantPage /> },
      { path: '/table-for-you', element: <MenuPage /> },
      { path: '/ghost', element: <GhostPage /> },
      { path: '/capsules', element: <CapsulesPage /> },
      { path: '/capsule', element: <CapsulePage /> },
      { path: '/preferences', element: <PreferencesPage /> },
      { path: '/saved', element: <SavedPage /> },
      { path: '/saved/:id', element: <CollectionPage /> },
      { path: '/studio', element: <StudioPage /> },
      { path: '/studio/:id', element: <DraftPage /> },
      { path: '/studio/:id/preview', element: <PreviewPage /> },
      { path: '/admin/imports', element: <ImportsPage /> },
      { path: '/admin/invitations', element: <InvitationsPage /> },
      { path: '/admin/moderation', element: <ModerationPage /> },
      { path: '/admin/reviews', element: <ReviewsPage /> },
      { path: '/admin/reviews/:id', element: <ReviewPage /> },
      { path: '/admin/status', element: <StatusPage /> },
      { path: '/privacy', element: <PrivacyPage /> },
      { path: '/rules', element: <RulesPage /> },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
  // Outside the layout: in the kitchen, only the step matters.
  { path: '/recipes/:slug/cook', element: <CookingPage />, errorElement: <RouteError /> },
];
