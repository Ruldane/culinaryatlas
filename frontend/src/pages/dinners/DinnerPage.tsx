import { Link, useNavigate, useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { DinnerRoom } from '@/features/dinners/DinnerRoom';
import { useHostRoom } from '@/features/dinners/useDinners';
import { t } from '@/i18n';

import styles from './dinners.module.css';

export function DinnerPage() {
  const { id = '' } = useParams();
  return <RequireUser>{() => <Host key={id} id={id} />}</RequireUser>;
}

function Host({ id }: { id: string }) {
  const { room, note, move, renew, remove } = useHostRoom(id);
  const navigate = useNavigate();
  const problem = note.error ?? move.error ?? renew.error ?? remove.error;
  if (room.error && !room.data) {
    return (
      <Notice title={t('dinners.missing')} text={describeProblem(room.error)}>
        <Link to="/dinners">{t('dinners.title')}</Link>
      </Notice>
    );
  }
  if (!room.data) return <Waiting />;
  return (
    <>
      <PageTitle>{room.data.recipe.title}</PageTitle>
      <DinnerRoom room={room.data} receivedAt={room.dataUpdatedAt} onProgress={note.mutate}>
        {problem && <p role="alert">{describeProblem(problem)}</p>}
        <section className={styles.host} aria-label={t('dinners.host')}>
          <Button
            variant="secondary"
            onClick={() => {
              move.mutate(10);
            }}
          >
            {t('dinners.later')}
          </Button>
          {renew.data ? (
            <LinkToSend
              text={t('dinners.link', { recipe: room.data.recipe.title })}
              page="/together"
              secret={renew.data.secret}
              subject={t('dinners.mail', { recipe: room.data.recipe.title })}
            />
          ) : (
            <ConfirmButton
              label={t('dinners.newLink')}
              question={t('dinners.newLink.question')}
              confirmLabel={t('dinners.newLink')}
              onConfirm={renew.mutate}
            />
          )}
          <ConfirmButton
            label={t('dinners.delete')}
            question={t('dinners.delete.question')}
            confirmLabel={t('dinners.delete')}
            onConfirm={() => {
              remove.mutate(undefined, { onSuccess: () => void navigate('/dinners') });
            }}
          />
        </section>
      </DinnerRoom>
    </>
  );
}
