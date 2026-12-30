import { QRCodeSVG } from 'qrcode.react';

import { ButtonAnchor } from '@/components/ui/Button';
import { ShownOnce } from '@/components/ui/ShownOnce';
import { t } from '@/i18n';

import styles from './LinkToSend.module.css';

interface LinkToSendProps {
  /** What the link opens, and for whom. */
  text: string;
  /** Page of the site, such as `/together`. */
  page: string;
  secret: string;
  /** First line of the email that the person can write. */
  subject: string;
}

/** A private link. The person sends it: the site writes to nobody. */
export function LinkToSend({ text, page, secret, subject }: LinkToSendProps) {
  const link = `${window.location.origin}${page}#token=${secret}`;
  const mail = `mailto:?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(link)}`;
  return (
    <div className={styles.link}>
      <ShownOnce text={text} secret={link} />
      <div>
        <QRCodeSVG value={link} size={132} title={t('link.code')} />
        <p>
          <ButtonAnchor href={mail}>{t('link.mail')}</ButtonAnchor>
          <small>{t('link.once')}</small>
        </p>
      </div>
    </div>
  );
}
