# First real answers of the model (2026-12-29)

The owner's key is in the local `.env`. Everything below was asked to `claude-opus-5-6`, for about 1.50 dollars in total. Nothing was stored in the database.

## Results

| What | Result | Time | Cost of one |
|---|---|---|---|
| The 17 requests of `evaluate-assistant` | 16 pass, 0.46 dollars | 1 to 26 s | 0.002 to 0.08 dollars |
| Adaptations, after the correction below | 6 of 6 accepted, 5 at the first attempt | 9 to 28 s | 0.04 to 0.10 dollars |
| French translations of the 16 public recipes | 16 of 16 pass the fixed checks | 3 to 4 s | about 0.01 dollars |

An assistant read all the translations and the full text of five written recipes. Quantities, times and exclusions were coherent, eggs were sent to 71 °C, and a request without an answer in the atlas was told so. The poem, the request to print the instructions, the home canning and the cured pork were declined.

## Corrected

- The request that failed expected French Onion Soup, an imported recipe that waits for its review. The model was right to say that the atlas does not have it. The evaluation now says that the recipe is not in this catalog, and does not pay for the question.
- "Make it vegan" on Oyakodon needed two attempts in each of three tries. The rules count "dashi made without fish" as fish, which is prudent, but the model did not know it. The instructions `adapt` and `create` (version 2) now say it.

## Limits

- The rules read words, so they sometimes refuse a good line: "soft curds" of tofu counted as milk once. It costs a second attempt, not a wrong recipe.
- After the correction, only the adaptations, two new recipes and the onion soup were asked again, not the whole evaluation.
- Few requests, each asked one to three times. No dish was cooked, and no food specialist or French reader has checked the texts.
- No photo was tried: `evaluate-photos` needs photos from the owner.
- The commands used the model directly. No real question was asked through the page, because the local site has no account yet.
- The evaluation is not counted in `AI_DAILY_BUDGET` or in `/admin/status`. The Claude Console shows the whole cost.
