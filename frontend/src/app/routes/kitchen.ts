import type { RouteObject } from 'react-router';

import { page } from './page';

/** The tools of the kitchen: planning, shopping, cooking, the book and the people. */
export const kitchenRoutes: RouteObject[] = [
  page('/feed', () => import('@/pages/community/FeedPage'), 'FeedPage'),
  page('/news', () => import('@/pages/community/NewsPage'), 'NewsPage'),
  page('/messages', () => import('@/pages/messages/MessagesPage'), 'MessagesPage'),
  page('/messages/:handle', () => import('@/pages/messages/ConversationPage'), 'ConversationPage'),
  page('/kitchen', () => import('@/pages/KitchenPage'), 'KitchenPage'),
  page('/assistant', () => import('@/pages/assistant/AssistantPage'), 'AssistantPage', {
    key: 'new',
  }),
  page('/assistant/:id', () => import('@/pages/assistant/AssistantPage'), 'AssistantPage', {
    key: 'thread',
  }),
  page('/match', () => import('@/pages/household/MatchPage'), 'MatchPage'),
  page('/our-home', () => import('@/pages/homes/OurHomePage'), 'OurHomePage'),
  page('/join', () => import('@/pages/homes/JoinPage'), 'JoinPage'),
  page('/vote', () => import('@/pages/homes/VotePage'), 'VotePage'),
  page('/pantry', () => import('@/pages/planning/PantryPage'), 'PantryPage'),
  page('/pantry/photo', () => import('@/pages/planning/ShelfPhotoPage'), 'ShelfPhotoPage'),
  page('/plan', () => import('@/pages/planning/PlanPage'), 'PlanPage'),
  page('/pocket', () => import('@/pages/pocket/PocketPage'), 'PocketPage'),
  page('/receipt', () => import('@/pages/planning/ReceiptPage'), 'ReceiptPage'),
  page('/little-chefs', () => import('@/pages/lessons/LittleChefsPage'), 'LittleChefsPage'),
  page('/school', () => import('@/pages/lessons/SchoolPage'), 'SchoolPage'),
  page('/book', () => import('@/pages/journal/BookPage'), 'BookPage'),
  page('/batch', () => import('@/pages/planning/BatchPage'), 'BatchPage'),
  page('/reminders', () => import('@/pages/planning/RemindersPage'), 'RemindersPage'),
  page('/shopping', () => import('@/pages/planning/ShoppingPage'), 'ShoppingPage'),
  page('/shopping/:id', () => import('@/pages/planning/ShoppingListPage'), 'ShoppingListPage', {
    key: 'list',
  }),
  page('/discover', () => import('@/pages/planning/DiscoverPage'), 'DiscoverPage'),
  page('/basket', () => import('@/pages/basket/BasketPage'), 'BasketPage'),
  page('/waste', () => import('@/pages/ideas/WastePage'), 'WastePage'),
  page('/next-buys', () => import('@/pages/ideas/NextBuysPage'), 'NextBuysPage'),
  page('/table', () => import('@/pages/ideas/TablePage'), 'TablePage'),
  page('/timeline', () => import('@/pages/ideas/TimelinePage'), 'TimelinePage'),
  page('/journal', () => import('@/pages/journal/JournalPage'), 'JournalPage'),
  page('/passport', () => import('@/pages/journal/PassportPage'), 'PassportPage'),
  page('/family', () => import('@/pages/journal/FamilyPage'), 'FamilyPage'),
  page('/preferences', () => import('@/pages/household/PreferencesPage'), 'PreferencesPage'),
  page('/saved', () => import('@/pages/library/SavedPage'), 'SavedPage'),
  page('/saved/:id', () => import('@/pages/library/CollectionPage'), 'CollectionPage'),
  page('/studio', () => import('@/pages/studio/StudioPage'), 'StudioPage'),
  page('/studio/:id', () => import('@/pages/studio/DraftPage'), 'DraftPage'),
  page('/studio/:id/preview', () => import('@/pages/studio/PreviewPage'), 'PreviewPage'),
];
