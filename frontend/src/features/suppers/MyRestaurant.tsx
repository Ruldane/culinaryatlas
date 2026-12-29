import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { t } from '@/i18n';
import type { SupperItem } from '@/lib/api';

import { MenuCard } from './MenuCard';
import styles from './MyRestaurant.module.css';
import { useSupper } from './useSuppers';

/** One restaurant of the person: the menu, who comes, and what to print. */
export function MyRestaurant({ supper }: { supper: SupperItem }) {
  const { close, renew, cancel, print } = useSupper(supper.id);
  const problem = close.error ?? renew.error ?? cancel.error ?? print.error;
  const { bookings } = supper;
  return (
    <article className={styles.restaurant} aria-label={supper.name}>
      <MenuCard
        name={supper.name}
        host=""
        opensAt={supper.opens_at}
        coin={supper.coin}
        dishes={supper.dishes.map(({ recipe, price }) => ({ ...recipe, price }))}
      />
      <div className={styles.room}>
        <h3>{t('supper.bookings')}</h3>
        <p>
          {t('supper.seats.left', {
            left: String(supper.seats_left),
            seats: String(supper.seats),
          })}
        </p>
        {bookings.length > 0 ? (
          <ul>
            {bookings.map((booking) => (
              <li key={booking.id}>
                <p>
                  <strong>{booking.name}</strong>{' '}
                  {t('supper.guests', { guests: String(booking.guests) })}
                  {booking.avoids && <em>{t('supper.avoids', { foods: booking.avoids })}</em>}
                </p>
                <ConfirmButton
                  label={t('supper.cancel', { name: booking.name })}
                  question={t('supper.cancel.question')}
                  confirmLabel={t('supper.cancel', { name: booking.name })}
                  onConfirm={() => {
                    cancel.mutate(booking.id);
                  }}
                />
              </li>
            ))}
          </ul>
        ) : (
          <p>{t('supper.nobody')}</p>
        )}
        {renew.data && (
          <LinkToSend
            text={t('supper.link')}
            page="/table-for-you"
            secret={renew.data.secret}
            subject={t('supper.mail', { name: supper.name })}
          />
        )}
        {problem && <p role="alert">{describeProblem(problem)}</p>}
        <div className={styles.tools}>
          <button
            type="button"
            aria-disabled={print.isPending}
            onClick={() => {
              if (!print.isPending) print.mutate('menu');
            }}
          >
            {t('supper.print.menu')}
          </button>
          {bookings.length > 0 && (
            <button
              type="button"
              aria-disabled={print.isPending}
              onClick={() => {
                if (!print.isPending) print.mutate('bills');
              }}
            >
              {t('supper.print.bills')}
            </button>
          )}
          <ConfirmButton
            label={t('supper.renew')}
            question={t('supper.renew.question')}
            confirmLabel={t('supper.renew')}
            onConfirm={renew.mutate}
          />
          <ConfirmButton
            label={t('supper.close')}
            question={t('supper.close.question')}
            confirmLabel={t('supper.close')}
            onConfirm={close.mutate}
          />
        </div>
      </div>
    </article>
  );
}
