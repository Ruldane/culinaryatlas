# Product scope and acceptance requirements

## Personas

- Home cook: find realistic meals, adapt ingredients, appliances and portions.
- Curious explorer: discover authentic cuisines and regional specialties.
- Recipe creator: publish recipes, build an audience, interact with followers.
- Moderator/admin: manage disputed content, provenance, reports and ingestion.

## Feature catalog

Priority: P0 = core launch foundation; P1 = community and household expansion; P2 = advanced capabilities. Delivery phase can differ from priority when dependencies require it.

| ID | Priority | Feature | Acceptance summary |
|---|---|---|---|
| F01 | P0 | Account and profile | Register, verify, sign in/out, recover account, edit profile; private data is not exposed. |
| F02 | P0 | World cuisine atlas | Browse supported countries, regions and specialties; filters work and empty countries are gracefully labeled. |
| F03 | P0 | Recipe discovery | Search ingredients, names, categories and filters; pagination and ranking are stable. |
| F04 | P0 | Recipe detail and cooking mode | Structured ingredients, steps, portions, timers, source/AI labels; servings update correctly. |
| F05 | P0 | Recipe creation/publishing | Structured drafts, edit, preview, publish; only owner can edit; validation and provenance required. |
| F06 | P0 | Media | Upload permitted images, optimized sizes, alt text, rights metadata; invalid files rejected. |
| F07 | P0 | Favorites and collections | Save/unsave recipes, manage personal collections; private by default. |
| F08 | P0 | Authorized ingestion | Import permitted content into staging, deduplicate, review, approve, index and retract sources. |
| F09 | P0 | Conversational RAG | Retrieve relevant catalog recipes, return valid citations and admit weak/no matches. |
| F10 | P0 | Cook with my ingredients | Match pantry/requested ingredients, distinguish missing ingredients, enforce exclusions. |
| F11 | P0 | Recipe generation | Produce validated original recipe with generated label; no fabricated origin or source. |
| F12 | P0 | Adaptation and substitutions | Preserve original, produce a derivative with portions/appliance substitutions and cautions. |
| F13 | P1 | Creator following | Follow/unfollow; creator pages list public recipes and authorized counts. |
| F14 | P1 | Feed | Show relevant followed creators' published recipes; stable cursor and privacy filters. |
| F15 | P1 | Comments and reactions | Add permitted comments/reactions; edit/delete rules and reporting. |
| F16 | P1 | Private messages | A follower can message a creator if recipient policy permits; block/report and revoke access correctly. |
| F17 | P1 | Moderation | Report content/users/messages; review queue, audit and role restrictions. |
| F18 | P1 | Pantry | Maintain household ingredients, quantities and optional expiry dates; private per account. |
| F19 | P1 | Meal planning and shopping | Plan meals, consolidate compatible units, manually correct output. |
| F20 | P1 | Household preferences | Save household size, dietary preferences and available appliances; optional personalization. |
| F21 | P1 | In-app notifications | Notify relevant users of follows, comments and messages; read/unread and preferences. |
| F22 | P2 | Pantry photo | Extract candidate ingredients for human confirmation; no safety/expiry inference from photo alone. |
| F23 | P2 | Localization | Translate recipe fields and UI; preserve original, unit conversions and provenance. |
| F24 | P2 | Voice cooking | Read steps, provide hands-free navigation with explicit consent and fallback controls. |
| F25 | P2 | Advanced recommendations | Personalized discovery with user controls and explainable preferences. |
| F26 | P0 | Product MCP | Authorized clients can search/read recipe resources and request supported AI operations through controlled tools. |
| F27 | P2 | Cooking journal | Write down what was cooked, how it went and what to change; the recipe recalls the last time; private. |
| F28 | P2 | Culinary passport | A stamp for each country cooked, what is left on each continent, and dishes to go further. |
| F29 | P2 | Family recipe card | Read a photo of a handwritten card into a draft; the words of the card stay beside it; doubts are asked, never filled in. |
| F30 | P2 | Told recipe | Turn a recipe told in one's own words into a draft, with the same rules as F29. |
| F31 | P2 | Dish rescue | Help at the step that went wrong; say first when food must be thrown away. |
| F32 | P2 | Dinners against waste | Plan dinners around the foods whose date comes first; nothing enters the week without a yes. |
| F33 | P2 | Next purchase | Say which single food opens the most recipes with this pantry. |
| F34 | P2 | A table for everyone | Find dishes for guests with different exclusions, or the smallest change; names never leave the page. |
| F35 | P2 | Everything hot at once | One timeline for several recipes, counted back from dinner; estimates are labeled. |
| F36 | P2 | Cousins around the world | Recipes of other countries that share the main foods, and which ones. |
| F37 | P2 | Dinner together, far apart | Two distant kitchens follow the same steps on one clock and sit down together; the guest needs no account. |
| F38 | P2 | Edible postcards | A dish with a few words and a stamp, opened from a private link. |
| F39 | P2 | The time machine | A map of what each country could cook in any year from 1000 to 2000, with a source for each date. |
| F40 | P2 | The dish of your life | Tell a memory; the site asks a few questions and proposes the dish, with its doubts. |
| F41 | P2 | Around the world in 80 dinners | A road from country to country, a map that fills, and a notebook to print. |
| F42 | P2 | The duel of the grandmothers | Two versions of one dish face to face; those who cooked both vote. |
| F43 | P2 | The weather on the plate | What people cook in the countries where this month usually looks like your sky. |
| F44 | P2 | A restaurant for one evening | A menu with play money, bookings by a private link, a menu and bills to print. |
| F45 | P2 | The ghost recipe | A recipe without its name: clues one by one, then a guess. |
| F46 | P2 | The capsule | Words, a voice and a dish, closed until a day. |
| F47 | P2 | What the basket costs | The person chooses a shop and sees about what the basket costs there. Every price shows its page and its day, and a food without a price is never guessed. |
| F48 | P1 | The shared home | Several people on the same pantry, week and lists. The page says who sees what before anybody joins. |
| F49 | P2 | The vote of the evening | A few dishes, one vote each on their own phone, and the site announces the winner, ready for the week. |
| F50 | P1 | The evening before | What to soak, thaw or marinate for tomorrow, read in the steps of the recipe, and a file for the calendar. |
| F51 | P1 | The site in the pocket | Installs like an app. Lists and opened recipes work without network, and ticks are told later. |
| F52 | P1 | The till receipt | A photo or a few lines by hand. The person checks each line, then the pantry fills and the prices really paid are kept. |
| F53 | P2 | What a plate costs | On each recipe, the cost of the dish and of one plate with the prices of the chosen shop, and the foods without a price. |
| F54 | P1 | Cook once, eat all week | One to three dishes cooked on one day, spread over the free days. Fixed rules say what goes in the fridge and what goes in the freezer. |
| F55 | P2 | Little chefs | For each step and by age (3 to 5, 6 to 8, 9 to 12): the child, together, or the adult, with the reason. |
| F56 | P2 | The school of gestures | 22 gestures with a moving drawing. The words of the recipes open them. |
| F57 | P2 | The family book | Chosen recipes, photos and notes of the journal in an A5 PDF with a cover, a table of contents and the credits. |

