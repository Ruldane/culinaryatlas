"""Everything that the site keeps about one person, for that person."""

from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, Select, or_, select
from sqlalchemy.orm import Session, aliased

from app.ai.kitchen.models import KitchenRequest
from app.ai.orchestration.models import AiRun, AssistantThread
from app.ai.photos.models import PantryPhoto
from app.modules.accounts.models import ApiToken, Profile, User, UserSession
from app.modules.books.models import FamilyBook, FamilyBookRecipe
from app.modules.capsules.models import Capsule
from app.modules.catalog.models import Recipe, RecipeIngredient, RecipeStep, RecipeVersion
from app.modules.community.models import Block, Comment, CommunitySettings, Follow, Reaction
from app.modules.dinners.models import Dinner
from app.modules.duels.models import Duel, DuelVote
from app.modules.ghosts.models import Ghost
from app.modules.homes.models import Home, HomeMember
from app.modules.household.models import PantryItem, UserPreferences
from app.modules.journal.models import CookedMeal
from app.modules.journeys.models import Journey
from app.modules.library.models import Collection, CollectionItem, Favorite
from app.modules.media.models import MediaAsset
from app.modules.messaging.models import Conversation, Message
from app.modules.moderation.models import Appeal, ModerationAction, Report
from app.modules.notifications.models import MutedKinds, Notification
from app.modules.planning.models import MealPlanEntry, ShoppingItem, ShoppingList
from app.modules.postcards.models import Postcard
from app.modules.shops.models import Shop, ShopPrice
from app.modules.studio.models import RecipeDraft
from app.modules.suppers.models import Supper, SupperBooking, SupperDish
from app.modules.votes.models import Ballot, HomeVote

Rows = list[dict[str, Any]]
# A question that returns any number of columns.
type Query = Select[*tuple[Any, ...]]


def _account(user_id: UUID) -> dict[str, Query]:
    return {
        "account": select(User.email, User.role, User.email_verified_at, User.created_at).where(
            User.id == user_id
        ),
        "profile": select(Profile.handle, Profile.display_name, Profile.biography).where(
            Profile.user_id == user_id
        ),
        "sessions": select(UserSession.created_at, UserSession.expires_at).where(
            UserSession.user_id == user_id
        ),
        "access_tokens": select(
            ApiToken.name, ApiToken.scopes, ApiToken.created_at, ApiToken.last_used_at
        ).where(ApiToken.user_id == user_id),
        "preferences": _all_of(UserPreferences, UserPreferences.user_id == user_id),
        "community_choices": _all_of(CommunitySettings, CommunitySettings.user_id == user_id),
        "refused_news": _all_of(MutedKinds, MutedKinds.user_id == user_id),
    }


def _recipes(user_id: UUID) -> dict[str, Query]:
    own = Recipe.owner_id == user_id
    written = select(RecipeVersion.id).join(Recipe, Recipe.id == RecipeVersion.recipe_id).where(own)
    return {
        "recipes": select(Recipe.id, Recipe.slug, Recipe.created_at, Recipe.published_at).where(
            own
        ),
        "recipe_drafts": select(
            RecipeDraft.recipe_id,
            RecipeDraft.status,
            RecipeDraft.content,
            RecipeDraft.note,
            RecipeDraft.updated_at,
        )
        .join(Recipe, Recipe.id == RecipeDraft.recipe_id)
        .where(own),
        "recipe_versions": _all_of(RecipeVersion, RecipeVersion.id.in_(written)),
        "recipe_ingredients": select(
            RecipeIngredient.version_id, RecipeIngredient.position, RecipeIngredient.text
        ).where(RecipeIngredient.version_id.in_(written)),
        "recipe_steps": _all_of(RecipeStep, RecipeStep.version_id.in_(written)),
        "photos": select(MediaAsset.id, MediaAsset.created_at).where(
            MediaAsset.owner_id == user_id
        ),
    }


