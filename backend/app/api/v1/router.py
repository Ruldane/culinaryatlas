"""All routes under /api/v1."""

from fastapi import APIRouter, Depends

from app.api.v1 import (
    admin,
    assistant,
    auth,
    basket,
    batches,
    books,
    capsules,
    community,
    dinners,
    duels,
    ghosts,
    homes,
    household,
    ideas,
    imports,
    journal,
    journeys,
    kitchen,
    lessons,
    library,
    media,
    memories,
    messages,
    moderation,
    operations,
    pantry,
    photos,
    planning,
    postcards,
    price_searches,
    privacy,
    profiles,
    receipts,
    recipes,
    reminders,
    reviews,
    second_factor,
    shops,
    studio,
    suggestions,
    suppers,
    timetravel,
    tokens,
    translations,
    votes,
    weather,
)
from app.api.v1.dependencies import check_origin
from app.core.errors import ErrorResponse

router = APIRouter(
    prefix="/api/v1",
    dependencies=[Depends(check_origin)],
    responses={"4XX": {"model": ErrorResponse, "description": "The request was refused"}},
)
router.include_router(auth.router)
router.include_router(profiles.router)
router.include_router(tokens.router)
router.include_router(second_factor.router)
router.include_router(privacy.router)
router.include_router(operations.router)
router.include_router(admin.router)
router.include_router(lessons.router)
router.include_router(recipes.router)
router.include_router(translations.router)
router.include_router(assistant.router)
router.include_router(photos.router)
router.include_router(kitchen.router)
router.include_router(community.router)
router.include_router(messages.router)
router.include_router(moderation.router)
router.include_router(moderation.admin_router)
router.include_router(household.router)
router.include_router(homes.router)
router.include_router(reminders.router)
router.include_router(votes.router)
router.include_router(ideas.router)
router.include_router(dinners.router)
router.include_router(capsules.router)
router.include_router(ghosts.router)
router.include_router(suppers.router)
router.include_router(weather.router)
router.include_router(duels.router)
router.include_router(journeys.router)
router.include_router(memories.router)
router.include_router(timetravel.router)
router.include_router(postcards.router)
router.include_router(pantry.router)
router.include_router(basket.router)
router.include_router(shops.router)
router.include_router(price_searches.router)
router.include_router(receipts.router)
router.include_router(batches.router)
router.include_router(books.router)
router.include_router(planning.router)
router.include_router(journal.router)
router.include_router(suggestions.router)
router.include_router(imports.router)
router.include_router(library.router)
router.include_router(media.router)
router.include_router(studio.router)
router.include_router(reviews.router)
