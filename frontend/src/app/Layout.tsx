import { useEffect, useRef } from 'react';
import { Link, Outlet, ScrollRestoration, useLocation } from 'react-router';

import { BasketLink } from '@/features/basket/BasketLink';
import { AccountLink } from '@/features/accounts/AccountLink';
import { PocketNote } from '@/features/pocket/PocketNote';
import { ServiceStatus } from '@/features/status/ServiceStatus';
import { t } from '@/i18n';
import { isCalm } from '@/lib/calm';

import { LanguageChoice } from './LanguageChoice';
import styles from './Layout.module.css';
import { MotionChoice } from './MotionChoice';
import { Parade } from './Parade';

/** Header, content and footer shared by every page. */
export function Layout() {
  const main = useFocusOnNavigation();
  return (
    <div className={styles.shell}>
      <ScrollRestoration />
      <a className={styles.skip} href="#content">
        {t('app.skipToContent')}
      </a>
      <header className={styles.header}>
        <Link className={styles.brand} to="/">
          {t('app.name')}
        </Link>
        <nav aria-label={t('nav.label')} className={styles.nav}>
          <Link to="/atlas">{t('nav.atlas')}</Link>
          <Link to="/recipes">{t('nav.recipes')}</Link>
          <Link to="/wonders">{t('nav.wonders')}</Link>
          <Link to="/assistant">{t('nav.assistant')}</Link>
          <BasketLink />
          <AccountLink />
        </nav>
      </header>
      <PocketNote />
      <main ref={main} id="content" tabIndex={-1} className={styles.main}>
        <Outlet />
      </main>
      <Parade />
      <footer className={styles.footer}>
        <p>{t('app.workingTitle')}</p>
        <p className={styles.links}>
          <Link to="/privacy">{t('app.privacy')}</Link>
          <Link to="/rules">{t('app.rules')}</Link>
        </p>
        <LanguageChoice />
        <MotionChoice />
        <ServiceStatus />
      </footer>
    </div>
  );
}

/** The next page is served from below, as a plate on a table. */
function arrive(page: HTMLElement | null) {
  if (!page || isCalm() || typeof page.animate !== 'function') return;
  page.animate([{ transform: 'translateY(3rem)' }, { transform: 'none' }], {
    duration: 520,
    easing: 'cubic-bezier(.2,.9,.3,1)',
  });
}

/** Without a page load, a screen reader would not notice that the page has changed. */
function useFocusOnNavigation() {
  const main = useRef<HTMLElement>(null);
  const { pathname } = useLocation();
  const shown = useRef(pathname);
  useEffect(() => {
    if (shown.current === pathname) return;
    shown.current = pathname;
    main.current?.focus({ preventScroll: true });
    arrive(main.current);
  }, [pathname]);
  return main;
}
