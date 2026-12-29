import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { HowItWorks } from '@/features/help/HowItWorks';
import styles from '@/features/homes/homes.module.css';
import { useChangeHome, useHome } from '@/features/homes/useHome';
import { WhoSeesWhat } from '@/features/homes/WhoSeesWhat';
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
    <FormPage title={t('homes.title')} text={t('homes.text')} help={<HowItWorks tool="home" />}>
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
    </FormPage>
  );
}

function Lived({ home }: { home: HomeView }) {
  const { rename, invite, takeOut, leave } = useChangeHome();
  const problem = invite.error ?? takeOut.error ?? leave.error;
  return (
    <FormPage
      title={home.name}
      text={t('homes.lived')}
      help={<HowItWorks tool="home" />}
      aside={<Link to="/vote">{t('homes.vote')}</Link>}
    >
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
          <button
            type="button"
            aria-disabled={invite.isPending}
            onClick={() => {
              if (!invite.isPending) invite.mutate();
            }}
          >
            {t('homes.invite')}
          </button>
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
    </FormPage>
  );
}
