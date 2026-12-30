import { useNavigate } from 'react-router';

import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Notice } from '@/components/ui/Notice';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useLinkToken } from '@/features/accounts/useLinkToken';
import { useChangeHome, useDoor } from '@/features/homes/useHome';
import { WhoSeesWhat } from '@/features/homes/WhoSeesWhat';
import { joinNames, t } from '@/i18n';

/** The door of a home. Nothing is shared before the person says yes. */
export function JoinPage() {
  const secret = useLinkToken('token');
  if (!secret) return <Notice title={t('homes.missing')} text={t('link.missing.text')} />;
  return <RequireUser>{() => <Door secret={secret} />}</RequireUser>;
}

function Door({ secret }: { secret: string }) {
  const { data: door, error } = useDoor(secret);
  const { join } = useChangeHome();
  const navigate = useNavigate();
  if (error) return <Notice title={t('homes.missing')} text={t('homes.missing.text')} />;
  if (!door) return <Waiting />;
  const people = joinNames(door.members);
  return (
    <FormPage
      title={door.name}
      text={door.members.length === 1 ? t('homes.lives', { people }) : t('homes.live', { people })}
    >
      <WhoSeesWhat />
      <div>
        <Button
          aria-disabled={join.isPending}
          onClick={() => {
            if (join.isPending) return;
            join.mutate(secret, {
              onSuccess: () => {
                void navigate('/our-home', { replace: true });
              },
            });
          }}
        >
          {t('homes.join')}
        </Button>
        {join.error && <p role="alert">{describeProblem(join.error)}</p>}
      </div>
    </FormPage>
  );
}
