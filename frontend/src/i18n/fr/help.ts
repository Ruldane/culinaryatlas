import type { help as en } from '../en/help';

export const help: Record<keyof typeof en, string> = {
  'help.title': 'Comment ça marche',
  'help.door': 'Comment ça marche : {name}',
  'help.understood': 'J’ai compris',
  'help.does': 'Ce que ça fait',
  'help.asks': 'Ce que vous donnez',
  'help.gives': 'Ce que vous obtenez à la fin',

  'help.assistant.does': 'Une envie, dite avec vos mots, devient des recettes.',
  'help.assistant.asks':
    'Une phrase, comme « quelque chose de chaud, sans lait, en 30 minutes ». Ce que vous ne mangez jamais est déjà compté, si vous l’avez noté dans Goûts et allergies.',
  'help.assistant.gives':
    'Des recettes de l’atlas qui conviennent, ou une nouvelle recette si vous la demandez. Elle dit alors qu’une IA l’a écrite, et reste privée quand vous la gardez.',

  'help.match.does': 'Compare ce que vous avez avec toutes les recettes.',
  'help.match.asks': 'Les aliments que vous avez, un par ligne.',
  'help.match.gives':
    'D’abord les recettes qui demandent le moins de courses. Chacune dit ce que vous avez et ce qui manque.',

  'help.discover.does': 'Trouve des recettes que vous ne gardez pas encore.',
  'help.discover.asks':
    'Rien. Si vous êtes d’accord, ce que vous gardez, aimez et suivez aide à mieux choisir.',
  'help.discover.gives':
    'Quelques recettes, chacune avec sa raison, comme « Du Maroc, comme votre tajine de poulet ».',

  'help.table.does': 'Cherche des plats que chaque invité peut manger.',
  'help.table.asks':
    'Chaque invité, avec ce qu’il ne mange pas. Les noms ne quittent jamais la page.',
  'help.table.gives':
    'Les plats qui conviennent à tous, puis ceux qui demandent un seul changement, et pour qui. En cas d’allergie, lisez quand même les emballages.',

  'help.pantry.does': 'Retient ce que vous avez chez vous. D’autres outils partent de là.',
  'help.pantry.asks':
    'Chaque aliment et, si vous voulez, sa quantité et la date écrite sur l’emballage.',
  'help.pantry.gives':
    'Ce qu’il faut utiliser d’abord, et les recettes possibles maintenant. Un aliment dont la date est passée n’est plus compté.',

  'help.basket.does': 'Transforme les recettes que vous y mettez en une seule liste de courses.',
  'help.basket.asks':
    'Les recettes, pour combien de personnes et, si vous voulez, le magasin où vous allez.',
  'help.basket.gives':
    'Ce qu’il faut acheter, rayon par rayon, sur papier ou sur votre téléphone, et ce que cela coûte à peu près dans ce magasin. Chaque prix dit où il a été vu, et quand.',

  'help.home.does':
    'Il réunit ceux qui vivent avec vous autour d’un placard, d’une semaine et d’une liste de courses.',
  'help.home.asks': 'Un nom pour la porte, puis un lien par personne. Chacune a son propre compte.',
  'help.home.gives':
    'Ce que l’un coche, tous le voient. Goûts, allergies, journal et messages restent personnels.',

  'help.vote.does': 'Il demande à tout le foyer quel plat cuisiner.',
  'help.vote.asks':
    'Deux ou trois plats, ou aucun, et le temps pour répondre. Puis une voix chacun.',
  'help.vote.gives': 'Un gagnant, que vous mettez au menu avec un bouton.',

  'help.batch.does':
    'Il transforme une seule cuisson en plusieurs dîners, sans le même plat deux soirs de suite.',
  'help.batch.asks':
    'Un à trois plats, un jour aux fourneaux, et le nombre de repas que vous voulez en tirer.',
  'help.batch.gives':
    'Des repas dans votre semaine, une seule liste de courses, et un rappel pour sortir la boîte du congélateur.',

  'help.little-chefs.does': 'Il partage une recette entre un enfant et vous, étape par étape.',
  'help.little-chefs.asks': 'Une recette et un âge : 3 à 5, 6 à 8 ou 9 à 12 ans.',
  'help.little-chefs.gives':
    'Pour chaque étape, qui la fait et pourquoi. Quand le site n’est pas sûr, il dit ensemble.',

  'help.book.does': 'Il fait un livre de pages A5 avec les recettes que vous choisissez.',
  'help.book.asks':
    'Vos recettes, leur ordre, un titre et quelques mots. Vos notes seulement si vous le voulez.',
  'help.book.gives':
    'Un PDF avec une couverture, un sommaire, les photos et les noms de ceux qu’il faut remercier.',

  'help.school.does': 'Elle montre les gestes que les recettes nomment sans les expliquer.',
  'help.school.asks':
    'Rien. Touchez un geste ici, ou un mot souligné d’une vague dans une recette.',
  'help.school.gives': 'Un dessin animé, trois mouvements et l’erreur à éviter.',

  'help.reminders.does':
    'Il dit quoi faire la veille, pour que les pois chiches aient trempé et que la viande soit décongelée.',
  'help.reminders.asks': 'Des repas prévus et, dans le placard, ce qui est au congélateur.',
  'help.reminders.gives':
    'La bonne ligne de la recette le bon soir, une ligne dans vos nouvelles, et un fichier pour l’agenda de votre téléphone.',

  'help.pocket.does':
    'Il garde vos listes et vos dernières recettes sur cet appareil, pour un endroit sans réseau.',
  'help.pocket.asks': 'Une visite avec le réseau. Installer le site est un choix.',
  'help.pocket.gives':
    'Une icône sur votre écran, des recettes qui s’ouvrent partout, et des coches jamais perdues.',

  'help.receipt.does':
    'Il range tout un sac de courses dans le placard, et retient le prix de chaque chose.',
  'help.receipt.asks':
    'Une photo du ticket, ou quelques lignes à la main, et votre œil sur chaque ligne.',
  'help.receipt.gives':
    'Un placard rempli, de vrais prix pour votre panier, et le coût d’une assiette sur chaque recette.',

  'help.shopping.does': 'Garde vos listes de courses.',
  'help.shopping.asks':
    'Une semaine de repas prévus, qui remplit la liste pour vous, ou des lignes que vous écrivez.',
  'help.shopping.gives':
    'Ce qu’il faut acheter, additionné, et à part ce qu’il faut d’abord vérifier chez vous. Au retour, un bouton range vos achats dans les placards.',

  'help.plan.does': 'Contient les repas de votre semaine.',
  'help.plan.asks': 'Sur une recette, choisissez un jour, un repas et le nombre de personnes.',
  'help.plan.gives':
    'Votre semaine d’un coup d’œil, et une seule liste de courses pour tout, sans ce que vous avez déjà.',

  'help.waste.does':
    'Cherche dans vos placards les aliments dont la date arrive dans les dix jours, et trouve des dîners qui les utilisent.',
  'help.waste.asks': 'Seulement les dates notées dans vos placards.',
  'help.waste.gives':
    'Au plus un dîner par jour, l’aliment le plus urgent d’abord, avec ce que chaque dîner sauve. Rien n’entre dans votre semaine sans votre accord.',

  'help.nextBuys.does':
    'Lit les recettes à qui il ne manque qu’une chose, et compte ce qui revient le plus souvent.',
  'help.nextBuys.asks': 'Seulement ce qui est dans vos placards.',
  'help.nextBuys.gives':
    'Les achats qui ouvrent le plus de nouvelles recettes. Par exemple, un lait de coco peut ouvrir cinq dîners.',

  'help.saved.does': 'Garde les recettes que vous voulez retrouver.',
  'help.saved.asks': 'Sur une recette, ajoutez-la à vos favoris ou rangez-la dans une collection.',
  'help.saved.gives':
    'Vos favoris et vos collections au même endroit. Personne d’autre ne les voit.',

  'help.family.does': 'Sauve une recette qui n’existe que sur une fiche ou dans une mémoire.',
  'help.family.asks': 'Une photo nette de la fiche, ou la recette racontée avec vos mots.',
  'help.family.gives':
    'Une recette privée à corriger, à côté des mots d’origine. Ce qui n’a pas pu être lu revient en question. Rien n’est inventé.',

  'help.journal.does': 'Retient les plats que vous avez cuisinés.',
  'help.journal.asks':
    'Sous une recette, dites quand vous l’avez faite, comment c’était et quoi changer la prochaine fois.',
  'help.journal.gives':
    'L’histoire de vos repas. Quand vous rouvrez la recette, elle vous rappelle vos conseils. Vous seul les voyez.',

  'help.passport.does': 'Dessine votre tour du monde, plat après plat.',
  'help.passport.asks': 'Rien ici. Chaque plat noté dans le carnet compte.',
  'help.passport.gives':
    'Un tampon par pays, votre avancée sur chaque continent, et des idées pour le prochain pays.',

  'help.studio.does': 'C’est là que vous écrivez vos propres recettes.',
  'help.studio.asks':
    'Un titre, des ingrédients et des étapes, et une photo si vous en avez une. Vous pouvez arrêter et revenir plus tard.',
  'help.studio.gives':
    'Un brouillon que vous seul voyez. Quand vous l’envoyez, un administrateur le lit, puis il paraît sur le site.',

  'help.feed.does': 'Rassemble les recettes des personnes que vous suivez.',
  'help.feed.asks': 'Sur la page d’une personne, choisissez « Suivre ».',
  'help.feed.gives': 'Leurs nouvelles recettes, la plus récente d’abord.',

  'help.messages.does': 'Permet de parler en privé avec une autre personne qui cuisine.',
  'help.messages.asks':
    'Suivez la personne, puis écrivez-lui depuis sa page. Elle doit accepter les messages.',
  'help.messages.gives':
    'Une conversation sur le site, entre vous deux. Aucun e-mail n’est envoyé : un nouveau message apparaît dans les nouvelles.',

  'help.preferences.does': 'Dit à tous les outils ce que vous ne voulez jamais voir proposé.',
  'help.preferences.asks':
    'Cochez vos allergènes, régimes et aliments, la taille de votre table et vos appareils.',
  'help.preferences.gives':
    'Des propositions sans ces aliments, et le bon nombre de parts. Le site lit des noms, pas des étiquettes : en cas d’allergie, vérifiez les emballages.',

  'help.dinners.does':
    'Il permet à deux cuisines éloignées de préparer le même plat en même temps.',
  'help.dinners.asks':
    'Choisissez un plat et une heure, puis envoyez le lien à l’autre personne. Elle n’a pas besoin de compte.',
  'help.dinners.gives':
    'Une seule table sur deux écrans : les mêmes étapes aux mêmes heures, où en est l’autre, et la même seconde pour passer à table. Le site n’envoie rien tout seul.',

  'help.postcards.does': 'Il transforme un plat en carte postale, avec le timbre de son pays.',
  'help.postcards.asks':
    'Choisissez le plat, écrivez un prénom et quelques mots, puis envoyez le lien par le moyen que vous aimez.',
  'help.postcards.gives':
    'Une carte qui s’ouvre sans compte pendant 90 jours. Vous apprenez quand elle est ouverte, et la personne qui la reçoit peut la jeter.',

  'help.time.does': 'Il montre les plats que chaque pays pouvait cuisiner à une année du passé.',
  'help.time.asks':
    'Changez l’année, puis choisissez un pays sur la carte ou dans la liste. Chaque aliment qui n’était pas encore là vient avec sa date et sa source.',
  'help.time.gives':
    'Une carte qui se colore à mesure que voyagent les tomates, les piments et le blé. Rien n’est enregistré.',

  'help.memories.does': 'Il cherche un plat que vous avez mangé un jour et jamais retrouvé.',
  'help.memories.asks':
    'Racontez le souvenir, puis répondez à trois questions au plus par tour, en quatre tours au plus.',
  'help.memories.gives':
    'Des pistes avec leur degré de confiance, liées à une recette de l’atlas quand elle existe. C’est une IA qui suppose, et elle le dit. L’enquête est oubliée après 7 jours.',

  'help.journey.does':
    'Il vous emmène autour du monde en 80 dîners, ou autant qu’il y a de pays ici.',
  'help.journey.asks':
    'Partez, cuisinez un plat du pays suivant, et dites-le sur sa page. Le ballon repart.',
  'help.journey.gives':
    'Une carte qui se colore, et un carnet à imprimer quand vous voulez. Les dîners restent aussi dans votre journal.',

  'help.duels.does':
    'Il règle les querelles de famille : laquelle des deux versions d’un plat est la meilleure ?',
  'help.duels.asks':
    'Choisissez deux recettes et un dernier jour. Cuisinez les deux, notez-les dans votre journal, puis votez.',
  'help.duels.gives':
    'Un score visible après votre vote, et un vainqueur à la fin. Votre nom n’est jamais montré.',

  'help.weather.does':
    'Il trouve les pays où ce mois ressemble d’habitude à votre ciel, et ce qu’on y cuisine.',
  'help.weather.asks': 'Choisissez le ciel, la température et le mois.',
  'help.weather.gives':
    'Des plats qui réchauffent s’il fait froid, plus légers s’il fait chaud. Le site ne demande pas où vous êtes.',

  'help.suppers.does': 'Il transforme un dîner chez vous en restaurant d’un soir.',
  'help.suppers.asks':
    'Donnez-lui un nom, écrivez une carte, choisissez la monnaie de la soirée (sourires, chansons, câlins). Puis envoyez le lien : vos amis réservent, sans compte.',
  'help.suppers.gives':
    'Les réservations avec ce que chacun évite, une carte à imprimer, et une addition pour rire par table. Personne ne paie rien.',

  'help.ghosts.does': 'Elle cache le nom d’une recette, et vous le trouvez.',
  'help.ghosts.asks':
    'Appelez un fantôme. Il dit d’abord quels allergènes il contient, puis donne des indices : ingrédients, pays, étapes. Dites un nom quand vous pensez savoir.',
  'help.ghosts.gives':
    'La recette, dès que vous la nommez ou abandonnez. Vos goûts sont respectés, et une recette ne revient jamais.',

  'help.capsules.does':
    'Elle garde des mots, une voix et un plat pour quelqu’un, jusqu’au jour que vous choisissez.',
  'help.capsules.asks':
    'Écrivez un prénom, vos mots et un jour, jusqu’à 30 ans plus tard. Enregistrez votre voix si vous voulez. Puis fermez le bocal.',
  'help.capsules.gives':
    'Un lien à donner. Avant le jour, il compte seulement les jours : vous non plus ne pouvez pas lire la capsule. Vous pouvez la supprimer à tout moment. Elle vit aussi longtemps que ce site et votre compte.',
};
