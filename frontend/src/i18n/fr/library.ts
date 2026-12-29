import type { library as en } from '../en/library';

export const library: Record<keyof typeof en, string> = {
  'nav.kitchen': 'Ma cuisine',
  'kitchen.title': 'Ma cuisine',
  'kitchen.view': 'Afficher en',
  'kitchen.view.pictures': 'Images',
  'kitchen.view.list': 'Liste',
  'kitchen.group.cook': 'Quoi cuisiner',
  'kitchen.group.home': 'À la maison',
  'kitchen.group.book': 'Mes recettes',
  'kitchen.group.people': 'Les autres et mes goûts',
  'kitchen.saved': 'Recettes gardées',
  'kitchen.saved.text': 'Vos favoris et vos collections. Personne d’autre ne les voit.',
  'kitchen.studio': 'Atelier',
  'kitchen.studio.text': 'Écrivez vos recettes et suivez leur validation.',
  'kitchen.office': 'Administration',
  'kitchen.reviews': 'Recettes à valider',
  'kitchen.reviews.text': 'Rien n’est publié sans vous.',
  'kitchen.imports': 'Importer des recettes',
  'kitchen.imports.text':
    'Amenez des recettes du livre de cuisine de Wikibooks, à lire avant tout le monde.',
  'kitchen.invitations': 'Invitations',
  'kitchen.invitations.text': 'Permettez à quelqu’un d’ouvrir un compte.',

  'keep.signIn': 'Se connecter pour garder cette recette',
  'keep.favorite': 'Favori',
  'keep.collections': 'Collections',
  'keep.name': 'Nom de la collection',
  'keep.create': 'Créer et ajouter',

  'saved.title': 'Recettes gardées',
  'saved.collections': 'Collections',
  'saved.collections.empty':
    'Ouvrez une recette pour commencer une collection, comme « Déjeuner du dimanche ».',
  'saved.favorites': 'Favoris',
  'saved.empty': 'Pas encore de favori.',
  'saved.browse': 'Parcourir les recettes',

  'collection.missing': 'Cette collection ne peut pas s’afficher',
  'collection.empty': 'Cette collection est vide.',
  'collection.takeOut': 'Retirer',
  'collection.takeOut.label': 'Retirer {title} de cette collection',
  'collection.manage': 'Renommer ou supprimer',
  'collection.rename': 'Renommer',
  'collection.delete': 'Supprimer cette collection',
  'collection.delete.question': 'Supprimer la collection ? Ses recettes restent dans l’atlas.',
  'collection.delete.confirm': 'Supprimer la collection',

  'problem.name_taken': 'Vous utilisez déjà ce nom.',
  'problem.too_many_collections': 'Vous avez atteint le nombre maximal de collections.',
};
