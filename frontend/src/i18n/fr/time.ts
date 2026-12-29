import type { time as en } from '../en/time';

export const time: Record<keyof typeof en, string> = {
  'kitchen.time': 'La machine à remonter le temps',
  'kitchen.time.text': 'Glissez jusqu’en 1400 et regardez les tomates quitter l’Italie.',
  'time.title': 'La machine à remonter le temps',
  'time.text':
    'Avant 1492, pas de tomate en Italie, pas de piment en Inde, pas de blé au Mexique. Changez l’année : chaque pays ne garde que les plats qu’il pouvait déjà cuisiner.',
  'time.machine': 'Le monde cette année-là',
  'time.year': 'Année',
  'time.legend': 'Du blanc au rouge : la part des recettes d’aujourd’hui à qui rien ne manquait.',
  'time.country': 'Pays',
  'time.kitchen': '{place} en {year}',
  'time.possible':
    '{possible} sur {recipes} : c’est ce qui pouvait déjà se cuisiner, d’après les traces connues.',
  'time.missing': 'Pas encore arrivé',
  'time.asked': 'Demandé par {recipes}.',
  'time.nothing': 'Aucune trace ne dit qu’un aliment manquait.',
  'time.cooked': 'Déjà possible',
  'time.not': 'Encore à inventer',
  'time.honest':
    'Une date est la première trace trouvée pour cette partie du monde ({region}), pas pour chaque village. Un aliment sans trace n’est pas compté comme manquant.',
  'time.toCountry': 'Les recettes d’aujourd’hui : {place}',
  'time.decade': 'vers {year}',
  'time.century': 'entre {century} et {end}',
  'time.recipe': 'Le voyage de ses aliments',
  'time.recipe.since': '{country} : première trace du dernier aliment, {year}',
  'time.unknown': 'Pas de source ici pour :',
  'time.toMachine': 'Ouvrir la machine à remonter le temps',
};
