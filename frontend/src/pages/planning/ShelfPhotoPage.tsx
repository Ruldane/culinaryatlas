import { useMutation, useQuery } from '@tanstack/react-query';
import { useId, useState } from 'react';
import { Link, useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { MeasureFields } from '@/features/planning/MeasureFields';
import { usePantry, useRefreshPlanning } from '@/features/planning/usePlanning';
import { readMeasure } from '@/features/recipes/units';
import { hasMessage, t } from '@/i18n';
import { addToPantry, dataOf, type FoundFood, getFoodPhoto, readFoodPhoto } from '@/lib/api';

import styles from './planning.module.css';

export function ShelfPhotoPage() {
  return <RequireUser>{() => <ShelfPhoto />}</RequireUser>;
}

function ShelfPhoto() {
  const { data: pantry, error } = usePantry();
  return (
    <div className={styles.page}>
      <PageTitle>{t('shelf.title')}</PageTitle>
      <h1>{t('shelf.title')}</h1>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!pantry && !error && <Waiting />}
      {pantry?.reads_photos === false && <p>{t('shelf.off')}</p>}
      {pantry?.reads_photos && <Reader />}
      <p>
        <Link to="/pantry">{t('shelf.manual')}</Link>
      </p>
    </div>
  );
}

function Reader() {
  const upload = useMutation({
    mutationFn: (file: File) => dataOf(readFoodPhoto({ body: file })),
  });
  const id = upload.data?.id;
  const { data: photo, error } = useQuery({
    queryKey: ['food-photo', id],
    queryFn: ({ signal }) => dataOf(getFoodPhoto({ path: { photo_id: id ?? '' }, signal })),
    enabled: Boolean(id),
    refetchInterval: ({ state }) =>
      state.data?.status === 'succeeded' || state.data?.status === 'failed' ? false : 1000,
  });
  const problem = upload.error ?? error;
  const reading = upload.isPending || (id && !error && !isOver(photo?.status));
  return (
    <>
      <div className={styles.notes}>
        <p>{t('shelf.text')}</p>
        <p>
          <strong>{t('shelf.privacy')}</strong>
        </p>
      </div>
      {!reading && <PhotoInput again={Boolean(id)} onFile={upload.mutate} />}
      <p role="status">{reading && t('shelf.reading')}</p>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {photo?.status === 'failed' && (
        <p role="alert">
          {t('shelf.failed')}. {describeReason(photo.error)}
        </p>
      )}
      {photo?.status === 'succeeded' && <Found key={photo.id} foods={photo.foods} />}
    </>
  );
}

const isOver = (status?: string) => status === 'succeeded' || status === 'failed';

function describeReason(code: string | null): string {
  const key = `problem.${code ?? ''}`;
  return hasMessage(key) ? t(key) : t('problem.unexpected');
}

function PhotoInput({ again, onFile }: { again: boolean; onFile: (file: File) => void }) {
  const id = useId();
  return (
    <div className={styles.notes}>
      <label htmlFor={id}>{t(again ? 'shelf.again' : 'shelf.choose')}</label>
      <input
        id={id}
        type="file"
        className={styles.file}
        accept="image/jpeg,image/png,image/webp"
        onChange={(event) => {
          const [file] = event.target.files ?? [];
          // The same file can be chosen again after a problem.
          event.target.value = '';
          if (file) onFile(file);
        }}
      />
    </div>
  );
}

/** What the AI believes. Every line can be corrected, and what is doubtful is not ticked. */
function Found({ foods }: { foods: FoundFood[] }) {
  const navigate = useNavigate();
  const refresh = useRefreshPlanning();
  const [ticked, setTicked] = useState(() => foods.map(({ sure }) => sure));
  if (foods.length === 0) return <p>{t('shelf.nothing')}</p>;
  const some = ticked.includes(true);
  return (
    <section className={styles.label} aria-labelledby="found-title">
      <h2 id="found-title">{t('shelf.found')}</h2>
      <p>{t('shelf.found.text')}</p>
      <Form
        submitLabel={t('shelf.submit')}
        onSubmit={async (values) => {
          if (!some) return;
          const items = foods.flatMap((_, index) => {
            const read = (name: string) => values[`${String(index)}.${name}`] ?? '';
            if (!ticked[index]) return [];
            const measure = readMeasure({ quantity: read('quantity'), unit: read('unit') });
            return [{ name: read('name'), ...measure }];
          });
          await dataOf(addToPantry({ body: { items } }));
          await refresh();
          await navigate('/pantry');
        }}
      >
        <ul className={styles.lines}>
          {foods.map((food, index) => (
            <li key={food.name}>
              <label className={styles.check}>
                <input
                  type="checkbox"
                  checked={ticked[index]}
                  onChange={(event) => {
                    setTicked(ticked.with(index, event.target.checked));
                  }}
                />
                <span>{t('shelf.sure', { name: food.name })}</span>
                {!food.sure && <small data-date="soon">{t('shelf.unsure')}</small>}
              </label>
              <div className={styles.fields}>
                <Field
                  name={`${String(index)}.name`}
                  label={t('shelf.name')}
                  defaultValue={food.name}
                  maxLength={60}
                  required={ticked[index]}
                />
                <MeasureFields
                  prefix={`${String(index)}.`}
                  quantity={food.quantity}
                  unit={food.unit}
                />
              </div>
            </li>
          ))}
        </ul>
        {!some && <p>{t('shelf.tick')}</p>}
      </Form>
    </section>
  );
}
