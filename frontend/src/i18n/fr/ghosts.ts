import type { ghosts as en } from '../en/ghosts';

export const ghosts: Record<keyof typeof en, string> = {
  'kitchen.ghosts': 'La recette fantôme',
  'kitchen.ghosts.text': 'Elle donne ses ingrédients un par un. Trouvez son nom.',
  'ghost.title': 'La recette fantôme',
  'ghost.text':
    'Un plat a perdu son nom. Il murmure de quoi il est fait, de l’indice le plus vague au plus clair. Nommez-le pour le libérer.',
  'ghost.score': 'Nommées : {found}. Échappées : {escaped}.',
  'ghost.meet': 'Appeler un fantôme',
  'ghost.next': 'Appeler un autre fantôme',
  'ghost.clues': 'Ce que dit le fantôme',
  'ghost.kind.ingredient': 'Dedans',
  'ghost.kind.country': 'D’où il vient',
  'ghost.kind.step': 'Comment',
  'ghost.clue': 'Un indice de plus (reste : {left})',
  'ghost.silent': 'Le fantôme a tout dit.',
  'ghost.name': 'Quel est son nom ?',
  'ghost.guess': 'Dire le nom',
  'ghost.answer.close': '« {title} » : le fantôme frissonne. Vous êtes tout près.',
  'ghost.answer.no': '« {title} » : le fantôme ne bouge pas.',
  'ghost.release': 'Abandonner',
  'ghost.release.question': 'Il dit son nom et s’en va. Abandonner ?',
  'ghost.found': 'Vous l’avez nommé : {title}',
  'ghost.escaped': 'C’était : {title}',
  'problem.ghost_waiting': 'Un fantôme est déjà là.',
  'problem.no_ghost':
    'Vous avez rencontré toutes les recettes que vous pouvez manger. D’autres viendront.',
  'problem.no_more_clues': 'Le fantôme a tout dit.',
};
