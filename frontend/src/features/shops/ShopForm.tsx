import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { useCountries } from '@/features/atlas/useAtlas';
import { nameCountry, t } from '@/i18n';
import type { NewShop } from '@/lib/api';

import { CURRENCY_CHOICES, currencyOf, guessCountry } from './currencies';

/** Add a shop: its name, and enough to know its prices. */
export function ShopForm({ onAdd }: { onAdd: (shop: NewShop) => Promise<unknown> }) {
  const { data } = useCountries();
  const [country, setCountry] = useState(guessCountry);
  const countries = (data ?? [])
    .map((one) => [one.code, nameCountry(one)] as const)
    .sort(([, left], [, right]) => left.localeCompare(right));
  return (
    <Form
      submitLabel={t('shop.add.submit')}
      onSubmit={({ name = '', place = '', country = '', currency = '' }) =>
        onAdd({ name, place, country, currency })
      }
    >
      <Field name="name" label={t('shop.name')} maxLength={80} required autoComplete="off" />
      <Field
        name="place"
        label={t('shop.place')}
        hint={t('shop.place.hint')}
        maxLength={80}
        autoComplete="off"
      />
      <Field
        name="country"
        label={t('shop.country')}
        choices={[['', t('shop.choose')], ...countries]}
        value={countries.some(([code]) => code === country) ? country : ''}
        onChange={({ target }) => {
          setCountry(target.value);
        }}
        required
      />
      {/* A new country brings its currency, and the person can still change it. */}
      <Field
        key={country}
        name="currency"
        label={t('shop.currency')}
        choices={[['', t('shop.choose')], ...CURRENCY_CHOICES]}
        defaultValue={currencyOf(country)}
        required
      />
    </Form>
  );
}
