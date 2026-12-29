import { type ReactNode, useId } from 'react';
import { Link } from 'react-router';

import { FormPage } from '@/components/forms/FormPage';
import { t } from '@/i18n';

import styles from './LegalPages.module.css';

const KEPT = ['account', 'words', 'cookie', 'photo'] as const;
const SEEN = ['public', 'messages', 'private'] as const;
const DELAYS = [
  'account',
  'shelf',
  'kitchen',
  'links',
  'assistant',
  'news',
  'reports',
  'backups',
] as const;
const RULES = ['people', 'recipes', 'safety', 'limits', 'after'] as const;

export function PrivacyPage() {
  return (
    <FormPage title={t('privacy.title')} text={t('privacy.text')} aside={<Draft />}>
      <Part title={t('privacy.keep.title')}>
        <Lines lines={KEPT.map((line) => t(`privacy.keep.${line}`))} />
      </Part>
      <Part title={t('privacy.see.title')}>
        <Lines lines={SEEN.map((line) => t(`privacy.see.${line}`))} />
      </Part>
      <Part title={t('privacy.assistant.title')}>
        <p>{t('privacy.assistant.text')}</p>
      </Part>
      <Part title={t('privacy.time.title')}>
        <Lines lines={DELAYS.map((line) => t(`privacy.time.${line}`))} />
      </Part>
      <Part title={t('privacy.rights.title')}>
        <p>{t('privacy.rights.text')}</p>
        <Link to="/account/data">{t('privacy.rights.go')}</Link>
      </Part>
    </FormPage>
  );
}

export function RulesPage() {
  return (
    <FormPage title={t('rules.title')} text={t('rules.text')} aside={<Draft />}>
      {RULES.map((rule) => (
        <Part key={rule} title={t(`rules.${rule}.title`)}>
          <p>{t(`rules.${rule}.text`)}</p>
        </Part>
      ))}
      <Part title={t('rules.made.title')}>
        <p>{t('rules.made.text')}</p>
        {/* Written by the build: see vite.config.ts. */}
        <a href="/licenses.txt">{t('rules.made.go')}</a>
      </Part>
    </FormPage>
  );
}

/** Taken away once someone who knows the law has read the page. */
function Draft() {
  return <p className={styles.draft}>{t('legal.draft')}</p>;
}

function Part({ title, children }: { title: string; children: ReactNode }) {
  const id = useId();
  return (
    <section aria-labelledby={id} className={styles.part}>
      <h2 id={id}>{title}</h2>
      {children}
    </section>
  );
}

function Lines({ lines }: { lines: string[] }) {
  return (
    <ul>
      {lines.map((line) => (
        <li key={line}>{line}</li>
      ))}
    </ul>
  );
}
