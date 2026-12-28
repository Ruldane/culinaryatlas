import type { operations as en } from '../en/operations';

export const operations: Record<keyof typeof en, string> = {
  'kitchen.status': 'État du site',
  'kitchen.status.text': 'Ce qui attend, ce qui a échoué et ce que coûte l’assistant.',
  'state.title': 'État du site',
  'state.text': 'Compté à l’ouverture de la page. Les mots de personne ne sont montrés ici.',
  'state.fine': 'Rien ne demande votre attention.',
  'state.problems': 'Ce qui demande votre attention',
  'state.problem.work_late':
    'Du travail attend depuis plus de dix minutes. Le programme de fond est arrêté ou débordé.',
  'state.problem.work_failed': 'Du travail a été abandonné après huit essais. Voyez la liste.',
  'state.problem.ai_budget_spent':
    'L’assistant a dépensé son budget de 24 heures. D’ici là, il cherche seulement.',
  'state.problem.ai_failing': 'Plus de la moitié des appels au modèle ont échoué en 24 heures.',
  'state.problem.vectors_missing':
    'Des recettes manquent à la recherche par le sens. Son modèle est peut-être arrêté.',
  'state.numbers': 'Chiffres',
  'state.waiting': 'À traiter',
  'state.reviews_waiting': 'Recettes à relire',
  'state.reports_waiting': 'Signalements',
  'state.appeals_waiting': 'Réponses aux décisions',
  'state.site': 'Le site',
  'state.people': 'Comptes',
  'state.recipes': 'Recettes publiées',
  'state.recipes_without_vectors': 'Pas encore dans la recherche par le sens',
  'state.work': 'Travail de fond',
  'state.work_waiting': 'En attente',
  'state.work_failed': 'Abandonné',
  'state.ai': 'Assistant, dernières 24 heures',
  'state.ai_calls': 'Appels',
  'state.ai_calls_failed': 'Appels échoués',
  'state.ai_spent': 'Dépensé',
  'state.ai_spent.of': '{spent} $ sur {budget} $',
  'state.failures': 'Travail abandonné',
  'state.failure': '{kind} : {error}, {date}',
};
