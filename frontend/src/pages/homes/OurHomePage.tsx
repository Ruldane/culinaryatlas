import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Panel } from '@/components/ui/Panel';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import styles from '@/features/homes/homes.module.css';
import { useChangeHome, useHome } from '@/features/homes/useHome';
import { WhoSeesWhat } from '@/features/homes/WhoSeesWhat';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { formatDate, formatMoment, t } from '@/i18n';
import type { HomeView } from '@/lib/api';

export function OurHomePage() {
  return <RequireUser>{() => <Loaded />}</RequireUser>;
}

function Loaded() {
  const { data: home, error } = useHome();
  if (error && home === undefined) return <p role="alert">{describeProblem(error)}</p>;
  if (home === undefined) return <Waiting />;
  return home ? <Lived home={home} /> : <NoHome />;
}

function NoHome() {
  const { start } = useChangeHome();
  return (
    <ToolPage tool="home" title={t('homes.title')} text={t('homes.text')}>
      <Panel>
        <WhoSeesWhat />
        <Form submitLabel={t('homes.start')} onSubmit={({ name = '' }) => start.mutateAsync(name)}>
          <Field
            name="name"
            label={t('homes.name')}
            hint={t('homes.name.hint')}
            maxLength={60}
            autoComplete="off"
            required
          />
        </Form>
        <p>{t('homes.invited')}</p>
      </Panel>
    </ToolPage>
  );
}

function Lived({ home }: { home: HomeView }) {
  const { rename, invite, takeOut, leave } = useChangeHome();
  const problem = invite.error ?? takeOut.error ?? leave.error;
  return (
    <ToolPage
      tool="home"
      title={home.name}
      text={t('homes.lived')}
      aside={<Link to="/vote">{t('homes.vote')}</Link>}
    >
      <Panel>
        <section aria-labelledby="people-title">
          <h2 id="people-title">{t('homes.people')}</h2>
          <ul className={styles.people}>
            {home.members.map((mate) => (
              <li key={mate.handle}>
                <span>
                  {mate.you ? t('homes.you', { name: mate.display_name }) : mate.display_name}
                  <small>{t('homes.since', { date: formatDate(mate.joined_at) })}</small>
                </span>
                {home.members[0]?.you && !mate.you && (
                  <ConfirmButton
                    label={t('homes.takeOut', { name: mate.display_name })}
                    question={t('homes.takeOut.question', { name: mate.display_name })}
                    confirmLabel={t('homes.takeOut.confirm')}
                    onConfirm={() => {
                      takeOut.mutate(mate.handle);
                    }}
                  />
                )}
              </li>
            ))}
          </ul>
        </section>
        {problem && <p role="alert">{describeProblem(problem)}</p>}
        {invite.data ? (
          <LinkToSend
            text={t('homes.link', { moment: formatMoment(invite.data.until) })}
            page="/join"
            secret={invite.data.secret}
            subject={t('homes.mail', { name: home.name })}
          />
        ) : (
          <div>
            <Button
              aria-disabled={invite.isPending}
              onClick={() => {
                if (!invite.isPending) invite.mutate();
              }}
            >
              {t('homes.invite')}
            </Button>
            {home.link_until && (
              <p>{t('homes.waiting', { moment: formatMoment(home.link_until) })}</p>
            )}
          </div>
        )}
        <WhoSeesWhat />
        <details>
          <summary>{t('homes.rename')}</summary>
          <Form
            submitLabel={t('homes.rename.submit')}
            onSubmit={({ name = '' }) => rename.mutateAsync(name)}
          >
            <Field
              name="name"
              label={t('homes.name')}
              defaultValue={home.name}
              maxLength={60}
              autoComplete="off"
              required
            />
          </Form>
        </details>
        <ConfirmButton
          label={t('homes.leave')}
          question={t('homes.leave.question')}
          confirmLabel={t('homes.leave.confirm')}
          onConfirm={() => {
            leave.mutate();
          }}
        />
      </Panel>
    </ToolPage>
  );
}
