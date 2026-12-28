import { t } from '@/i18n';

/** Title of the browser tab. React moves it to the head of the document. */
export function PageTitle({ children }: { children?: string }) {
  return <title>{children ? `${children} · ${t('app.name')}` : t('app.name')}</title>;
}
