import type { Food } from './foods';

/** The first line that fits wins, so what a name is made of comes after what it is. */
const NAMES: readonly (readonly [RegExp, Food])[] = [
  [/coconut|noix de coco/, 'coconut'],
  [/stock|broth|bouillon|water|\beau\b|wine|\bvin\b|beer|bière|rum\b|sake|mirin/, 'liquid'],
  [/lemongrass|citronnelle|kaffir|lime lea/, 'herb'],
  [/noodle|pasta|spaghetti|vermicelli|nouille|pâtes|macaroni|linguin|tagliatell|lasagn/, 'noodles'],
  [
    /rice flour|flour|wheat|semolina|couscous|bulgur|oat|barley|millet|teff|farine|semoule|starch/,
    'wheat',
  ],
  [
    /peanut|almond|walnut|cashew|pistach|hazelnut|pecan|\bnuts?\b|arachide|amande|noix|pine nut/,
    'nut',
  ],
  [/vinegar|sauce|\boil\b|huile|vinaigre|tamari|ghee/, 'oil'],
  [/buttermilk/, 'milk'],
  [/butter ?beans?/, 'bean'],
  [/butternut/, 'carrot'],
  [/butter|beurre|margarine|lard\b/, 'butter'],
  [/cheese|parmesan|feta|mozzarella|paneer|pecorino|ricotta|fromage|cheddar|gruy/, 'cheese'],
  [/milk|cream|yogh?urt|lait|crème|yaourt/, 'milk'],
  [/\beggs?\b|yolk|œuf|oeuf/, 'egg'],
  [/eggplant|aubergine/, 'eggplant'],
  [/cucumber|zucchini|courgette|concombre|gherkin/, 'cucumber'],
  [/garlic|\bail\b/, 'garlic'],
  [/onion|shallot|leek|scallion|oignon|échalote|poireau/, 'onion'],
  [/chicken|poultry|turkey|duck|hen\b|poulet|canard|dinde/, 'poultry'],
  [
    /beef|pork|lamb|mutton|goat|veal|bacon|ham\b|sausage|meat|steak|bœuf|porc|agneau|viande|chorizo|rabbit|tripe|oxtail/,
    'meat',
  ],
  [/shrimp|prawn|crayfish|lobster|crab|crevette|crabe/, 'shrimp'],
  [/mussel|clam|oyster|scallop|squid|octopus|conch|moule|calamar/, 'shell'],
  [
    /fish|cod\b|salmon|tuna|sardine|anchov|mackerel|snapper|poisson|saumon|thon\b|trout|herring/,
    'fish',
  ],
  [/mushroom|porcini|shiitake|champignon/, 'mushroom'],
  [/lemon|lime|orange|citron|grapefruit|yuzu/, 'lemon'],
  [
    /black pepper|white pepper|peppercorn|cumin|coriander seed|ground|turmeric|paprika|cinnamon|clove|nutmeg|cardamom|saffron|spice|masala|curry|cayenne|allspice|anise|sumac|poivre|cannelle|épice|berbere|baking|yeast|levure/,
    'spice',
  ],
  [/chil[il]|chile|jalape|piment|harissa|scotch bonnet|habanero/, 'chili'],
  [/pepper|poivron|capsicum/, 'pepper'],
  [/tomato|tomate|passata/, 'tomato'],
  [/carrot|carotte|pumpkin|squash|potiron|courge/, 'carrot'],
  [/potato|yam|cassava|taro|pomme de terre|manioc|patate|turnip|radish|beet/, 'potato'],
  [/corn\b|maize|cornmeal|polenta|masa|maïs|hominy|tortilla/, 'corn'],
  [/bean|lentil|chickpea|\bpeas?\b|dal\b|tofu|tempeh|miso|haricot|lentille|pois/, 'bean'],
  [/bread|baguette|bun\b|pita|breadcrumb|pastry|phyllo|pain\b|dough/, 'bread'],
  [/rice|\briz\b|quinoa/, 'rice'],
  [/sugar|honey|syrup|molasses|jaggery|sucre|miel|sirop|jam\b/, 'honey'],
  [/chocolate|cocoa|chocolat|cacao/, 'cocoa'],
  [/plantain|banana|banane/, 'banana'],
  [
    /apple|mango|pineapple|papaya|berr|cherr|plum|prune|date|raisin|fig\b|fruit|peach|apricot|guava|pomme|mangue|grape|pear/,
    'fruit',
  ],
  [/salt|\bsel\b/, 'salt'],
  [
    /cabbage|spinach|lettuce|kale|collard|chard|okra|broccoli|cauliflower|chou|épinard|salade|gombo|greens|celery|avocado|leaves of/,
    'greens',
  ],
  [
    /parsley|cilantro|coriander|basil|mint|thyme|rosemary|oregano|dill|bay|leaf|leaves|herb|persil|menthe|basilic|thym|laurier|sage|chive|tarragon/,
    'herb',
  ],
];

/** Choose the drawing of an ingredient by its name. Without a match: nothing is drawn wrong. */
export function pictureOf(name: string): Food | undefined {
  const text = name.toLowerCase();
  return NAMES.find(([pattern]) => pattern.test(text))?.[1];
}

/** The different drawings of a list, those that come first in the list first. */
export function picturesOf(names: readonly string[], most: number): Food[] {
  const found = new Set<Food>();
  for (const name of names) {
    const food = pictureOf(name);
    if (food && food !== 'salt' && food !== 'liquid') found.add(food);
  }
  return [...found].slice(0, most);
}

export const MOODS = [
  'saffron',
  'tomato',
  'herb',
  'sea',
  'rose',
  'cream',
  'cocoa',
  'plum',
] as const;
export type Mood = (typeof MOODS)[number];

const TINTS: Partial<Record<Food, Mood>> = {
  cucumber: 'herb',
  tomato: 'tomato', chili: 'tomato', pepper: 'tomato', meat: 'tomato',
  fish: 'sea', shell: 'sea', shrimp: 'rose', fruit: 'rose', onion: 'rose',
  herb: 'herb', greens: 'herb', lemon: 'saffron', corn: 'saffron', honey: 'saffron',
  banana: 'saffron', egg: 'saffron', carrot: 'saffron', milk: 'cream', cheese: 'cream',
  coconut: 'cream', butter: 'cream', rice: 'cream', wheat: 'cream', noodles: 'cream',
  bread: 'cocoa', nut: 'cocoa', mushroom: 'cocoa', cocoa: 'cocoa', potato: 'cocoa',
  poultry: 'saffron', bean: 'plum', eggplant: 'plum',
}; // prettier-ignore

/** The color of a dish: that of the foods which come first, because they make the dish. */
export function moodOf(names: readonly string[]): Mood {
  const weights = new Map<Mood, number>();
  names.forEach((name, position) => {
    const food = pictureOf(name);
    const mood = food && TINTS[food];
    if (mood) weights.set(mood, (weights.get(mood) ?? 0) + 1 / (position + 1.5));
  });
  const [first] = [...weights].sort((a, b) => b[1] - a[1]);
  return first?.[0] ?? 'saffron';
}
