/**
 * Load the code of the pages that must open without network. Each page is its own file, and
 * the worker of the pocket only keeps the files that were loaded once.
 */
export async function loadOfflinePages(): Promise<void> {
  await Promise.all([
    import('@/pages/recipes/RecipePage'),
    import('@/pages/recipes/CookingPage'),
    import('@/pages/pocket/PocketPage'),
    import('@/pages/planning/ShoppingPage'),
    import('@/pages/planning/ShoppingListPage'),
    import('@/pages/planning/PantryPage'),
    import('@/pages/planning/PlanPage'),
    import('@/pages/planning/RemindersPage'),
    import('@/pages/basket/BasketPage'),
  ]);
}
