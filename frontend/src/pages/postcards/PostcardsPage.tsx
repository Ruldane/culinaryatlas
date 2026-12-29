import { useState } from 'react';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { HowItWorks } from '@/features/help/HowItWorks';
import { Postcard } from '@/features/postcards/Postcard';
import {
  useDeletePostcard,
  usePostcards,
  useWritePostcard,
} from '@/features/postcards/usePostcards';
import { RecipePicker } from '@/features/recipes/RecipePicker';
import { usePickedRecipe } from '@/features/recipes/usePickedRecipe';
import { formatDate, t } from '@/i18n';

import styles from './postcards.module.css';

export function PostcardsPage() {
  return (
    <RequireUser>
      {(user) => (
        <div className={styles.page}>
          <PageTitle>{t('postcard.title')}</PageTitle>
          <header>
            <h1>{t('postcard.title')}</h1>
            <HowItWorks tool="postcards" />
            <p>{t('postcard.text')}</p>
          </header>
          <Desk name={user.display_name} />
          <Sent />
        </div>
      )}
    </RequireUser>
  );
}

/** The card grows while the person writes it. */
function Desk({ name }: { name: string }) {
  const [recipe, pick] = usePickedRecipe();
  const [to, setTo] = useState('');
  const [words, setWords] = useState('');
  const [signature, setSignature] = useState(name.slice(0, 40));
  const [today] = useState(() => new Date().toISOString());
  const write = useWritePostcard();
  if (write.data) {
    const { postcard, secret } = write.data;
    return (
      <section className={styles.ready}>
        <LinkToSend
          text={t('postcard.ready', { name: postcard.to })}
          page="/card"
          secret={secret}
          subject={t('postcard.mail', { name: postcard.signature })}
        />
        <button
          type="button"
          className="quiet"
          onClick={() => {
            write.reset();
            setTo('');
            setWords('');
          }}
        >
          {t('postcard.another')}
        </button>
      </section>
    );
  }
  return (
    <div className={styles.desk}>
      <div>
        <RecipePicker label={t('postcard.dish')} chosen={recipe} onChoose={pick} />
        {recipe && (
          <Form
            submitLabel={t('postcard.write')}
            onSubmit={() => write.mutateAsync({ slug: recipe.slug, to, words, signature })}
          >
            <Field
              name="to"
              label={t('postcard.to')}
              value={to}
              maxLength={40}
              required
              onChange={({ target }) => {
                setTo(target.value);
              }}
            />
            <Field
              name="words"
              label={t('postcard.words')}
              hint={t('postcard.words.hint')}
              lines={5}
              value={words}
              maxLength={600}
              required
              onChange={({ target }) => {
                setWords(target.value);
              }}
            />
            <Field
              name="signature"
              label={t('postcard.signature')}
              value={signature}
              maxLength={40}
              required
              onChange={({ target }) => {
                setSignature(target.value);
              }}
            />
          </Form>
        )}
      </div>
      {recipe && (
        <section aria-label={t('postcard.preview')}>
          <Postcard
            key={recipe.slug}
            to={to || '…'}
            words={words || t('postcard.empty')}
            signature={signature}
            country={recipe.countries[0] ?? null}
            recipe={recipe}
            writtenAt={today}
          />
        </section>
      )}
    </div>
  );
}

function Sent() {
  const { data: cards, error } = usePostcards();
  const remove = useDeletePostcard();
  const problem = error ?? remove.error;
  return (
    <>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {cards && cards.length > 0 && (
        <section aria-labelledby="sent-title">
          <h2 id="sent-title">{t('postcard.sent')}</h2>
          <ul className={styles.sent}>
            {cards.map((card) => (
              <li key={card.id}>
                <p>
                  <strong>{t('postcard.line', { name: card.to })}</strong>{' '}
                  {card.recipe && (
                    <Link to={`/recipes/${card.recipe.slug}`}>{card.recipe.title}</Link>
                  )}
                  <small>
                    {card.opened_at
                      ? t('postcard.opened', { date: formatDate(card.opened_at) })
                      : t('postcard.waiting')}
                  </small>
                </p>
                <ConfirmButton
                  label={t('postcard.delete')}
                  question={t('postcard.delete.question')}
                  confirmLabel={t('postcard.delete')}
                  onConfirm={() => {
                    remove.mutate(card.id);
                  }}
                />
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
