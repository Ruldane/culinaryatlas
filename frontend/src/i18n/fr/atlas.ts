import type { atlas as en } from '../en/atlas';

export const atlas: Record<keyof typeof en, string> = {
  'nav.atlas': 'Atlas',
  'nav.recipes': 'Recettes',

  'count.recipes.one': '1 recette',
  'count.recipes.many': '{count} recettes',

  'atlas.title': 'L’atlas',
  'atlas.intro': 'Les pays en rouge ont des recettes. Les autres attendent leur première.',
  'atlas.continents': 'Pays par continent',
  'atlas.empty.one': '1 lieu encore sans recette',
  'atlas.empty.many': '{count} lieux encore sans recette',
  'atlas.none': 'pas encore de recette',

  'country.missing.title': 'Ce pays n’est pas dans l’atlas',
  'country.missing.text': 'Cherchez-le dans la liste de l’atlas.',
  'country.toAtlas': 'Retour à l’atlas',
  'country.none': 'Pas encore de recette pour ce pays : {name}.',
  'country.terms': 'Ce qu’on y cuisine',

  'search.title': 'Recettes',
  'search.label': 'Chercher dans les recettes',
  'search.query': 'Plat, ingrédient ou lieu',
  'search.country': 'Pays',
  'search.anyCountry': 'Partout',
  'search.ingredient': 'Doit contenir',
  'search.ingredient.hint': 'Un ingrédient à la fois. Chaque recherche en ajoute un.',
  'search.maxTime': 'Prête en',
  'search.anyTime': 'Peu importe',
  'search.maxTime.option': '{time} ou moins',
  'search.difficulty': 'Difficulté',
  'search.anyDifficulty': 'Toutes',
  'search.submit': 'Chercher',
  'search.active': 'Filtres actifs',
  'search.remove': 'Retirer {filter}',
  'search.clear': 'Tout retirer',
  'search.approximate': 'Aucune recette n’a exactement ces mots. Celles-ci s’en approchent.',
  'search.nothing.title': 'Rien sur cette étagère',
  'search.nothing.text': 'Aucune recette ne répond à tout. Essayez de retirer un filtre.',
  'search.unknownTimes': 'Les recettes sans temps indiqué sont écartées.',
  'search.more': 'Voir plus de recettes',

  'home.browse': 'On part où ?',
  'home.recent': 'Tout juste ajoutées',
  'home.allRecipes': 'Toutes les recettes',
};
