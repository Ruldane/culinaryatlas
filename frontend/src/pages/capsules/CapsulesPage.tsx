import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { Jar } from '@/features/capsules/Jar';
import { MyCapsule } from '@/features/capsules/MyCapsule';
import { useAddVoice, useCapsules, useSealCapsule } from '@/features/capsules/useCapsules';
import { VoiceField } from '@/features/capsules/VoiceField';
import { HowItWorks } from '@/features/help/HowItWorks';
import { RecipePicker } from '@/features/recipes/RecipePicker';
import { usePickedRecipe } from '@/features/recipes/usePickedRecipe';
import { t } from '@/i18n';
import { addDays, today } from '@/lib/days';

import styles from './capsules.module.css';

const YEAR = 365;

export function CapsulesPage() {
  return <RequireUser>{() => <Shelf />}</RequireUser>;
}

function Shelf() {
  const { data: capsules, error } = useCapsules();
  const [round, setRound] = useState(0);
  return (
    <div className={styles.page}>
      <header>
        <PageTitle>{t('capsule.title')}</PageTitle>
        <h1>{t('capsule.title')}</h1>
        <HowItWorks tool="capsules" />
        <p>{t('capsule.text')}</p>
      </header>
      <Sealing
        key={round}
        onAnother={() => {
          setRound(round + 1);
        }}
      />
      {error && <p role="alert">{describeProblem(error)}</p>}
      {capsules && capsules.length > 0 && (
        <section aria-labelledby="shelf-title">
          <h2 id="shelf-title">{t('capsule.shelf')}</h2>
          {capsules.map((capsule) => (
            <MyCapsule key={capsule.id} capsule={capsule} />
          ))}
        </section>
      )}
    </div>
  );
}

function Sealing({ onAnother }: { onAnother: () => void }) {
  const [recipe, pick] = usePickedRecipe();
  const [name, setName] = useState('');
  const [voice, setVoice] = useState<Blob>();
  const seal = useSealCapsule();
  const speak = useAddVoice();
  if (seal.data) {
    const { capsule, secret } = seal.data;
    return (
      <section className={styles.sealing} aria-label={t('capsule.sealed')}>
        <div className={styles.jar}>
          <Jar open={false} name={capsule.to} />
        </div>
        <div className={styles.form}>
          <h2>{t('capsule.sealed')}</h2>
          {voice && !speak.isSuccess && (
            <p role={speak.error ? 'alert' : 'status'}>
              {speak.error ? describeProblem(speak.error) : t('capsule.voice.sending')}{' '}
              {speak.error && (
                <button
                  type="button"
                  className="quiet"
                  onClick={() => {
                    speak.mutate({ id: capsule.id, voice });
                  }}
                >
                  {t('capsule.voice.send')}
                </button>
              )}
            </p>
          )}
          <LinkToSend
            text={t('capsule.link', { name: capsule.to })}
            page="/capsule"
            secret={secret}
            subject={t('capsule.mail')}
          />
          <button type="button" className="quiet" onClick={onAnother}>
            {t('capsule.another')}
          </button>
        </div>
      </section>
    );
  }
  return (
    <section className={styles.sealing} aria-label={t('capsule.new')}>
      <div className={styles.jar}>
        <Jar open={false} name={name} />
      </div>
      <div className={styles.form}>
        <Form
          submitLabel={t('capsule.seal')}
          onSubmit={async ({ to = '', words = '', opens_on = '' }) => {
            const made = await seal.mutateAsync({
              to,
              words,
              opens_on,
              slug: recipe?.slug ?? null,
            });
            if (voice) speak.mutate({ id: made.capsule.id, voice });
          }}
        >
          <Field
            name="to"
            label={t('capsule.to')}
            maxLength={40}
            required
            value={name}
            onChange={({ target }) => {
              setName(target.value);
            }}
          />
          <Field name="words" label={t('capsule.words')} lines={7} maxLength={4000} required />
          <Field
            name="opens_on"
            type="date"
            label={t('capsule.day')}
            min={addDays(today(), 1)}
            max={addDays(today(), 30 * YEAR)}
            defaultValue={addDays(today(), YEAR)}
            required
          />
          <VoiceField voice={voice} onChange={setVoice} />
          <RecipePicker label={t('capsule.dish')} chosen={recipe} onChoose={pick} />
          <p>{t('capsule.warning')}</p>
        </Form>
      </div>
    </section>
  );
}