The owner asked for F27 to F36 on 2026-12-29, together with three things that belong to no single feature: a basket that turns recipes into a shopping list on paper (PDF), classics of nearly every country, and a site that feels alive. F37 to F46, the ten little wonders, were asked the same day, each one also in the MCP server. F47 followed on 2026-12-29: prices found online by the program of the person over MCP, or by the model of the site. The ten ideas for the kitchen of every day, F48 to F57, came the same day, each one also in the MCP server.

## Core flows

1. Discover: home → country/specialty → filtered results → recipe → cook/save.
2. Ask: assistant → available ingredients and constraints → grounded matches or clearly labeled original recipe → inspect/edit/save.
3. Publish: creator studio → draft → validate → preview → publish → followers' feed.
4. Connect: creator profile → follow → allowed private message or explanation of restriction.
5. Plan: pantry → suggested recipes → meal plan → shopping list → user confirms.

## Worldwide coverage

Represent countries with stable ISO codes where applicable and separate regions/cultural tags. Allow dishes to belong to multiple cuisines with recorded evidence rather than claiming exclusive or disputed national origins. Seed representative data gradually across continents. Do not promise complete, authoritative coverage of all countries at launch; the taxonomy must support expansion.

## Content rules

- Store structured quantities, original units, steps, attribution, language, review status and rights metadata.
- Accept user-authored material, compatible licensed data, authorized partnerships and original AI-generated recipes.
- For third-party pages without compatible rights, store only permissible metadata/links and do not republish protected text or images.
- Propagate corrections and takedowns through search, embeddings, media and caches.
- Moderation policy covers spam, harassment, unsafe advice, impersonation, privacy and infringements.
- Prominently distinguish user-authored, verified/curated, imported and AI-generated recipes.

## First release boundary

The first release covers Phases 1 and 2 with closed registration. Until moderation (F17) exists, an administrator approves every recipe before it becomes public. Community features follow.

## Explicit non-goals for first release

No payments, advertising marketplace, grocery delivery integration, unrestricted web scraping, full social-media clone, native mobile app or nutrition/medical diagnosis engine. Do not implement all P2 items before validating core adoption.
