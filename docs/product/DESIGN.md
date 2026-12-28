# Original design direction — The Living Culinary Atlas

Working visual concept, not a final brand name. Design should feel like an illustrated travel journal meets a modern cooking studio, not a clone of a recipe portal.

## Art direction

- Warm ivory surfaces, deep forest/ink text, saffron and terracotta accents, with high contrast.
- Oversized editorial typography, asymmetric but orderly compositions, food photography and small hand-drawn accents.
- A vivid cuisine atlas with illustrated country/region cards and clear navigation.
- Recipe cards with real dish imagery, visible time/difficulty and source badges only when informative.
- An AI assistant as a contextual cooking companion, not a generic chat page pasted into the product.
- Avoid uniform card-grid overload, excessive gradients, glassmorphism, gratuitous copy, decorative badges and generic dashboard aesthetics.

## Proposed tokens (validate contrast before implementation)

| Token | Starting value |
|---|---|
| background | #FAF6EE |
| surface | #FFFDF8 |
| ink | #20362B |
| accent | #B84B2A |
| warm accent | #E2A933 (fills only, with ink text) |
| muted text | #58655B |
| border | #E2D9CB (decorative lines only) |
| control border | #7D8A80 (inputs and controls) |
| leaf | #6D8A45 (drawings only) |

Measured contrast on the background: ink 12.0, muted text 5.7, accent 4.8, control border 3.3, warm accent 2.0, border 1.3. Text needs 4.5 and control outlines need 3.0. Ink on the warm accent reaches 6.1. A unit test keeps these ratios in place.

Use CSS custom properties / design tokens for colors, typography, spacing, radii, shadows and motion. Choose licensed or locally bundled fonts with readable system fallbacks. Do not rely on color alone for meaning.

## Screen design priorities

### Home
- Editorial hero asking what the user wants to cook, natural-language input integrated directly.
- Cuisine discovery with regional imagery and seasonal recommendations.
- Popular (real metrics only) and recently published recipes.
- Prominent filters and quick access to pantry/assistant.

### Explore the world
- Lightweight map or accessible geographic browse, country cards, region drill-down.
- Search, list alternative, keyboard navigation, consistent facets.
- Graceful placeholders for areas without curated recipes; never invent represented dishes.

### Recipe page
- Large hero photo and compact key details.
- Ingredients with checkboxes and serving adjustment.
- Step-by-step method; timer actions; author and provenance.
- Contextual “adapt this recipe” controls and related recipes.
- Responsive layout that works with messy hands: large controls and simple cooking mode.

### Assistant
- User request, optional chips for ingredients/appliance/servings, streamed response state.
- Source-linked recipe result cards and explicit generated/grounded labels.
- Accessible loading, cancellation, retry and no-match responses.
- Change a specific constraint without losing the conversation; do not save until user requests it.

### Creator studio and community
- Structured creation form and preview, drafts and upload progress.
- Creator profile, follow controls, feed, comments and message permission states.
- Inbox layout with safe attachment policy; no dark patterns around following.

## Drawn plates

A recipe without a photo gets a drawn plate: the outline of its first country is the dish. The address of the recipe picks one of four rims, four garnishes and four color sets, so a recipe always keeps its plate. It is plainly a drawing, never a picture of a result. Outlines come from Natural Earth (public domain, borders as controlled on the ground) and are drawn once by `npm run shapes`, so no map library reaches the browser.

## Motion language

- A short entrance sequence for hero imagery and country cards.
- Shared visual transitions between atlas, result and recipe details where practical.
- Small press/hover feedback, ingredient completion and saved-state animations.
- Subtle animated assistant progress indicators; avoid distracting permanent movement.
- Limit ordinary transitions to roughly 150–350ms, use transforms/opacity, no scroll hijacking.
- Respect prefers-reduced-motion and provide static alternatives. No essential information conveyed only by motion.

## Implementation

- React + TypeScript, reusable design system components and feature-local composition.
- CSS variables + utility/styling solution and Motion library (confirm through ADR). Use native accessible controls or accessible headless primitives.
- Realistic licensed food photography or clearly labeled generated imagery with curated art direction. No copying proprietary UI assets.
- Route-based code splitting, optimized responsive media, lazy-load below-fold imagery.
- Responsive testing at mobile, tablet and desktop widths; touch-friendly controls.
- English UI initially, with locale keys prepared for future internationalization.

## Acceptance

- Design review on home, atlas, recipe detail, assistant, studio and inbox.
- Keyboard navigation, focus, contrast, semantic labels, visible error states.
- Automated accessibility checks and manual reduced-motion inspection.
- No horizontal overflow at 320px width and no essential action hidden on mobile.
- Playwright screenshots at representative widths and evidence of key interactions.
