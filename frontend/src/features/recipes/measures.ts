import type { IngredientItem, RecipeDetail } from '@/lib/api';

/** One of the first in the second. A cup is the one of recipes from the United States. */
const CONVERSIONS: Record<string, readonly [factor: number, unit: string]> = {
  oz: [28.35, 'g'],
  lb: [453.6, 'g'],
  cup: [240, 'ml'],
};
const FAHRENHEIT = /(\d{2,3})\s?(?:°\s?F\b|degrees? F(?:ahrenheit)?\b)/g;

/** Weigh and pour to the nearest 5. Less than 100 keeps its units. */
function round(value: number): number {
  return value >= 100 ? Math.round(value / 5) * 5 : Math.max(Math.round(value), 1);
}

function convertLine(line: IngredientItem): IngredientItem {
  const [factor, unit] = CONVERSIONS[line.unit ?? ''] ?? [];
  if (!factor || !unit || line.quantity === null) return line;
  const convert = (quantity: string) => String(round(Number(quantity) * factor));
  return {
    ...line,
    unit,
    quantity: convert(line.quantity),
    quantity_max: line.quantity_max === null ? null : convert(line.quantity_max),
  };
}

/** An oven dial goes by steps of 5. The heart of a roast does not: 160 °F is 71 °C, not 70. */
function toCelsius(degrees: number): number {
  const celsius = ((degrees - 32) * 5) / 9;
  return celsius < 100 ? Math.round(celsius) : Math.round(celsius / 5) * 5;
}

/** Write the Celsius after the Fahrenheit, which stays. */
function addCelsius(text: string): string {
  if (/°\s?C\b/.test(text)) return text;
  return text.replace(FAHRENHEIT, (written, degrees: string) => {
    return `${written} (${String(toCelsius(Number(degrees)))} °C)`;
  });
}

/** Change ounces, pounds, cups and Fahrenheit. Spoons stay: every kitchen has them. */
export function toMetric(recipe: RecipeDetail): RecipeDetail {
  return {
    ...recipe,
    ingredients: recipe.ingredients.map(convertLine),
    steps: recipe.steps.map((step) => ({ ...step, instruction: addCelsius(step.instruction) })),
  };
}

/** Tell whether the conversion would change anything. */
export function hasOtherMeasures(recipe: RecipeDetail): boolean {
  return (
    recipe.ingredients.some(({ unit }) => unit !== null && unit in CONVERSIONS) ||
    recipe.steps.some(({ instruction }) => addCelsius(instruction) !== instruction)
  );
}
