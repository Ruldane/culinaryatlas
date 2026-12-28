import { useState } from 'react';

import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { CountryList } from '@/features/atlas/CountryList';
import { useCountries } from '@/features/atlas/useAtlas';
import { WorldMap } from '@/features/atlas/WorldMap';
import { t } from '@/i18n';

import styles from './AtlasPage.module.css';

export function AtlasPage() {
  const { data: countries, error } = useCountries();
  // Shared, so that the name lights up with its country and the other way round.
  const [active, setActive] = useState<string>();
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  return (
    <>
      <PageTitle>{t('atlas.title')}</PageTitle>
      <section className={styles.sea}>
        <div className={styles.words}>
          <h1>{t('atlas.title')}</h1>
          <p>{t('atlas.intro')}</p>
        </div>
        <WorldMap countries={countries ?? []} active={active} onActiveChange={setActive} />
      </section>
      <div className={styles.list}>
        {countries ? (
          <CountryList countries={countries} active={active} onActiveChange={setActive} />
        ) : (
          <Waiting />
        )}
      </div>
    </>
  );
}
