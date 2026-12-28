import type { assistant as en } from '../en/assistant';

export const assistant: Record<keyof typeof en, string> = {
  'nav.assistant': 'Demander',
  'kitchen.assistant': 'Demander à l’atlas',
  'kitchen.assistant.text': 'Décrivez votre envie avec vos mots, ou adaptez une recette.',
  'home.assistant': 'Ou demandez avec vos mots',

  'assistant.title': 'Demander à l’atlas',
  'assistant.intro':
    'Dites ce que vous avez, ce qui vous fait envie ou le temps dont vous disposez. Les réponses viennent des recettes de l’atlas. Demandez une nouvelle recette pour en faire écrire une.',
  'assistant.off':
    'La partie qui rédige des réponses ne vous est pas encore ouverte. Vous verrez les recettes les plus proches.',
  'assistant.question': 'Qu’aimeriez-vous cuisiner ?',
  'assistant.question.hint':
    'Par exemple : un plat chaud avec des lentilles, sans lait, en 30 minutes. Dans la langue de votre choix.',
  'assistant.submit': 'Demander',
  'assistant.threads': 'Vos conversations',
  'assistant.new': 'Commencer une conversation',
  'assistant.more': 'Demander autre chose',
  'assistant.more.hint': 'Par exemple : la même sans œufs.',
  'assistant.delete': 'Supprimer cette conversation',
  'assistant.delete.question':
    'Supprimer cette conversation pour de bon ? Les recettes gardées restent.',
  'assistant.delete.confirm': 'Supprimer',
  'assistant.missing': 'Cette conversation n’est pas ici',
  'assistant.missing.text': 'Elle a été supprimée, ou elle est à quelqu’un d’autre.',

  'assistant.stage.waiting': 'Votre question attend son tour.',
  'assistant.stage.understanding': 'Lecture de votre question.',
  'assistant.stage.searching': 'Recherche dans les recettes.',
  'assistant.stage.writing': 'Rédaction. Cela peut prendre une minute.',
  'assistant.stage.checking': 'Vérification du résultat.',
  'assistant.stop': 'Arrêter',
  'assistant.canceled': 'Vous avez arrêté cette demande.',

  'assistant.nothing':
    'L’atlas n’a rien pour cette demande. Essayez d’autres mots, ou moins de conditions.',
  'assistant.neighbors':
    'Ces recettes sont proches de votre question. Elles n’y répondent peut-être pas.',
  'assistant.byAi': 'Écrit par une IA à partir des recettes affichées. Elle peut se tromper.',
  'assistant.changes': 'Ce qui a changé',
  'assistant.save': 'Garder dans mon atelier',
  'assistant.saved': 'Gardée dans votre atelier. Personne d’autre ne la voit.',
  'assistant.open': 'Ouvrir le brouillon',

  'assistant.adapt': 'Adapter cette recette',
  'assistant.adapt.title': 'Adapter {title}',
  'assistant.adapt.intro':
    'Une IA écrit une nouvelle version pour vous. L’originale ne change pas, et reste citée dans les crédits.',
  'assistant.adapt.off': 'La partie qui écrit des recettes ne vous est pas encore ouverte.',
  'assistant.adapt.question': 'Que faut-il changer ?',
  'assistant.adapt.hint': 'Par exemple : sans œufs, ou plus doux pour des enfants.',
  'assistant.adapt.back': 'Retour à la recette',
  'assistant.servings': 'Pour combien de personnes',
  'assistant.appliance': 'À cuire avec',
  'assistant.same': 'Comme la recette',
  'field.question.invalid': 'Écrivez entre 2 et 1 000 caractères.',

  'assistant.reason.model_off':
    'Voici les recettes les plus proches. Aucune IA n’a écrit cette réponse.',
  'assistant.reason.model_unavailable':
    'L’IA ne répond pas en ce moment. Réessayez dans quelques minutes. Les recettes affichées viennent de notre recherche.',
  'assistant.reason.model_refused':
    'L’IA a refusé cette demande. Les recettes affichées viennent de notre recherche.',
  'assistant.reason.model_invalid':
    'La réponse de l’IA n’était pas utilisable. Les recettes affichées viennent de notre recherche.',
  'assistant.reason.budget_spent':
    'L’IA a fait tout ce qu’elle pouvait aujourd’hui. Revenez demain. Les recettes affichées viennent de notre recherche.',
  'assistant.reason.recipe_refused':
    'La recette écrite par l’IA ne respectait pas vos conditions ou nos règles : elle n’est pas affichée.',
  'assistant.reason.recipe_gone': 'Cette recette n’est plus dans l’atlas.',
  'assistant.reason.interrupted': 'Cette demande a été interrompue. Recommencez.',
  'assistant.reason.other_topic': 'Cette page ne connaît que la nourriture et la cuisine.',
  'assistant.reason.unsafe_topic':
    'Le site n’écrit pas de recette pour cette technique : une petite erreur peut rendre très malade. Prenez une recette testée par une autorité de sécurité des aliments.',

  'assistant.safety': 'Bon à savoir',
  'assistant.note.poultry': 'La volaille est cuite à 74 °C au plus épais.',
  'assistant.note.ground_meat': 'La viande hachée est cuite à 71 °C au centre.',
  'assistant.note.whole_meat':
    'Les steaks, côtes et rôtis sont sûrs à partir de 63 °C au centre, après 3 minutes de repos.',
  'assistant.note.fish':
    'Le poisson est cuit à 63 °C, ou quand il est opaque et se défait facilement.',
  'assistant.note.eggs':
    'Cuisez les œufs jusqu’à ce que le jaune soit ferme, et les plats aux œufs à 71 °C.',
  'assistant.note.appliance':
    'Les appareils sont tous différents. Prenez le temps comme une estimation, vérifiez tôt, et ne dépassez pas la limite de remplissage.',
  'assistant.note.allergens':
    'En cas d’allergie, lisez chaque étiquette. Le site lit seulement le nom des ingrédients, et ne voit pas les traces.',
  'assistant.note.vulnerable':
    'Pour les bébés, les femmes enceintes, les personnes âgées ou malades, les aliments crus, coulants ou peu cuits demandent plus de prudence. Demandez à un professionnel de santé ce qu’il faut éviter.',
  'assistant.note.health':
    'Ceci n’est pas un avis médical. Pour une allergie ou un régime de santé, demandez à un professionnel de santé.',

  'recipe.adaptedFrom': 'Adaptée de',
  'problem.assistant_busy': 'Attendez la réponse en cours, ou arrêtez-la.',
  'problem.assistant_off': 'La partie qui écrit des recettes ne vous est pas encore ouverte.',
  'problem.too_many_threads': 'Supprimez une conversation avant d’en commencer une autre.',
  'problem.no_recipe': 'Cette réponse ne contient pas de recette.',
};
