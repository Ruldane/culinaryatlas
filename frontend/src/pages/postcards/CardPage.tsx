import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { useLinkToken } from '@/features/accounts/useLinkToken';
import { Postcard } from '@/features/postcards/Postcard';
import { useReceivedCard } from '@/features/postcards/usePostcards';
import { t } from '@/i18n';

import styles from './postcards.module.css';

/** Where a card arrives. A button opens it: mail programs visit links in advance. */
export function CardPage() {
  const secret = useLinkToken('token');
  if (!secret) return <Notice title={t('postcard.missing')} text={t('link.missing.text')} />;
  return <Received secret={secret} />;
}

function Received({ secret }: { secret: string }) {
  const { open, throwAway } = useReceivedCard(secret);
  if (throwAway.isSuccess) {
    return <Notice title={t('postcard.thrown')} text={t('postcard.thrown.text')} />;
  }
  if (open.error) {
    return <Notice title={t('postcard.missing')} text={describeProblem(open.error)} />;
  }
  if (!open.data) {
    return (
      <Notice title={t('postcard.arrived')} text={t('postcard.arrived.text')}>
        <button
          type="button"
          aria-disabled={open.isPending}
          onClick={() => {
            if (!open.isPending) open.mutate();
          }}
        >
          {t('postcard.open')}
        </button>
      </Notice>
    );
  }
  const { to, words, signature, country, recipe, written_at } = open.data;
  return (
    <div className={styles.page}>
      <PageTitle>{t('postcard.arrived')}</PageTitle>
      <h1>{t('postcard.hello', { name: to })}</h1>
      <Postcard
        to={to}
        words={words}
        signature={signature}
        country={country}
        recipe={recipe}
        writtenAt={written_at}
      />
      <div className={styles.after}>
        {recipe ? (
          <Link className="button" to={`/recipes/${recipe.slug}`}>
            {t('postcard.cook')}
          </Link>
        ) : (
          <p>{t('postcard.gone')}</p>
        )}
        {throwAway.error && <p role="alert">{describeProblem(throwAway.error)}</p>}
        <ConfirmButton
          label={t('postcard.throw')}
          question={t('postcard.throw.question')}
          confirmLabel={t('postcard.throw')}
          onConfirm={throwAway.mutate}
        />
      </div>
    </div>
  );
}
