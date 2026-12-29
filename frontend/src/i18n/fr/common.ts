import type { common as en } from '../en/common';

export const common: Record<keyof typeof en, string> = {
  'app.name': 'Culinary Atlas',
  'app.skipToContent': 'Aller au contenu',
  'app.workingTitle': 'Culinary Atlas est un titre provisoire.',
  'app.calm': 'Calmer la page : plus rien ne bouge',
  'app.loading': 'Chargement…',
  'nav.label': 'Menu principal',
  'nav.signIn': 'Se connecter',

  'home.title': 'Un livre de cuisine qui se lit comme un atlas.',
  'home.intro':
    'Choisissez un lieu, voyez ce qu’on y cuisine, et faites-le avec ce que vous avez chez vous.',

  'notFound.title': 'Hors de la carte',
  'notFound.text': 'Il n’y a pas de page à cette adresse.',
  'notFound.home': 'Retour à l’accueil',

  'error.title': 'Cette page n’a pas pu s’afficher',
  'error.text': 'Un problème est survenu de notre côté. Recharger la page suffit souvent.',
  'error.reload': 'Recharger la page',

  'status.checking': 'Vérification du service…',
  'status.ready': 'Service en ligne',
  'status.degraded': 'Service en partie indisponible',
  'status.unreachable': 'Service injoignable',

  'problem.unreachable': 'Le service est injoignable. Vérifiez votre connexion et réessayez.',
  'problem.unexpected': 'Un problème est survenu de notre côté. Réessayez.',
  'problem.invalid_request': 'Vérifiez les champs signalés.',
  'problem.rate_limited': 'Trop d’essais. Réessayez dans {minutes} min.',
  'problem.csrf_invalid': 'Cette page n’est plus à jour. Rechargez-la et réessayez.',
};
