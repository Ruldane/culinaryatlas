import type { memories as en } from '../en/memories';

export const memories: Record<keyof typeof en, string> = {
  'kitchen.memories': 'Le plat de ta vie',
  'kitchen.memories.text': 'Racontez un souvenir. Un détective cherche le plat.',
  'memory.title': 'Le plat de ta vie',
  'memory.text':
    'Une soupe chez une voisine, un gâteau que personne ne savait nommer, un étal un soir d’été. Racontez ce qui vous revient, et le détective posera des questions sur le reste.',
  'memory.label': 'De quoi vous souvenez-vous ?',
  'memory.hint':
    'L’odeur, la couleur, les gens, le lieu, le temps qu’il faisait. Dans toutes les langues.',
  'memory.submit': 'Ouvrir l’enquête',
  'memory.privacy':
    'Une IA lit vos mots. Inutile de donner des noms. Le site oublie toute l’enquête après 7 jours.',
  'memory.file': 'L’enquête, tour {round}',
  'memory.working': 'Le détective fouille l’atlas…',
  'memory.failed': 'Le détective n’a pas trouvé de piste.',
  'memory.leads': 'Les pistes',
  'memory.honest': 'Ce sont des suppositions d’une IA. Vous seul pouvez reconnaître le goût.',
  'memory.confidence.strong': 'Une piste solide',
  'memory.confidence.possible': 'Une piste possible',
  'memory.confidence.faint': 'Une piste fragile',
  'memory.recipe': 'Ouvrir sa recette',
  'memory.search': 'La chercher dans l’atlas',
  'memory.questions': 'Quelques questions',
  'memory.questions.text': 'Répondez à ce que vous pouvez. Laissez vide ce qui ne revient pas.',
  'memory.answer': 'Donner les réponses',
  'memory.again': 'Raconter un autre souvenir',
  'problem.no_lead': 'Racontez-en un peu plus, ou autrement.',
  'problem.case_closed': 'Ce tour est terminé. Ouvrez une nouvelle enquête.',
  'problem.wrong_answers': 'Donnez une réponse par question.',
  'field.memory.invalid': 'Écrivez entre 20 et 3000 caractères.',
  'field.answers.invalid': 'Répondez à au moins une question.',
};