def _kitchen(user_id: UUID) -> dict[str, Query]:
    lists = select(ShoppingList.id).where(ShoppingList.user_id == user_id)
    shops = select(Shop.id).where(Shop.user_id == user_id)
    suppers = select(Supper.id).where(Supper.user_id == user_id)
    collections = select(Collection.id).where(Collection.user_id == user_id)
    return {
        "favorites": select(Recipe.slug, Favorite.created_at)
        .join(Recipe, Recipe.id == Favorite.recipe_id)
        .where(Favorite.user_id == user_id),
        "collections": _all_of(Collection, Collection.user_id == user_id),
        "collection_recipes": select(CollectionItem.collection_id, Recipe.slug)
        .join(Recipe, Recipe.id == CollectionItem.recipe_id)
        .where(CollectionItem.collection_id.in_(collections)),
        "home": select(Home.name, HomeMember.joined_at)
        .join(HomeMember, HomeMember.home_id == Home.id)
        .where(HomeMember.user_id == user_id),
        "home_votes_started": select(HomeVote.day, HomeVote.created_at).where(
            HomeVote.user_id == user_id
        ),
        "home_ballots": select(Recipe.slug, Ballot.vote_id)
        .join(Recipe, Recipe.id == Ballot.recipe_id)
        .where(Ballot.user_id == user_id),
        "pantry": _all_of(PantryItem, PantryItem.user_id == user_id),
        "pantry_photos": _all_of(PantryPhoto, PantryPhoto.user_id == user_id),
        "meals": select(MealPlanEntry.day, MealPlanEntry.slot, MealPlanEntry.servings, Recipe.slug)
        .join(Recipe, Recipe.id == MealPlanEntry.recipe_id)
        .where(MealPlanEntry.user_id == user_id),
        "cooking_journal": select(
            CookedMeal.title,
            CookedMeal.countries,
            CookedMeal.cooked_on,
            CookedMeal.rating,
            CookedMeal.note,
            CookedMeal.next_time,
            CookedMeal.created_at,
        ).where(CookedMeal.user_id == user_id),
        "family_book": _all_of(FamilyBook, FamilyBook.user_id == user_id),
        "family_book_recipes": select(Recipe.slug, FamilyBookRecipe.position)
        .join(Recipe, Recipe.id == FamilyBookRecipe.recipe_id)
        .where(FamilyBookRecipe.user_id == user_id),
        "shared_dinners": select(Recipe.slug, Dinner.serve_at, Dinner.guest_name, Dinner.created_at)
        .join(Recipe, Recipe.id == Dinner.recipe_id)
        .where(Dinner.user_id == user_id),
        "postcards": select(
            Recipe.slug, Postcard.recipient, Postcard.words, Postcard.signature, Postcard.created_at
        )
        .join(Recipe, Recipe.id == Postcard.recipe_id)
        .where(Postcard.user_id == user_id),
        "world_journey": _all_of(Journey, Journey.user_id == user_id),
        "duels": select(Duel.left_id, Duel.right_id, Duel.closes_on, Duel.created_at).where(
            Duel.user_id == user_id
        ),
        "duel_votes": _all_of(DuelVote, DuelVote.user_id == user_id),
        "ghost_recipes": select(
            Recipe.slug, Ghost.status, Ghost.revealed, Ghost.guesses, Ghost.created_at
        )
        .join(Recipe, Recipe.id == Ghost.recipe_id)
        .where(Ghost.user_id == user_id),
        # Everything, even before the day: the law gives this copy, and the game stops there.
        "capsules": select(
            Capsule.recipient,
            Capsule.words,
            Capsule.voice_type,
            Capsule.opens_on,
            Capsule.created_at,
        ).where(Capsule.user_id == user_id),
        "restaurants": select(
            Supper.id, Supper.name, Supper.opens_at, Supper.seats, Supper.coin, Supper.created_at
        ).where(Supper.user_id == user_id),
        "restaurant_dishes": _all_of(SupperDish, SupperDish.supper_id.in_(suppers)),
        "restaurant_bookings": _all_of(SupperBooking, SupperBooking.supper_id.in_(suppers)),
        "shopping_lists": _all_of(ShoppingList, ShoppingList.user_id == user_id),
        "shopping_items": _all_of(ShoppingItem, ShoppingItem.list_id.in_(lists)),
        "shops": _all_of(Shop, Shop.user_id == user_id),
        "shop_prices": _all_of(ShopPrice, ShopPrice.shop_id.in_(shops)),
        "kitchen_requests": _all_of(KitchenRequest, KitchenRequest.user_id == user_id),
        "assistant_conversations": _all_of(AssistantThread, AssistantThread.user_id == user_id),
        "assistant_requests": select(
            AiRun.thread_id, AiRun.kind, AiRun.question, AiRun.result, AiRun.created_at
        ).where(AiRun.user_id == user_id),
    }


