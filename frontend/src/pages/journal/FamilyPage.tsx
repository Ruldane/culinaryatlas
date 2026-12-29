import { useId } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { HelpProblem } from '@/features/kitchenHelp/HelpProblem';
import { KeptRecipe } from '@/features/kitchenHelp/KeptRecipe';
import { useKitchenHelp } from '@/features/kitchenHelp/useKitchenHelp';
import { HowItWorks } from '@/features/help/HowItWorks';
import { t } from '@/i18n';
import { dataOf, readRecipeCard, tellRecipe } from '@/lib/api';

import styles from './family.module.css';

export function FamilyPage() {
  return (
    <RequireUser>
      {() => (
        <div className={styles.page}>
          <PageTitle>{t('family.title')}</PageTitle>
          <header>
            <h1>{t('family.title')}</h1>
            <HowItWorks tool="family" />
            <p>{t('family.text')}</p>
          </header>
          <CardReader />
          <StoryTeller />
        </div>
      )}
    </RequireUser>
  );
}

function CardReader() {
  const id = useId();
  const { ask, help, problem, working } = useKitchenHelp((file: File) =>
    dataOf(readRecipeCard({ body: file })),
  );
  return (
    <section aria-labelledby="card-title">
      <h2 id="card-title">{t('family.card')}</h2>
      <p>{t('family.card.text')}</p>
      <p>
        <strong>{t('family.privacy')}</strong>
      </p>
      {!working && (
        <div className={styles.choose}>
          <label htmlFor={id}>{t(help ? 'family.card.again' : 'family.card.choose')}</label>
          <input
            id={id}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={({ target }) => {
              const [file] = target.files ?? [];
              // The same file can be chosen again after a problem.
              target.value = '';
              // A refusal is shown below.
              if (file) ask(file).catch(() => undefined);
            }}
          />
        </div>
      )}
      <p role="status">{working && t('family.working')}</p>
      <HelpProblem title={t('family.failed')} problem={problem} help={help} />
      {help?.kept && <KeptRecipe key={help.id} help={help} />}
    </section>
  );
}

function StoryTeller() {
  const { ask, help, working } = useKitchenHelp((story: string) =>
    dataOf(tellRecipe({ body: { story } })),
  );
  return (
    <section aria-labelledby="story-title">
      <h2 id="story-title">{t('family.story')}</h2>
      <p>{t('family.story.text')}</p>
      <Form
        submitLabel={t('family.story.submit')}
        onSubmit={({ story = '' }) => (working ? Promise.resolve() : ask(story))}
      >
        <Field
          name="story"
          label={t('family.story.label')}
          lines={9}
          minLength={20}
          maxLength={6000}
          required
        />
      </Form>
      <p role="status">{working && t('family.working')}</p>
      <HelpProblem title={t('family.failed')} help={help} />
      {help?.kept && <KeptRecipe key={help.id} help={help} />}
    </section>
  );
}
