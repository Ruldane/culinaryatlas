import { AtlasPlate } from '@/components/ui/AtlasPlate';
import { PageTitle } from '@/components/ui/PageTitle';
import { t } from '@/i18n';

import styles from './HomePage.module.css';

const PLAN = ['atlas', 'recipes', 'assistant'] as const;

export function HomePage() {
  return (
    <>
      <PageTitle />
      <section className={styles.hero}>
        <AtlasPlate className={styles.plate} />
        <div className={styles.words}>
          <h1 className={styles.title}>{t('home.title')}</h1>
          <p className={styles.intro}>{t('home.intro')}</p>
          <p className={styles.notOpen}>{t('home.notOpen')}</p>
        </div>
      </section>
      <section className={styles.plan} aria-labelledby="plan-title">
        <h2 id="plan-title">{t('home.plan.title')}</h2>
        <ul>
          {PLAN.map((item) => (
            <li key={item}>
              <h3>{t(`home.plan.${item}.title`)}</h3>
              <p>{t(`home.plan.${item}.text`)}</p>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