def _community(user_id: UUID) -> dict[str, Query]:
    first, second = aliased(Profile), aliased(Profile)
    in_conversation = or_(Conversation.first_id == user_id, Conversation.second_id == user_id)
    decided = select(ModerationAction.id).where(ModerationAction.person_id == user_id)
    return {
        "following": select(Profile.handle, Follow.created_at)
        .join(Profile, Profile.user_id == Follow.followed_id)
        .where(Follow.follower_id == user_id),
        "blocked": select(Profile.handle, Block.created_at)
        .join(Profile, Profile.user_id == Block.blocked_id)
        .where(Block.blocker_id == user_id),
        "comments": select(Recipe.slug, Comment.body, Comment.created_at, Comment.edited_at)
        .join(Recipe, Recipe.id == Comment.recipe_id)
        .where(Comment.author_id == user_id),
        "reactions": select(Recipe.slug, Reaction.kind)
        .join(Recipe, Recipe.id == Reaction.recipe_id)
        .where(Reaction.user_id == user_id),
        "conversations": select(
            Conversation.id, first.handle.label("first"), second.handle.label("second")
        )
        .join(first, first.user_id == Conversation.first_id)
        .join(second, second.user_id == Conversation.second_id)
        .where(in_conversation),
        # Both sides: the person can already read them on the site. A hidden one stays hidden.
        "messages": select(
            Message.conversation_id, Profile.handle.label("from"), Message.body, Message.created_at
        )
        .join(Conversation, Conversation.id == Message.conversation_id)
        .join(Profile, Profile.user_id == Message.sender_id)
        .where(in_conversation, Message.hidden_at.is_(None)),
        "news": select(Notification.kind, Notification.created_at, Notification.read_at).where(
            Notification.user_id == user_id
        ),
        "reports_sent": select(
            Report.target, Report.reason, Report.note, Report.created_at, Report.closed_at
        ).where(Report.reporter_id == user_id),
        # Without the moderator, and without who reported.
        "decisions": select(
            ModerationAction.action,
            ModerationAction.target,
            ModerationAction.excerpt,
            ModerationAction.note,
            ModerationAction.created_at,
        ).where(ModerationAction.person_id == user_id, ModerationAction.action != "dismissed"),
        "answers_to_decisions": select(Appeal.body, Appeal.created_at).where(
            Appeal.action_id.in_(decided)
        ),
    }


def _all_of(model: Any, condition: ColumnElement[bool]) -> Query:  # noqa: ANN401
    """Every column, except the ones that only repeat who asks."""
    columns = [column for column in model.__table__.columns if column.name != "user_id"]
    return select(*columns).where(condition)


def export_queries(user_id: UUID) -> dict[str, Query]:
    """One question to the database for each subject."""
    parts = (_account, _recipes, _kitchen, _community)
    return {name: query for part in parts for name, query in part(user_id).items()}


def export_person(db: Session, user_id: UUID) -> dict[str, Rows]:
    """Read everything, by subject."""
    return {
        name: [dict(row) for row in db.execute(query).mappings()]
        for name, query in export_queries(user_id).items()
    }
