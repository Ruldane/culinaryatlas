import { PageHeader } from '@/components/ui/PageHeader';
import { Page } from '@/components/ui/Page';
import { describeProblem } from '@/components/forms/problems';
import { Button, ButtonLink } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Notice } from '@/components/ui/Notice';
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
        <Button
          aria-disabled={open.isPending}
          onClick={() => {
            if (!open.isPending) open.mutate();
          }}
        >
          {t('postcard.open')}
        </Button>
      </Notice>
    );
  }
  const { to, words, signature, country, recipe, written_at } = open.data;
  return (
    <Page title={t('postcard.arrived')} className={styles.page}>
      <PageHeader title={t('postcard.hello', { name: to })} />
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
          <ButtonLink to={`/recipes/${recipe.slug}`}>{t('postcard.cook')}</ButtonLink>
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
    </Page>
  );
}
