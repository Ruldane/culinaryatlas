import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import { formatDate, t } from '@/i18n';
import {
  changeVisibility,
  dataOf,
  type HiddenRecipe,
  listHiddenRecipes,
  listReviews,
  type WaitingRecipe,
} from '@/lib/api';
import studio from '@/pages/studio/studio.module.css';

export function ReviewsPage() {
  return <RequireUser administrator>{() => <Reviews />}</RequireUser>;
}

/** What waits for a decision, and what has been hidden. */
function Reviews() {
  const waiting = useQuery({
    queryKey: ['reviews'],
    queryFn: async ({ signal }) => (await dataOf(listReviews({ signal }))).items,
  });
  const hidden = useQuery({
    queryKey: ['hidden-recipes'],
    queryFn: async ({ signal }) => (await dataOf(listHiddenRecipes({ signal }))).items,
  });
  const problem = waiting.error ?? hidden.error;
  return (
    <FormPage title={t('reviews.title')} text={t('reviews.text')}>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {waiting.data?.length === 0 && <p>{t('reviews.empty')}</p>}
      <ul className={studio.recipes}>
        {waiting.data?.map((item) => (
          <WaitingRow key={item.id} item={item} />
        ))}
      </ul>
      {hidden.data && hidden.data.length > 0 && (
        <section aria-labelledby="hidden-title">
          <h2 id="hidden-title">{t('reviews.hidden')}</h2>
          <ul className={studio.recipes}>
            {hidden.data.map((item) => (
              <HiddenRow key={item.slug} item={item} />
            ))}
          </ul>
        </section>
      )}
    </FormPage>
  );
}

function WaitingRow({ item }: { item: WaitingRecipe }) {
  const author = item.author?.display_name ?? t(`reviews.author.${item.origin}`);
  return (
    <li>
      <Link className={studio.name} to={`/admin/reviews/${item.id}`}>
        {item.title}
      </Link>
      <span className={studio.status}>{t(item.first_time ? 'reviews.new' : 'reviews.change')}</span>
      <small>{t('reviews.sent', { author, date: formatDate(item.submitted_at) })}</small>
    </li>
  );
}

function HiddenRow({ item }: { item: HiddenRecipe }) {
  const queries = useQueryClient();
  const show = useMutation({
    mutationFn: (note: string) =>
      dataOf(changeVisibility({ path: { slug: item.slug }, body: { visible: true, note } })),
    onSuccess: () => queries.invalidateQueries(),
  });
  return (
    <li>
      <span className={studio.name}>{item.title}</span>
      <small>{t('reviews.hidden.since', { date: formatDate(item.hidden_at) })}</small>
      <details>
        <summary>{t('reviews.show')}</summary>
        <Form
          submitLabel={t('reviews.show.submit')}
          onSubmit={({ note = '' }) => show.mutateAsync(note)}
        >
          <Field name="note" label={t('tools.hide.reason')} required />
        </Form>
      </details>
    </li>
  );
}
