# Specialized AI capabilities and orchestration

## Design

Implement bounded capabilities, not an uncontrolled swarm. A primary intent router selects workflows from typed inputs. A workflow invokes deterministic services and only the model calls needed. No agent can independently bypass authorization, acquire arbitrary tools or write user data.

Agent is a product term: several capabilities can be deterministic service functions with an LLM step rather than autonomous processes.

## Capability inventory

| Capability | Input and output | Phase |
|---|---|---|
| Intent router | Prompt and preferences → validated intent/constraints/clarification | 2 |
| Recipe discovery | Constraints → grounded ranked recipe references | 2 |
| Ingredient match | Available items → candidate recipes and missing essentials | 2 |
| Recipe creator | Constraints → structured original draft | 2 |
| Recipe adaptation | Authorized recipe version + changes → derivative draft | 2 |
| Appliance conversion | Existing cooking method and machine category → adapted method with uncertainty/safety | 2 |
| Substitution | Ingredient role/exclusions → candidate substitutions and trade-offs | 2 |
| Recipe quality | Structured draft → validation issues and suggested repairs | 2 |
| Food safety guard | Recipe/output context → cautions or escalation; deterministic rules plus validated sources | 2 |
| Cultural context | Cuisine question → evidence-backed context or uncertainty | 2/4 |
| Ingestion assistant | Permitted source record → normalized draft for review | 2/4 |
| Translation | Source version + locale → linked translation | 4 |
| Meal planner | Pantry/preferences/household → proposed weekly meal plan | 4 |
| Shopping optimizer | Approved plan → deterministic list, compatible unit aggregation | 4 |
| Cooking companion | User-selected step → explanation, timers and next-step guidance | 4 |
| Moderation assistant | Reported content → classification for human review | 3 |
| Image ingredient extractor | User photo → candidate labels for user confirmation | 4 |
| Recommendation | Public/catalog and consented preference signals → ranked items | 4 |

## Typical workflow

1. Accept request and establish authenticated actor/scope.
2. Normalize constraints and detect ambiguity.
3. Ask clarification when necessary (unknown allergy constraints, required portions or contradictory request).
4. Retrieve relevant recipes or evidence.
5. Select discovery, generation or adaptation; avoid generation when discovery suffices.
6. Call one or more tightly scoped functions where useful.
7. Validate structure and business rules; add safety and source checks.
8. Return final result with explicit origin and uncertainty.
9. Persist only approved drafts/actions; collecting operational metrics does not imply saving a recipe to the user's account.

For ordinary query: one extraction and at most one answer generation call initially (may be zero when search is sufficient). Proposal: cap repair attempts at one and total calls at configurable small budget. Advanced workflows have separate documented budgets.

## Implementation boundaries

- app/ai/runs: the state of a run, its budget, the choice of a model.
- app/ai/orchestration: routing and bounded execution, on top of the runs and the agents.
- app/ai/agents: capability-specific prompts, validators and workflow code split by responsibility.
- app/ai/retrieval: filters, lexical/vector repositories, fusion, ranking, evidence.
- app/ai/providers: provider-specific generation and embedding implementations.
- app/ai/prompts: separate versioned small prompt templates, test fixtures.
- app/ai/schemas: typed request/result/error/event contracts.
- Domain modules own recipe writes, publishing, pantry, messaging and moderation.

Example tools: search_recipes, get_recipe_version, match_ingredients, validate_recipe_draft, convert_units, get_user_preferences (owner scoped), create_draft (only explicit authorized request). Never expose arbitrary database/shell/network operations.

## Reliability

- Pydantic structured output validation, bounded repair, safe deterministic fallback.
- Use explicit input/output schemas, tool allowlists, permission checks, request limits and cancellation.
- No hidden unlimited loops; track run state and finish/error reasons.
- Model timeout or rate limit → return clear retryable error or valid catalog matches, not fake successful output.
- Streaming UI only renders validated final object as actionable structured recipe.
- Provider adapters support Anthropic for generation and a self-hosted open-source embedding model; choose exact models through configuration, not hard-coded UI.
- Mock model provider supports repeatable test cases without paid calls.

## Safety and quality

Never claim an AI-generated recipe is authentic or verified unless evidence supports it. Show possible allergen uncertainty, safe-handling guidance and appliance-specific limitations. Do not infer doneness solely from time or photo. Do not make health or medical promises.

Moderation recommendations require human review for consequential account/content actions. A model cannot send private messages automatically. Shopping and meal plan changes require explicit user confirmation before persistence.

## Evaluation

Each capability gets unit tests on schema/guards, integration tests on tool permission and failures, prompt regression cases, and quality evaluation on representative requests. Score task completion, constraint adherence, helpfulness, factual/source integrity and unsafe output handling. Track metrics per prompt/model version, test injection attempts and provider errors, and establish review gates before enabling each workflow.
