/** Les textes des idées : gaspillage, prochain achat, table, horaire, cousins. */
export const ideas = {
  'kitchen.waste': 'Rien ne se perd',
  'kitchen.waste.text': 'Des dîners pour la semaine qui utilisent d’abord ce qui périme.',
  'kitchen.nextBuys': 'Un seul achat',
  'kitchen.nextBuys.text': 'L’achat qui ouvre le plus de recettes.',
  'kitchen.table': 'Une table pour tous',
  'kitchen.table.text': 'Dites ce que chaque invité ne mange pas, et trouvez des plats pour tous.',

  'waste.title': 'Rien ne se perd',
  'waste.text': 'Votre placard a des dates. Voici des dîners qui utilisent d’abord le plus urgent.',
  'waste.empty': 'Rien dans votre placard ne périme dans les dix prochains jours.',
  'waste.empty.pantry': 'Ajouter des dates dans le placard',
  'waste.saves': 'Sauve {names}',
  'waste.by': '{name} (jusqu’au {date})',
  'waste.left': 'Aucune recette trouvée pour : {names}. À cuisiner ou congeler vite.',
  'waste.plan': 'Mettre ces dîners dans ma semaine',
  'waste.plan.question': 'Ajouter {count} dîners au planning ?',
  'waste.plan.yes': 'Ajouter',
  'waste.planned': 'C’est fait : ces dîners sont dans votre semaine.',
  'waste.planned.see': 'Voir la semaine',

  'nextBuys.title': 'Un seul achat',
  'nextBuys.text': 'Avec ce que vous avez : {ready}. Un achat de plus ouvrirait celles-ci.',
  'nextBuys.empty':
    'Aucun achat seul n’ouvre une nouvelle recette. Remplissez un peu le placard, puis revenez.',
  'nextBuys.opens': 'ouvre {recipes}',

  'table.title': 'Une table pour tous',
  'table.text':
    'Ajoutez chaque invité avec ce qu’il ne mange pas. Les noms restent sur cette page : seuls les aliments sont envoyés, et rien n’est gardé.',
  'table.guest': 'Invité {number}',
  'table.name': 'Prénom',
  'table.groups': 'Ne mange pas',
  'table.foods': 'Autres aliments',
  'table.foods.hint': 'Séparez-les par des virgules.',
  'table.add': 'Ajouter un invité',
  'table.remove': 'Retirer {name}',
  'table.submit': 'Trouver des plats pour tous',
  'table.suits': 'Tout le monde peut manger',
  'table.suits.none': 'Aucun plat de l’atlas ne convient à tous. Regardez ceux qui y sont presque.',
  'table.almost': 'Presque : une chose à changer',
  'table.conflict': 'Pour {name}, changer {foods}',
  'table.unchecked': 'À vérifier vous-même : {names}.',
  'table.warning':
    'L’atlas lit le nom des ingrédients, pas les étiquettes. En cas d’allergie, lisez chaque emballage.',

  'timeline.title': 'Tout chaud en même temps',
  'timeline.text':
    'Un seul plan pour tous les plats, compté à rebours depuis le moment de passer à table.',
  'timeline.none': 'Mettez au moins une recette dans votre panier, puis revenez.',
  'timeline.toBasket': 'Aller au panier',
  'timeline.serve': 'Dîner à',
  'timeline.start': 'Commencez à {time}. Il faut {duration}.',
  'timeline.now': 'Tout servir',
  'timeline.hands': 'Vos mains',
  'timeline.alone': 'Cuit tout seul',
  'timeline.estimated': 'environ {duration}',
  'timeline.note':
    'Les durées marquées « environ » ne sont pas dans les recettes : ce sont des estimations. Lisez chaque recette une fois avant de commencer.',

  'cousins.title': 'Ses cousins dans le monde',
  'cousins.text': 'D’autres cuisines, la même idée.',
  'cousins.shared': 'En commun : {names}',
} as const;
