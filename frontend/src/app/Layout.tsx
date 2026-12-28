import { Link, Outlet } from 'react-router';

import { ServiceStatus } from '@/features/status/ServiceStatus';
import { t } from '@/i18n';

import styles from './Layout.module.css';

/** Header, content and footer shared by every page. */
export function Layout() {
  return (
    <div className={styles.shell}>
      <a className={styles.skip} href="#content">
        {t('app.skipToContent')}
      </a>
      <header className={styles.header}>
        <Link className={styles.brand} to="/">
          {t('app.name')}
        </Link>
      </header>
      <main id="content" tabIndex={-1} className={styles.main}>
        <Outlet />
      </main>
      <footer className={styles.footer}>
        <p>{t('app.workingTitle')}</p>
        <ServiceStatus />
      </footer>
    </div>
  );
}
