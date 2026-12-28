import { useQuery } from '@tanstack/react-query';
import { useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { t } from '@/i18n';
import { ApiFailure, dataOf, getProfile } from '@/lib/api';

import styles from './accounts.module.css';

/** Public page of a person. */
export function CookPage() {
  const { handle = '' } = useParams();
  const { data: cook, error } = useQuery({
    queryKey: ['cook', handle],
    queryFn: ({ signal }) => dataOf(getProfile({ path: { handle }, signal })),
    retry: false,
  });
  if (error instanceof ApiFailure && error.status === 404) {
    return <Notice title={t('cook.missing.title')} text={t('cook.missing.text')} />;
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!cook) return <Waiting />;
  return (
    <article className={styles.cook}>
      <PageTitle>{cook.display_name}</PageTitle>
      <h1>{cook.display_name}</h1>
      <p className={styles.handle}>@{cook.handle}</p>
      <p className={styles.biography}>{cook.biography || t('cook.empty')}</p>
    </article>
  );
}
