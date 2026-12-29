import type { legal as en } from '../en/legal';

export const legal: Record<keyof typeof en, string> = {
  'app.privacy': 'Confidentialité',
  'app.rules': 'Règles de la maison',
  'legal.draft':
    'Brouillon. Une personne qui connaît le droit doit relire cette page avant l’ouverture du site au public.',

  'privacy.title': 'Confidentialité',
  'privacy.text': 'Ce que ce site garde sur vous, pourquoi, et combien de temps.',
  'privacy.keep.title': 'Ce qui est gardé',
  'privacy.keep.account':
    'Votre adresse e-mail, pour vous connecter et vous écrire au sujet de votre compte. Personne d’autre ne la voit. Votre mot de passe est gardé sous une forme impossible à relire.',
  'privacy.keep.words':
    'Ce que vous écrivez ou choisissez : profil, recettes, photos, commentaires, réactions, messages, listes, garde-manger, repas, carnet de cuisine, livre de famille, goûts, dîners partagés, cartes postales, votre voyage, duels et votes, restaurants d’un soir avec les réservations de vos invités, recettes fantômes, capsules avec leurs mots et leur voix, et questions à l’assistant.',
  'privacy.keep.cookie':
    'Un seul cookie, qui vous garde connecté pendant 30 jours. Votre langue, votre panier et vos préférences d’affichage restent dans votre navigateur, avec une copie de vos listes et des dernières recettes ouvertes, pour un endroit sans réseau. La déconnexion efface cette copie. Pas de publicité, pas de mesure des visites, aucune autre entreprise dans les pages.',
  'privacy.keep.photo': 'Les photos perdent le lieu et la date que l’appareil y cache.',
  'privacy.see.title': 'Qui le voit',
  'privacy.see.public':
    'Tout le monde voit votre page publique, vos recettes publiées et vos commentaires.',
  'privacy.see.messages':
    'Les messages sont pour les deux personnes qui les écrivent. Ils ne sont pas chiffrés de bout en bout. L’administration lit un message seulement quand l’une des deux le signale.',
  'privacy.see.private':
    'Vos listes, votre garde-manger, vos repas, votre carnet de cuisine, vos magasins et vos goûts sont pour vous seul. Si vous rejoignez un foyer partagé, les personnes de ce foyer voient et changent le garde-manger, les repas et les listes, et rien d’autre. Rien n’est vendu, et rien n’entraîne un modèle.',
  'privacy.assistant.title': 'L’assistant',
  'privacy.assistant.text':
    'Une question à l’assistant, une photo de votre étagère, d’un ticket de caisse ou d’une fiche de recette, une recette racontée, une recette envoyée sans son temps, ses portions ou sa difficulté, ou un appel à l’aide en cuisine part chez Anthropic, l’entreprise qui fait le modèle, avec ce que vous écartez de vos repas, le nombre de personnes et les recettes trouvées. Quand vous lui demandez de trouver des prix, le nom, la ville et le pays du magasin et les aliments y partent aussi, et Anthropic cherche sur le web avec eux. Votre nom, votre adresse et vos messages ne sont jamais envoyés. Anthropic peut garder ces demandes 30 jours, pour la sécurité.',
  'privacy.time.title': 'Combien de temps',
  'privacy.time.account':
    'Votre compte et ce que vous avez écrit : jusqu’à ce que vous les supprimiez. C’est aussi vrai d’une capsule, quel que soit son jour, et de la voix qu’elle contient.',
  'privacy.time.shelf':
    'Les photos de votre étagère et de vos tickets : le temps de les lire, un jour au plus.',
  'privacy.time.kitchen':
    'Les recettes racontées ou photographiées, les souvenirs d’un plat perdu, les appels à l’aide en cuisine et les recherches de prix : 7 jours. La photo d’une fiche part dès qu’elle est lue.',
  'privacy.time.links':
    'Dîners partagés, avec le prénom donné par un invité : 30 jours après le dîner. Restaurants d’un soir, avec ce que chaque invité a donné (prénom, nombre, aliments à éviter) : 30 jours après la soirée. Cartes postales : 90 jours. La personne qui en reçoit une peut la supprimer.',
  'privacy.time.assistant':
    'Les conversations avec l’assistant : 180 jours après la dernière question.',
  'privacy.time.news': 'Les nouvelles sur votre page : 90 jours.',
  'privacy.time.reports':
    'Les signalements : un an après leur clôture. Les décisions de modération : deux ans.',
  'privacy.time.backups':
    'Les sauvegardes : 30 jours. Ce que vous supprimez en sort ensuite, et est supprimé de nouveau si l’une d’elles sert un jour.',
  'privacy.rights.title': 'Ce que vous pouvez faire',
  'privacy.rights.text':
    'Vous pouvez lire, corriger, copier et supprimer vos données vous-même, à tout moment, sans rien demander à personne.',
  'privacy.rights.go': 'Copier ou supprimer mes données',

  'rules.title': 'Règles de la maison',
  'rules.text': 'Quelques habitudes qui gardent la table agréable et les recettes honnêtes.',
  'rules.people.title': 'Avec les gens',
  'rules.people.text':
    'Parlez du plat, pas de la personne qui l’a fait. Pas d’insultes, pas de menaces, pas de publicité, et la vie privée de personne.',
  'rules.recipes.title': 'Avec les recettes et les photos',
  'rules.recipes.text':
    'Publiez ce que vous avez écrit et photographié, ou ce que sa licence permet de partager, et dites d’où cela vient. Une personne lit chaque recette avant sa publication.',
  'rules.safety.title': 'Avec la nourriture',
  'rules.safety.text':
    'Ne cachez jamais un ingrédient qui peut rendre malade. Une recette qui conserve, fait fermenter ou cuit à basse température doit dire comment elle reste sûre.',
  'rules.limits.title': 'Ce que ce site ne peut pas promettre',
  'rules.limits.text':
    'Une recette ou une réponse peut être fausse, aussi sur les allergies. Lisez les étiquettes, vérifiez la température, et demandez à un médecin quand votre santé en dépend.',
  'rules.after.title': 'Quand une règle est brisée',
  'rules.after.text':
    'Tout le monde peut signaler une recette, un commentaire, un message ou une personne. L’administration peut le cacher ou suspendre le compte, et dit pourquoi. Vous pouvez répondre une fois à chaque décision.',
  'rules.made.title': 'De quoi ce site est fait',
  'rules.made.text':
    'Chaque recette et chaque photo nomme son auteur et sa licence. La carte vient de Natural Earth, dans le domaine public. Les caractères et les programmes ont leurs propres licences.',
  'rules.made.go': 'Lire les licences',
};
