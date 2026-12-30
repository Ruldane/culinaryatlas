import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { hasMessage, joinNames, t } from '@/i18n';
import type { Run, RunAnswer } from '@/lib/api';

import styles from './assistant.module.css';
import { isActive, useCancelRun } from './useAssistant';
import { WrittenRecipe } from './WrittenRecipe';

/** One request and its answer. */
export function RunView({ run }: { run: Run }) {
  const { answer } = run;
  return (
    <section className={styles.run} aria-label={run.question}>
      <h2>{run.question}</h2>
      {isActive(run) && <Progress run={run} />}
      {run.status === 'canceled' && <p>{t('assistant.canceled')}</p>}
      {run.status === 'failed' && <p role="alert">{explain(run.error)}</p>}
      {answer && <Answer run={run} answer={answer} />}
    </section>
  );
}

function explain(code: string | null): string {
  const key = `assistant.reason.${code ?? ''}`;
  return hasMessage(key) ? t(key) : t('assistant.reason.interrupted');
}

function Progress({ run }: { run: Run }) {
  const cancel = useCancelRun();
  const key = `assistant.stage.${run.stage ?? 'waiting'}`;
  return (
    <div className={styles.progress}>
      <p role="status">{hasMessage(key) ? t(key) : t('assistant.stage.waiting')}</p>
      <Button
        variant="secondary"
        onClick={() => {
          cancel.mutate(run);
        }}
      >
        {t('assistant.stop')}
      </Button>
      {cancel.error && <p role="alert">{describeProblem(cancel.error)}</p>}
    </div>
  );
}

function Answer({ run, answer }: { run: Run; answer: RunAnswer }) {
  const { fallback, kind, message, recipe, recipes } = answer;
  const reasons = new Map(recipes.map(({ recipe: { slug }, why }) => [slug, why]));
  return (
    <>
      {fallback && <p>{explain(fallback)}</p>}
      {message && <p className={styles.message}>{message}</p>}
      {kind === 'nothing' && !message && <p>{t('assistant.nothing')}</p>}
      <Limits answer={answer} />
      {recipes.length > 0 && (
        <>
          {!answer.enough && <p>{t('assistant.neighbors')}</p>}
          <RecipeRows
            recipes={recipes.map((item) => item.recipe)}
            action={({ slug }) => {
              const why = reasons.get(slug);
              return why && <p className={styles.why}>{why}</p>;
            }}
          />
        </>
      )}
      {recipe && <WrittenRecipe run={run} recipe={recipe} changes={answer.changes} />}
      <Notes notes={answer.notes} />
      {answer.written_by === 'ai' && <small className={styles.byAi}>{t('assistant.byAi')}</small>}
    </>
  );
}

function Limits({ answer }: { answer: RunAnswer }) {
  const { left_out_foods: foods, left_out_groups: groups } = answer;
  const names = [...groups.map((group) => t(`group.${group}`)), ...foods];
  if (names.length === 0) return null;
  return (
    <p className={styles.limits}>
      {t('match.leftOut', { names: joinNames(names) })}{' '}
      <Link to="/preferences">{t('match.leftOut.change')}</Link>
    </p>
  );
}

/** Warnings of the site. They come from fixed rules, and the model cannot remove them. */
function Notes({ notes }: { notes: RunAnswer['notes'] }) {
  if (notes.length === 0) return null;
  return (
    <aside className={styles.safety} aria-label={t('assistant.safety')}>
      <h3>{t('assistant.safety')}</h3>
      <ul>
        {notes.map((note) => (
          <li key={note}>{t(`assistant.note.${note}`)}</li>
        ))}
      </ul>
    </aside>
  );
}
