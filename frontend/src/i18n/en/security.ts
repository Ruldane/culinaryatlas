/** Texts about the second factor, the data of a person, and the end of an account. */
export const security = {
  'field.code': 'Code',
  'field.code.hint': 'Six digits from your authenticator application, or a recovery code.',

  'signIn.code': 'This account asks for a second proof. Enter the code of your phone.',

  'security.title': 'Second proof at sign-in',
  'security.text':
    'With it, a stolen password is not enough: signing in also takes a code from your phone.',
  'security.why.administrator':
    'You look after other people’s words and data, so this site asks for it. Until it is on, the pages of administrators stay closed.',
  'security.start': 'Set it up',
  'security.scan.title': 'Scan this with your phone',
  'security.scan.text':
    'Any authenticator application works. It then shows six digits that change every 30 seconds.',
  'security.scan.picture': 'QR code for your authenticator application',
  'security.scan.key': 'You cannot scan it? Type this key in the application instead.',
  'security.confirm': 'Turn it on',
  'security.codes.title': 'It is on. Keep these codes',
  'security.codes.text':
    'Each one opens your account once if you lose your phone. They will not be shown again: write them down, away from your phone.',
  'security.codes.copy': 'Copy the codes',
  'security.codes.done': 'I have kept them',
  'security.on': 'The second proof is on. Signing in takes your password and a code.',
  'security.off.title': 'Turn it off',
  'security.off.text': 'Your password alone will open your account again.',
  'security.off': 'Turn it off',

  'account.security': 'Second proof at sign-in',
  'account.data': 'My data, and closing my account',

  'data.title': 'Your data',
  'data.text': 'What this site keeps about you is yours. Take it with you, or make it disappear.',
  'data.export.title': 'Take a copy',
  'data.export.text':
    'One file with your account, recipes, lists, comments, messages and questions to the assistant. A program can read it (JSON).',
  'data.export': 'Download my data',
  'data.export.done': 'The file is in your downloads.',
  'data.delete.title': 'Close the account',
  'data.delete.text':
    'Your recipes, photos, comments, messages and lists are deleted at once, for you and for everyone. Nobody can bring them back. Take a copy first if you want to keep something.',
  'data.delete.open': 'Close my account',
  'data.delete': 'Delete everything',
  'data.gone.title': 'Your account is closed',
  'data.gone.text':
    'Everything you wrote here is deleted. An email confirms it. Thank you for the meals.',

  'forbidden.second.title': 'One more lock first',
  'forbidden.second.text':
    'The pages of administrators open once your account asks for a second proof at sign-in.',
  'forbidden.second.go': 'Set up the second proof',

  'problem.code_required': 'Enter the code of your authenticator application too.',
  'problem.code_invalid': 'This code is wrong or was already used. Wait for the next one.',
  'problem.password_wrong': 'This password is wrong.',
  'problem.second_factor_on': 'The second proof is already on.',
  'problem.second_factor_not_started': 'This took too long. Start again.',
  'problem.second_factor_required': 'Set up the second proof of your account first.',
  'problem.last_administrator':
    'You are the only administrator. Invite another one before you close your account.',
} as const;
