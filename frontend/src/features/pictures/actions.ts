/** What the hands do in a step, so that a drawing can show it before the words are read. */
export type Action = 'knife' | 'oven' | 'pot' | 'pan' | 'spoon' | 'clock' | 'plate';

const VERBS: readonly (readonly [Action, RegExp])[] = [
  ['oven', /\b(bake|roast|oven|broil|four|enfourn\w*|rôti\w*)\b/i],
  ['pan', /\b(fry|fries|sauté\w*|sear|brown|soften|grill|toast|frire|dor\w+r|saisi\w*|poêle)\b/i],
  [
    'pot',
    /\b(boil|simmer|stew|steam|poach|blanch|braise|cook|cuire|cuisez|mijot\w*|bouill\w*|porte\w* à ébullition)\b/i,
  ],
  [
    'clock',
    /\b(rest|chill|cool|soak|marinate|leave|refrigerate|let|repos\w*|tremper|marin\w*|laiss\w*|refroidi\w*)\b/i,
  ],
  [
    'knife',
    /\b(chop|slice|cut|dice|mince|peel|shred|grate|trim|coup\w*|hach\w*|épluch\w*|émin\w*|râp\w*)\b/i,
  ],
  [
    'spoon',
    /\b(mix|stir|whisk|beat|knead|blend|combine|fold|mash|toss|add|mélang\w*|remu\w*|fouett\w*|pétri\w*|ajout\w*|incorpor\w*)\b/i,
  ],
  [
    'plate',
    /\b(serve|garnish|sprinkle|scatter|pour|drizzle|top|serv\w+|parsem\w*|vers\w*|dress\w*)\b/i,
  ],
];

/** Return the action of the first verb that is known. */
export function actionOf(instruction: string): Action {
  let first: { action: Action; at: number } = { action: 'spoon', at: Infinity };
  for (const [action, verbs] of VERBS) {
    const at = instruction.search(verbs);
    if (at >= 0 && at < first.at) first = { action, at };
  }
  return first.action;
}
