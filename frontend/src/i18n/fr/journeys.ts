import type { journeys as en } from '../en/journeys';

export const journeys: Record<keyof typeof en, string> = {
  'kitchen.journey': 'Le tour du monde en 80 dîners',
  'kitchen.journey.text': 'Pays après pays, avec un carnet imprimé.',
  'journey.title': 'Le tour du monde en 80 dîners',
  'journey.text':
    'Une seule route, de voisin en voisin. Chaque dîner cuisiné tamponne un pays, et le carnet se remplit tout seul.',
  'journey.departure': 'Prêt à partir ?',
  'journey.ready':
    'La route a {stops} étapes aujourd’hui : les pays qui ont une recette ici, 80 au plus. Prenez une semaine ou dix ans.',
  'journey.empty': 'Aucun pays n’a encore de recette : il n’y a pas de route.',
  'journey.start': 'Partir aujourd’hui',
  'journey.road': 'La carte du voyage',
  'journey.count': 'dîners cuisinés sur {total}',
  'journey.next': 'Dîner {place} : {country}',
  'journey.next.text':
    'Cuisinez l’un de ces plats, puis indiquez sur sa page que vous l’avez cuisiné. Un autre pays de la route compte aussi : vous pouvez sauter.',
  'journey.next.none':
    'Chaque plat de ce pays contient quelque chose que vous évitez. Sautez à un autre.',
  'journey.more': 'D’autres plats : {country}',
  'journey.home': 'De retour le {date}. Vous avez cuisiné le monde entier.',
  'journey.notebook': 'Votre carnet',
  'journey.notebook.text':
    'Un petit livre à imprimer : chaque dîner avec sa date, ses étoiles et vos notes, puis ce qu’il reste de la route.',
  'journey.print': 'Imprimer le carnet',
  'journey.printed': 'Le carnet est dans vos téléchargements.',
  'journey.end': 'Finir ce voyage',
  'journey.end.question': 'La route est oubliée. Vos dîners restent dans le journal.',
  'journey.stops': 'La route',
  'problem.journey_running': 'Un voyage a déjà commencé.',
  'problem.no_road': 'Aucun pays n’a encore de recette.',
  'problem.not_on_the_road': 'Le pays de ce plat n’est pas sur votre route.',
};
