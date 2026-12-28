import { useFieldArray, useFormContext } from 'react-hook-form';

import { Field } from '@/components/forms/Field';
import { useCountries } from '@/features/atlas/useAtlas';
import { t } from '@/i18n';

import type { DraftValues } from './draftForm';
import { ListProblem } from './ListProblem';
import styles from './PlaceFields.module.css';

const KINDS = [
  ['specialty', t('term.specialty')],
  ['region', t('term.region')],
  ['cuisine', t('term.cuisine')],
] as const;

/** Where the dish comes from: countries, then finer words. Both can stay empty. */
export function PlaceFields() {
  const { control, register } = useFormContext<DraftValues>();
  const countries = useFieldArray({ control, name: 'countries' });
  const terms = useFieldArray({ control, name: 'terms' });
  const { data } = useCountries();
  const names = new Map(data?.map(({ code, name }) => [code, name]));
  const chosen = new Set(countries.fields.map(({ code }) => code));
  const others = [...names].filter(([code]) => !chosen.has(code));
  return (
    <section className={styles.places} aria-labelledby="places-title">
      <h2 id="places-title">{t('places.title')}</h2>
      <p>{t('places.text')}</p>
      <ListProblem name="countries" />
      <ul className={styles.chips}>
        {countries.fields.map((field, index) => (
          <li key={field.id}>
            {names.get(field.code) ?? field.code}
            <button
              type="button"
              aria-label={t('row.remove', { name: names.get(field.code) ?? field.code })}
              onClick={() => {
                countries.remove(index);
              }}
            >
              ×
            </button>
          </li>
        ))}
      </ul>
      {countries.fields.length < 10 && (
        <Field
          name="country"
          label={t('places.add')}
          choices={[['', t('places.choose')], ...others]}
          value=""
          onChange={(event) => {
            if (event.target.value) countries.append({ code: event.target.value });
          }}
        />
      )}
      <ul className={styles.terms}>
        {terms.fields.map((field, index) => (
          <li key={field.id}>
            <Field label={t('term.kind')} choices={KINDS} {...register(`terms.${index}.kind`)} />
            <Field label={t('term.name')} maxLength={80} {...register(`terms.${index}.name`)} />
            <button
              type="button"
              className="quiet"
              aria-label={t('row.remove', { name: t('term.title', { number: index + 1 }) })}
              onClick={() => {
                terms.remove(index);
              }}
            >
              ×
            </button>
          </li>
        ))}
      </ul>
      {terms.fields.length < 10 && (
        <button
          type="button"
          className="quiet"
          onClick={() => {
            terms.append({ kind: 'specialty', name: '', country: null });
          }}
        >
          {t('term.add')}
        </button>
      )}
    </section>
  );
}
