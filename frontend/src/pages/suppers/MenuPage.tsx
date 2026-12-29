import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { useLinkToken } from '@/features/accounts/useLinkToken';
import { MenuCard } from '@/features/suppers/MenuCard';
import { useHeldMenu } from '@/features/suppers/useSuppers';
import { t } from '@/i18n';

import styles from './suppers.module.css';

const MOST_GUESTS = 8;

/** Where a guest reads the menu and books, without an account. */
export function MenuPage() {
  const secret = useLinkToken('token');
  if (!secret) return <Notice title={t('supper.missing')} text={t('link.missing.text')} />;
  return <Table secret={secret} />;
}

function Table({ secret }: { secret: string }) {
  const { menu, book } = useHeldMenu(secret);
  if (menu.error) {
    return <Notice title={t('supper.missing')} text={describeProblem(menu.error)} />;
  }
  if (!menu.data) return <Waiting />;
  const { name, host, opens_at, coin, dishes, seats_left, can_book } = menu.data;
  return (
    <div className={styles.page}>
      <PageTitle>{name}</PageTitle>
      <h1 className="visually-hidden">{t('supper.invited', { name })}</h1>
      <div className={styles.table}>
        <MenuCard
          name={name}
          host={host}
          opensAt={opens_at}
          coin={coin}
          dishes={dishes.map(({ recipe, price }) => ({ ...recipe, price }))}
        >
          <p>{t('supper.play')}</p>
        </MenuCard>
        <section className={styles.book} aria-labelledby="book-title">
          <h2 id="book-title">{t('supper.book.title')}</h2>
          {book.isSuccess ? (
            <p role="status">{t('supper.booked')}</p>
          ) : can_book ? (
            <>
              <p>{t('supper.free', { left: String(seats_left) })}</p>
              <Form
                submitLabel={t('supper.book')}
                onSubmit={({ name: guest = '', guests = '', avoids = '' }) =>
                  book.mutateAsync({ name: guest, guests: Number(guests), avoids })
                }
              >
                <Field name="name" label={t('supper.you')} maxLength={40} required />
                <Field
                  name="guests"
                  type="number"
                  min={1}
                  max={Math.min(MOST_GUESTS, seats_left)}
                  label={t('supper.many')}
                  defaultValue="2"
                  required
                />
                <Field
                  name="avoids"
                  label={t('supper.avoid')}
                  hint={t('supper.avoid.hint')}
                  maxLength={200}
                />
              </Form>
            </>
          ) : (
            <p>{t('supper.over')}</p>
          )}
        </section>
      </div>
    </div>
  );
}
