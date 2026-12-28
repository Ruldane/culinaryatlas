import { Link } from 'react-router';

import { Notice } from '@/components/ui/Notice';
import { t } from '@/i18n';

export function NotFoundPage() {
  return (
    <Notice title={t('notFound.title')} text={t('notFound.text')}>
      <Link to="/">{t('notFound.home')}</Link>
    </Notice>
  );
}
