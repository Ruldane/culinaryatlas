import { useQueryClient } from '@tanstack/react-query';
import { QRCodeSVG } from 'qrcode.react';
import { useState } from 'react';

import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { ShownOnce } from '@/components/ui/ShownOnce';
import { focusOnShow } from '@/components/ui/focus';
import { CodeField } from '@/features/accounts/CodeField';
import { ProofFields } from '@/features/accounts/ProofFields';
import { RequireUser } from '@/features/accounts/RequireUser';
import { sessionQuery } from '@/features/accounts/useSession';
import { t } from '@/i18n';
import {
  confirmSecondFactor,
  dataOf,
  type Me,
  removeSecondFactor,
  type SecondFactorSetup,
  startSecondFactor,
} from '@/lib/api';

import styles from './SecurityPage.module.css';

export function SecurityPage() {
  return <RequireUser>{(user) => <Security user={user} />}</RequireUser>;
}

function Security({ user }: { user: Me }) {
  const queries = useQueryClient();
  const [setup, setSetup] = useState<SecondFactorSetup>();
  const [codes, setCodes] = useState<string[]>();
  const refresh = () => queries.invalidateQueries({ queryKey: sessionQuery.queryKey });
  return (
    <FormPage title={t('security.title')} text={t('security.text')}>
      {codes ? (
        <Codes
          codes={codes}
          onKept={() => {
            setCodes(undefined);
          }}
        />
      ) : user.second_factor ? (
        <TurnOff user={user} onDone={refresh} />
      ) : setup ? (
        <Scan
          setup={setup}
          onConfirmed={async (kept) => {
            setCodes(kept);
            setSetup(undefined);
            await refresh();
          }}
        />
      ) : (
        <>
          {user.role === 'administrator' && <p>{t('security.why.administrator')}</p>}
          <Form
            submitLabel={t('security.start')}
            onSubmit={async ({ password = '' }) => {
              setSetup(await dataOf(startSecondFactor({ body: { password } })));
            }}
          >
            <ProofFields user={user} />
          </Form>
        </>
      )}
    </FormPage>
  );
}

interface ScanProps {
  setup: SecondFactorSetup;
  onConfirmed: (codes: string[]) => Promise<void>;
}

function Scan({ setup, onConfirmed }: ScanProps) {
  return (
    <section aria-labelledby="scan-title" className={styles.steps}>
      <h2 id="scan-title" tabIndex={-1} ref={focusOnShow}>
        {t('security.scan.title')}
      </h2>
      <p>{t('security.scan.text')}</p>
      <QRCodeSVG
        value={setup.address}
        size={208}
        marginSize={4}
        level="M"
        title={t('security.scan.picture')}
        role="img"
        className={styles.picture}
      />
      <ShownOnce text={t('security.scan.key')} secret={setup.secret} />
      <Form
        submitLabel={t('security.confirm')}
        onSubmit={async ({ code = '' }) => {
          const { codes } = await dataOf(confirmSecondFactor({ body: { code } }));
          await onConfirmed(codes);
        }}
      >
        <CodeField hint={undefined} inputMode="numeric" />
      </Form>
    </section>
  );
}

function Codes({ codes, onKept }: { codes: string[]; onKept: () => void }) {
  return (
    <section aria-labelledby="codes-title" className={styles.steps}>
      <h2 id="codes-title" tabIndex={-1} ref={focusOnShow}>
        {t('security.codes.title')}
      </h2>
      <p>{t('security.codes.text')}</p>
      <ol className={styles.codes}>
        {codes.map((code) => (
          <li key={code}>
            <code>{code}</code>
          </li>
        ))}
      </ol>
      <div className={styles.actions}>
        <button
          type="button"
          className="quiet"
          onClick={() => {
            void navigator.clipboard.writeText(codes.join('\n'));
          }}
        >
          {t('security.codes.copy')}
        </button>
        <button type="button" onClick={onKept}>
          {t('security.codes.done')}
        </button>
      </div>
    </section>
  );
}

function TurnOff({ user, onDone }: { user: Me; onDone: () => Promise<void> }) {
  return (
    <>
      <p>{t('security.on')}</p>
      <section aria-labelledby="off-title" className={styles.steps}>
        <h2 id="off-title">{t('security.off.title')}</h2>
        <p>{t('security.off.text')}</p>
        <Form
          submitLabel={t('security.off')}
          onSubmit={async ({ password = '', code = '' }) => {
            await dataOf(removeSecondFactor({ body: { password, code } }));
            await onDone();
          }}
        >
          <ProofFields user={user} />
        </Form>
      </section>
    </>
  );
}
