import type { accounts as en } from '../en/accounts';

export const accounts: Record<keyof typeof en, string> = {
  'field.email': 'Adresse e-mail',
  'field.email.invalid': 'Entrez une adresse comme nom@exemple.fr.',
  'field.password': 'Mot de passe',
  'field.password.new': 'Nouveau mot de passe',
  'field.password.hint': 'Au moins 12 caractères. Quelques mots sans rapport conviennent bien.',
  'field.password.invalid': 'Utilisez 12 à 128 caractères, sans répéter toujours les mêmes.',
  'field.handle': 'Nom public',
  'field.handle.hint': 'Lettres, chiffres et tirets bas. Il apparaît dans l’adresse de votre page.',
  'field.handle.invalid':
    'Utilisez 2 à 30 lettres, chiffres ou tirets bas. Quelques noms sont réservés.',
  'field.display_name': 'Nom à afficher',
  'field.display_name.invalid': 'Entrez un nom de 1 à 60 caractères.',
  'field.biography': 'Vous en quelques mots',
  'field.biography.hint': 'Jusqu’à 500 caractères. Tout le monde peut les lire.',
  'field.biography.invalid': 'Restez sous 500 caractères.',

  'signIn.title': 'Se connecter',
  'signIn.text': 'Votre table est mise. L’inscription se fait sur invitation pour le moment.',
  'signIn.submit': 'Se connecter',
  'signIn.forgotten': 'J’ai oublié mon mot de passe',
  'signIn.resend': 'Renvoyer l’e-mail de confirmation',

  'register.title': 'Prenez place à table',
  'register.text': 'Votre invitation ouvre un compte. Un e-mail servira à confirmer votre adresse.',
  'register.submit': 'Créer mon compte',
  'register.closed.title': 'Sur invitation seulement',
  'register.closed.text':
    'L’inscription est fermée pendant la mise en place. Pour créer un compte, ouvrez le lien de votre invitation.',
  'register.done.title': 'Regardez vos e-mails',
  'register.done.text': 'Un lien est parti vers {email}. Ouvrez-le pour confirmer votre adresse.',

  'verify.title': 'Confirmez votre adresse',
  'verify.text': 'Une dernière étape avant de vous connecter.',
  'verify.submit': 'Confirmer mon adresse',
  'verify.done.title': 'Adresse confirmée',
  'verify.done.text': 'Vous pouvez vous connecter.',

  'recover.title': 'Choisir un nouveau mot de passe',
  'recover.text': 'Entrez votre adresse. Si elle a un compte, un lien vous sera envoyé.',
  'recover.submit': 'Envoyer le lien',
  'recover.done.title': 'Regardez vos e-mails',
  'recover.done.text': 'Si {email} a un compte, un lien est en route. Il marche pendant une heure.',

  'resend.title': 'Confirmez votre adresse',
  'resend.text': 'Le lien de confirmation peut être renvoyé.',
  'resend.done.text': 'Si {email} attend une confirmation, un nouveau lien est en route.',

  'reset.title': 'Choisir un nouveau mot de passe',
  'reset.text': 'Vos autres appareils seront déconnectés.',
  'reset.submit': 'Enregistrer le mot de passe',
  'reset.done.title': 'Mot de passe changé',
  'reset.done.text': 'Connectez-vous avec le nouveau.',

  'link.missing.title': 'Ce lien est incomplet',
  'link.missing.text': 'Ouvrez de nouveau le lien de l’e-mail, ou demandez-en un autre.',

  'account.title': 'Votre compte',
  'account.text': 'Vous utilisez l’adresse {email}. Personne d’autre ne la voit.',
  'account.submit': 'Enregistrer',
  'account.saved': 'Enregistré.',
  'account.public': 'Voir ma page publique',
  'account.signOut': 'Se déconnecter',
  'account.tokens': 'Accès pour d’autres programmes',

  'secret.copy': 'Copier',
  'secret.copied': 'Copié',

  'tokens.title': 'Accès pour d’autres programmes',
  'tokens.text':
    'Un jeton permet à un programme de confiance d’agir pour vous, comme une aide IA sur votre ordinateur. Il ouvre seulement ce que vous choisissez ici, jamais votre compte, vos messages ou vos brouillons.',
  'tokens.name': 'À quoi va-t-il servir ?',
  'tokens.name.hint': 'Par exemple : mon aide à la maison.',
  'tokens.scopes': 'Ce qu’il peut faire',
  'tokens.scope.recipe:read': 'Chercher des recettes, sans ce que j’écarte',
  'tokens.scope.kitchen:read': 'Lire mes petites merveilles : dîners partagés, voyages et le reste',
  'tokens.scope.kitchen:write':
    'Y ajouter des choses pour moi. Il ne supprime, n’envoie et ne publie rien',
  'tokens.scope.household:read':
    'Lire ce que je garde chez moi : placard, repas, listes, carnet, recettes gardées, magasins et leurs prix, avec ce que mon foyer partage',
  'tokens.scope.household:write':
    'Y ajouter des choses pour moi, cocher mes listes, voter pour le dîner. Il ne supprime jamais rien',
  'tokens.scope.assistant:run': 'Interroger l’assistant pour moi et lire ses réponses',
  'tokens.days': 'Il marche pendant',
  'tokens.days.7': '7 jours',
  'tokens.days.30': '30 jours',
  'tokens.days.90': '90 jours',
  'tokens.create': 'Créer un jeton',
  'tokens.created':
    'Copiez ce jeton maintenant : il ne sera plus affiché. Gardez-le comme un mot de passe.',
  'tokens.list': 'Vos jetons',
  'tokens.until': 'Marche jusqu’au {date}',
  'tokens.used': 'Dernier usage le {date}',
  'tokens.unused': 'Jamais utilisé',
  'tokens.revoke': 'Révoquer {name}',
  'tokens.revoke.question': 'Arrêter {name} pour de bon ? Le programme qui l’utilise sera refusé.',
  'tokens.revoke.confirm': 'Révoquer',
  'field.scopes.invalid': 'Choisissez au moins une chose qu’il peut faire.',
  'problem.too_many_tokens': 'Vous avez 10 jetons. Révoquez-en un d’abord.',

  'cook.empty': 'Pas encore de présentation.',
  'cook.missing.title': 'Personne à ce nom',
  'cook.missing.text': 'Cette page n’existe pas, ou n’existe plus.',

  'invitations.title': 'Invitations',
  'invitations.text': 'Chaque lien ouvre un compte et marche pendant sept jours.',
  'invitations.create': 'Créer un lien',
  'invitations.link': 'Nouveau lien. Copiez-le maintenant : il ne sera plus affiché.',
  'invitations.empty': 'Pas encore d’invitation.',
  'invitations.created': 'Créée',
  'invitations.state': 'État',
  'invitations.used': 'Utilisée par {handle}',
  'invitations.waiting': 'Marche jusqu’au {date}',
  'invitations.expired': 'Expirée',
  'forbidden.title': 'Réservé à l’administration',
  'forbidden.text': 'Votre compte ne peut pas ouvrir cette page.',

  'problem.credentials_invalid': 'L’adresse ou le mot de passe est faux.',
  'problem.email_not_verified':
    'Confirmez d’abord votre adresse. Le lien est dans l’e-mail que vous avez reçu.',
  'problem.invitation_invalid': 'Cette invitation a expiré ou a déjà servi.',
  'problem.email_taken': 'Un compte utilise déjà cette adresse.',
  'problem.handle_taken': 'Quelqu’un utilise déjà ce nom.',
  'problem.link_invalid': 'Ce lien a expiré ou a déjà servi.',
  'problem.unauthorized': 'Votre session est terminée. Connectez-vous de nouveau.',
};
