import type { reading as en } from '../en/reading';

export const reading: Record<keyof typeof en, string> = {
  'language.label': 'Langue',

  'translate.ask': 'Traduire cette recette',
  'translate.waiting': 'Une IA traduit. Cela peut prendre une minute.',
  'translate.done': 'Traduite par une IA. Les quantités et les temps viennent de l’originale.',
  'translate.original': 'Voir l’originale',
  'translate.translated': 'Voir la traduction',
  'translate.failed': 'La traduction n’a pas passé nos contrôles, ou l’IA n’a pas répondu.',
  'translate.again': 'Réessayer',
  'translate.none': 'Cette recette n’a pas encore de traduction. Voici l’originale.',

  'measures.metric': 'Convertir en grammes, millilitres et °C',

  'voice.read': 'Lire les étapes à voix haute',
  'voice.read.none': 'Ce navigateur ne sait pas lire à voix haute.',
  'voice.listen': 'Écouter ma voix',
  'voice.listen.question':
    'Votre navigateur peut envoyer ce qu’il entend à l’entreprise qui le fabrique, pour le changer en mots. Ce site ne reçoit et ne garde aucun son. Dites « suivant », « retour », « répète » ou « stop ». L’écoute s’arrête quand vous quittez cette page.',
  'voice.listen.confirm': 'Commencer l’écoute',
  'voice.listen.stop': 'Arrêter l’écoute',
  'voice.listen.none': 'Ce navigateur ne sait pas écouter. Les boutons font la même chose.',
  'voice.listening': 'À l’écoute. Dites « suivant », « retour », « répète » ou « stop ».',
  'voice.heard': 'Entendu : {words}',
  'voice.error.not_allowed': 'Le micro n’est pas autorisé. Les boutons font la même chose.',
  'voice.error.failed': 'L’écoute ne marche plus. Les boutons font la même chose.',
  'voice.commands.next': 'suivant, suivante, étape suivante, continue, continuer',
  'voice.commands.back': 'retour, précédent, précédente, étape précédente, avant',
  'voice.commands.repeat': 'répète, répéter, répétez, encore',
  'voice.commands.stop': 'stop, arrête, arrêter, silence',

  'shelf.link': 'Ajouter avec une photo',
  'shelf.title': 'Ajouter avec une photo',
  'shelf.text':
    'Prenez en photo vos étagères ou vos courses. Une IA nomme les aliments qu’elle reconnaît, et vous vérifiez chaque ligne. Rien n’est ajouté sans votre accord.',
  'shelf.privacy':
    'La photo est envoyée au service qui fait marcher l’IA, sans son lieu ni sa date, puis supprimée de ce site. Évitez les visages, les courriers et les médicaments.',
  'shelf.choose': 'Choisir ou prendre une photo',
  'shelf.reading': 'Lecture de la photo. Cela peut prendre une minute.',
  'shelf.found': 'Est-ce juste ?',
  'shelf.found.text':
    'L’IA peut se tromper, et elle ne voit pas si un aliment est encore bon. Corrigez les noms, et décochez ce qu’il ne faut pas ajouter. Les noms restent en anglais, pour trouver des recettes.',
  'shelf.sure': 'Ajouter {name}',
  'shelf.name': 'Nom',
  'shelf.unsure': 'Pas sûr',
  'shelf.nothing': 'L’IA n’a reconnu aucun aliment sur cette photo.',
  'shelf.submit': 'Ajouter ce qui est coché',
  'shelf.again': 'Prendre une autre photo',
  'shelf.failed': 'Cette photo n’a pas pu être lue',
  'shelf.manual': 'Ajouter à la main',
  'shelf.tick': 'Cochez au moins une ligne.',
  'shelf.off': 'Les photos ne vous sont pas encore ouvertes. Vous pouvez tout ajouter à la main.',
  'problem.model_off': 'L’IA ne vous est pas encore ouverte.',
  'problem.model_unavailable': 'L’IA ne répond pas en ce moment. Réessayez dans quelques minutes.',
  'problem.model_refused': 'L’IA a refusé cette photo.',
  'problem.model_invalid': 'La réponse de l’IA n’était pas utilisable. Réessayez.',
  'problem.budget_spent': 'L’IA a fait tout ce qu’elle pouvait aujourd’hui. Revenez demain.',
  'problem.interrupted': 'Cette demande a été interrompue. Réessayez.',
  'problem.image_broken': 'Cette photo est abîmée. Choisissez-en une autre.',
};
