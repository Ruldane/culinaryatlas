import type { security as en } from '../en/security';

export const security: Record<keyof typeof en, string> = {
  'field.code': 'Code',
  'field.code.hint':
    'Les six chiffres de votre application d’authentification, ou un code de secours.',

  'signIn.code': 'Ce compte demande une deuxième preuve. Entrez le code de votre téléphone.',

  'security.title': 'Deuxième preuve à la connexion',
  'security.text':
    'Avec elle, un mot de passe volé ne suffit plus : il faut aussi un code de votre téléphone.',
  'security.why.administrator':
    'Vous veillez sur les mots et les données des autres, alors ce site la demande. Sans elle, les pages d’administration restent fermées.',
  'security.start': 'La mettre en place',
  'security.scan.title': 'Scannez ceci avec votre téléphone',
  'security.scan.text':
    'Toute application d’authentification convient. Elle montre ensuite six chiffres qui changent toutes les 30 secondes.',
  'security.scan.picture': 'Code QR pour votre application d’authentification',
  'security.scan.key': 'Impossible de le scanner ? Tapez cette clé dans l’application.',
  'security.confirm': 'L’activer',
  'security.codes.title': 'C’est activé. Gardez ces codes',
  'security.codes.text':
    'Chacun ouvre votre compte une fois si vous perdez votre téléphone. Ils ne seront plus affichés : notez-les, loin du téléphone.',
  'security.codes.copy': 'Copier les codes',
  'security.codes.done': 'Je les ai gardés',
  'security.on':
    'La deuxième preuve est active. La connexion demande votre mot de passe et un code.',
  'security.off.title': 'La désactiver',
  'security.off.text': 'Votre mot de passe suffira de nouveau pour ouvrir votre compte.',
  'security.off': 'La désactiver',

  'account.security': 'Deuxième preuve à la connexion',
  'account.data': 'Mes données et la fermeture du compte',

  'data.title': 'Vos données',
  'data.text': 'Ce que ce site garde sur vous est à vous. Emportez-le, ou faites-le disparaître.',
  'data.export.title': 'Prendre une copie',
  'data.export.text':
    'Un seul fichier avec votre compte, vos recettes, listes, commentaires, messages et questions à l’assistant. Un programme peut le lire (JSON).',
  'data.export': 'Télécharger mes données',
  'data.export.done': 'Le fichier est dans vos téléchargements.',
  'data.delete.title': 'Fermer le compte',
  'data.delete.text':
    'Vos recettes, photos, commentaires, messages et listes sont supprimés tout de suite, pour vous et pour tout le monde. Personne ne peut les faire revenir. Prenez d’abord une copie si vous voulez garder quelque chose.',
  'data.delete.open': 'Fermer mon compte',
  'data.delete': 'Tout supprimer',
  'data.gone.title': 'Votre compte est fermé',
  'data.gone.text':
    'Tout ce que vous avez écrit ici est supprimé. Un e-mail le confirme. Merci pour les repas.',

  'forbidden.second.title': 'Encore un verrou',
  'forbidden.second.text':
    'Les pages d’administration s’ouvrent quand votre compte demande une deuxième preuve à la connexion.',
  'forbidden.second.go': 'Mettre en place la deuxième preuve',

  'problem.code_required': 'Entrez aussi le code de votre application d’authentification.',
  'problem.code_invalid': 'Ce code est faux ou a déjà servi. Attendez le suivant.',
  'problem.password_wrong': 'Ce mot de passe est faux.',
  'problem.second_factor_on': 'La deuxième preuve est déjà active.',
  'problem.second_factor_not_started': 'Le délai est passé. Recommencez.',
  'problem.second_factor_required': 'Mettez d’abord en place la deuxième preuve de votre compte.',
  'problem.last_administrator':
    'Vous êtes la seule personne à administrer ce site. Invitez-en une autre avant de fermer votre compte.',
};
