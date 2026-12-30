import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useEffect, useRef } from 'react';
import { FormProvider, useForm } from 'react-hook-form';
import { useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { describeProblem, RefusedFields } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { COURSES } from '@/features/recipes/filters';
import { t } from '@/i18n';
import { ApiFailure, dataOf, type Draft, saveDraft, submitDraft } from '@/lib/api';

import { type DraftValues, toContent, toForm } from './draftForm';
import { IngredientFields } from './IngredientFields';
import { LeaveGuard, SETTLED } from './LeaveGuard';
import { PhotoField } from './PhotoField';
import { PlaceFields } from './PlaceFields';
import styles from './RecipeEditor.module.css';
import { StepFields } from './StepFields';
import { draftKey } from './useStudio';

const DIFFICULTIES = [
  ['', t('studio.difficulty.none')],
  ['easy', t('recipe.difficulty.easy')],
  ['medium', t('recipe.difficulty.medium')],
  ['hard', t('recipe.difficulty.hard')],
] as const;
const KINDS = [
  ['', t('studio.course.none')] as const,
  ...COURSES.map((course) => [course, t(`recipe.course.${course}`)] as const),
];

type Wish = 'save' | 'preview' | 'submit';

/** Write a recipe on a page that already looks like the page of the recipe. */
export function RecipeEditor({ draft }: { draft: Draft }) {
  const form = useForm<DraftValues>({ defaultValues: toForm(draft.content) });
  const { isDirty } = form.formState;
  const queries = useQueryClient();
  const navigate = useNavigate();
  const revision = useRef(draft.revision);
  const problem = useRef<HTMLParagraphElement>(null);
  const path = { recipe_id: draft.id };

  const send = useMutation({
    mutationFn: async ({ values, wish }: { values: DraftValues; wish: Wish }) => {
      const body = { revision: revision.current, content: toContent(values) };
      const saved = await dataOf(saveDraft({ path, body }));
      revision.current = saved.revision;
      queries.setQueryData(draftKey(draft.id), saved);
      // What was written while the server answered stays, and still has to be saved.
      const unchanged = JSON.stringify(form.getValues()) === JSON.stringify(values);
      if (unchanged) form.reset(toForm(saved.content));
      void queries.invalidateQueries({ queryKey: ['own-recipes'] });
      if (wish === 'preview') await navigate(`/studio/${draft.id}/preview`, SETTLED);
      if (wish === 'submit') {
        const sent = await dataOf(submitDraft({ path, body: { rights_confirmed: true } }));
        queries.setQueryData(draftKey(draft.id), sent);
      }
    },
  });
  const { error, isPending, isSuccess } = send;
  useEffect(() => {
    if (error) problem.current?.focus();
  }, [error]);

  const ask = (wish: Wish) => () => {
    if (!isPending) send.mutate({ values: structuredClone(form.getValues()), wish });
  };
  const state = isPending ? 'saving' : isDirty ? 'unsaved' : isSuccess ? 'saved' : 'clean';
  const { register } = form;
  return (
    <FormProvider {...form}>
      <RefusedFields value={error instanceof ApiFailure ? error.fields : []}>
        <form
          className={styles.editor}
          noValidate
          onSubmit={(event) => {
            event.preventDefault();
            ask('submit')();
          }}
        >
          {draft.note && (
            <p className={styles.returned}>{t('studio.returned', { note: draft.note })}</p>
          )}
          {error && (
            <p ref={problem} role="alert" tabIndex={-1} className={styles.problem}>
              {describeProblem(error)}
            </p>
          )}
          <div className={styles.hero}>
            <div className={styles.words}>
              <div className={styles.title}>
                <Field
                  label={t('studio.field.title')}
                  placeholder={t('studio.field.title.example')}
                  maxLength={160}
                  autoComplete="off"
                  {...register('title')}
                />
              </div>
              <Field
                label={t('studio.field.description')}
                hint={t('studio.field.description.hint')}
                lines={3}
                maxLength={2000}
                {...register('description')}
              />
              <div className={styles.facts}>
                <Field label={t('recipe.servings')} inputMode="numeric" {...register('servings')} />
                <Field
                  label={t('studio.field.prep')}
                  inputMode="numeric"
                  {...register('prep_minutes')}
                />
                <Field
                  label={t('studio.field.cook')}
                  inputMode="numeric"
                  {...register('cook_minutes')}
                />
                <Field
                  label={t('studio.field.total')}
                  hint={t('studio.field.total.hint')}
                  inputMode="numeric"
                  {...register('total_minutes')}
                />
                <Field
                  label={t('recipe.difficulty')}
                  choices={DIFFICULTIES}
                  {...register('difficulty')}
                />
                <Field label={t('recipe.course')} choices={KINDS} {...register('course')} />
              </div>
            </div>
            <PhotoField seed={draft.id} />
          </div>
          <PlaceFields />
          <div className={styles.body}>
            <IngredientFields />
            <StepFields />
          </div>
          <section className={styles.send} aria-labelledby="send-title">
            <h2 id="send-title">{t('studio.send.title')}</h2>
            <p>{t('studio.send.text')}</p>
            <label>
              <input type="checkbox" required name="rights" />
              {t('studio.send.rights')}
            </label>
            <Button
              type="submit"
              onClick={(event) => {
                // The other boxes are checked by the server. This one is a promise.
                const promise = event.currentTarget.form?.elements.namedItem('rights');
                if (promise instanceof HTMLInputElement && !promise.reportValidity()) {
                  event.preventDefault();
                }
              }}
            >
              {t('studio.send.submit')}
            </Button>
          </section>
          <div className={styles.bar}>
            <p role="status">{t(`studio.state.${state}`)}</p>
            <Button variant="secondary" onClick={ask('preview')}>
              {t('studio.preview')}
            </Button>
            <Button aria-disabled={isPending} onClick={ask('save')}>
              {t('studio.save')}
            </Button>
          </div>
        </form>
      </RefusedFields>
      <LeaveGuard active={isDirty} />
    </FormProvider>
  );
}
