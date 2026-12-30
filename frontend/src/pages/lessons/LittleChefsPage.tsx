import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';

import { describeProblem } from '@/components/forms/problems';
import { Panel } from '@/components/ui/Panel';
import { Waiting } from '@/components/ui/Waiting';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { RecipePicker } from '@/features/recipes/RecipePicker';
import { usePickedRecipe } from '@/features/recipes/usePickedRecipe';
import { joinNames, t } from '@/i18n';
import { type ChefStep, dataOf, shareWithChild, type Who } from '@/lib/api';

import styles from './chefs.module.css';

const AGES = ['3-5', '6-8', '9-12'] as const;
type Age = (typeof AGES)[number];

/** A recipe shared between a child and an adult. The age is never sent or kept. */
export function LittleChefsPage() {
  const [recipe, pick] = usePickedRecipe();
  const [age, setAge] = useState<Age>('6-8');
  const slug = recipe?.slug ?? '';
  const { data, error } = useQuery({
    queryKey: ['little-chefs', slug],
    queryFn: ({ signal }) => dataOf(shareWithChild({ path: { slug }, signal })),
    enabled: slug !== '',
  });
  return (
    <ToolPage
      tool="little-chefs"
      title={t('chefs.title')}
      text={t('chefs.text')}
      aside={<p className={styles.warning}>{t('chefs.warning')}</p>}
    >
      <Panel>
        <div className={styles.page}>
          <fieldset className={styles.ages}>
            <legend>{t('chefs.age')}</legend>
            {AGES.map((one) => (
              <label key={one}>
                <input
                  type="radio"
                  name="age"
                  checked={age === one}
                  onChange={() => {
                    setAge(one);
                  }}
                />
                <span>{t(`chefs.age.${one}`)}</span>
              </label>
            ))}
          </fieldset>
          <RecipePicker label={t('chefs.recipe')} chosen={recipe} onChoose={pick} />
          {error && <p role="alert">{describeProblem(error)}</p>}
          {recipe && !data && !error && <Waiting />}
          {recipe && data && <Steps steps={data.steps} age={age} />}
        </div>
      </Panel>
    </ToolPage>
  );
}

function Steps({ steps, age }: { steps: ChefStep[]; age: Age }) {
  const count = (who: Who) => steps.filter((step) => step.who[age] === who).length;
  return (
    <>
      <p role="status">
        {t('chefs.count', {
          child: count('child'),
          together: count('together'),
          adult: count('adult'),
        })}{' '}
        {count('child') === 0 && t('chefs.none')}
      </p>
      <ol className={styles.steps}>
        {steps.map((step) => (
          <Step key={step.position} step={step} who={step.who[age] ?? 'together'} />
        ))}
      </ol>
      <p>{t('chefs.allergies')}</p>
    </>
  );
}

function Step({ step: { instruction, dangers, jobs }, who }: { step: ChefStep; who: Who }) {
  return (
    <li data-who={who}>
      <strong>{t(`chefs.${who}`)}</strong>
      {/* The recipes are written in English. */}
      <p lang="en">{instruction}</p>
      {jobs.length > 0 && (
        <p>{t('chefs.jobs', { jobs: joinNames(jobs.map((job) => t(`job.${job}`))) })}</p>
      )}
      {dangers.map((danger) => (
        <small key={danger}>{t(`danger.${danger}`)}</small>
      ))}
      {who === 'together' && dangers.length === 0 && jobs.length === 0 && (
        <small>{t('chefs.unknown')}</small>
      )}
    </li>
  );
}
