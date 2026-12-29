import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { HowItWorks } from '@/features/help/HowItWorks';
import { Guesses } from '@/features/memories/Guesses';
import { useLostDish } from '@/features/memories/useLostDish';
import { hasMessage, t } from '@/i18n';
import type { MemoryRound } from '@/lib/api';

import styles from './memories.module.css';

export function LostDishPage() {
  return (
    <RequireUser>
      {() => (
        <div className={styles.page}>
          <PageTitle>{t('memory.title')}</PageTitle>
          <header>
            <h1>{t('memory.title')}</h1>
            <HowItWorks tool="memories" />
            <p>{t('memory.text')}</p>
          </header>
          <Search />
        </div>
      )}
    </RequireUser>
  );
}

function Search() {
  const { tell, answer, asked, round, error, working, startAgain } = useLostDish();
  if (!asked) {
    return (
      <div className={styles.paper}>
        <Form submitLabel={t('memory.submit')} onSubmit={({ memory = '' }) => tell(memory)}>
          <Field
            name="memory"
            label={t('memory.label')}
            hint={t('memory.hint')}
            lines={8}
            minLength={20}
            maxLength={3000}
            required
          />
        </Form>
        <p className={styles.quiet}>{t('memory.privacy')}</p>
      </div>
    );
  }
  const key = `problem.${round?.error ?? ''}`;
  return (
    <>
      <CaseFile round={round ?? asked} />
      <p role="status" className={styles.working}>
        {working && (
          <>
            <Lens /> {t('memory.working')}
          </>
        )}
      </p>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {round?.status === 'failed' && (
        <p role="alert">
          {t('memory.failed')} {hasMessage(key) ? t(key) : t('problem.unexpected')}
        </p>
      )}
      {round?.answer && (
        <>
          <p className={styles.message}>{round.answer.message}</p>
          {round.answer.guesses.length > 0 && (
            <section aria-labelledby="leads-title">
              <h2 id="leads-title">{t('memory.leads')}</h2>
              <p className={styles.quiet}>{t('memory.honest')}</p>
              <Guesses guesses={round.answer.guesses} />
            </section>
          )}
          {round.answer.questions.length > 0 && (
            <Questions
              key={round.id}
              questions={round.answer.questions}
              onAnswer={(answers) => answer({ id: round.id, answers })}
            />
          )}
        </>
      )}
      {!working && (
        <p>
          <button type="button" className="quiet" onClick={startAgain}>
            {t('memory.again')}
          </button>
        </p>
      )}
    </>
  );
}

interface QuestionsProps {
  questions: string[];
  onAnswer: (answers: string[]) => Promise<unknown>;
}

function Questions({ questions, onAnswer }: QuestionsProps) {
  return (
    <section aria-labelledby="questions-title" className={styles.paper}>
      <h2 id="questions-title">{t('memory.questions')}</h2>
      <p>{t('memory.questions.text')}</p>
      <Form
        submitLabel={t('memory.answer')}
        onSubmit={(values) =>
          onAnswer(questions.map((_, place) => values[`answer-${String(place)}`]?.trim() ?? ''))
        }
      >
        {questions.map((question, place) => (
          <Field
            key={question}
            name={`answer-${String(place)}`}
            label={question}
            lines={2}
            maxLength={500}
          />
        ))}
      </Form>
    </section>
  );
}

/** What was said so far. */
function CaseFile({ round }: { round: MemoryRound }) {
  return (
    <section className={styles.file} aria-labelledby="file-title">
      <h2 id="file-title">{t('memory.file', { round: String(round.round) })}</h2>
      <blockquote>{round.memory}</blockquote>
      {round.clues.length > 0 && (
        <dl>
          {round.clues.map(({ question, answer }) => (
            <div key={question}>
              <dt>{question}</dt>
              <dd>{answer}</dd>
            </div>
          ))}
        </dl>
      )}
    </section>
  );
}

function Lens() {
  return (
    <svg viewBox="0 0 60 60" aria-hidden="true" focusable="false" className={styles.lens}>
      <circle cx="25" cy="25" r="17" />
      <path d="M38 38 54 54" />
    </svg>
  );
}
