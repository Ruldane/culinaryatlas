import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link, useSearchParams } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { formatDate, joinNames, nameCountry, t } from '@/i18n';
import {
  approveRecipes,
  changeVisibility,
  dataOf,
  type HiddenRecipe,
  listHiddenRecipes,
  listReviews,
  type WaitingRecipe,
} from '@/lib/api';
import styles from './ReviewsPage.module.css';
import studio from '@/pages/studio/studio.module.css';

export function ReviewsPage() {
  return <RequireUser administrator>{() => <Reviews />}</RequireUser>;
}

/** What waits for a decision, country by country, and what has been hidden. */
function Reviews() {
  const [address, setAddress] = useSearchParams();
  const country = address.get('country') ?? undefined;
  const waiting = useQuery({
    queryKey: ['reviews', country],
    queryFn: ({ signal }) => dataOf(listReviews({ query: { country }, signal })),
    placeholderData: keepPreviousData,
  });
  const hidden = useQuery({
    queryKey: ['hidden-recipes'],
    queryFn: async ({ signal }) => (await dataOf(listHiddenRecipes({ signal }))).items,
  });
  const problem = waiting.error ?? hidden.error;
  const { items = [], total = 0, countries = [] } = waiting.data ?? {};
  return (
    <div className={styles.page}>
      <PageTitle>{t('reviews.title')}</PageTitle>
      <header>
        <h1>{t('reviews.title')}</h1>
        <p>{t('reviews.text')}</p>
      </header>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {waiting.data?.items.length === 0 && <p>{t('reviews.empty')}</p>}
      {countries.length > 0 && (
        <Field
          key={country}
          name="country"
          label={t('reviews.country')}
          defaultValue={country ?? ''}
          choices={[
            ['', t('reviews.country.all')],
            ...countries.map(
              (one) => [one.code, `${nameCountry(one)} (${String(one.count)})`] as const,
            ),
          ]}
          onChange={({ target }) => {
            setAddress(target.value ? { country: target.value } : {});
          }}
        />
      )}
      {items.length > 0 && (
        <>
          <ApproveShown key={country} items={items} total={total} />
          <ul className={styles.cards}>
            {items.map((item) => (
              <WaitingCard
                key={item.id}
                item={item}
                search={country ? `?country=${country}` : ''}
              />
            ))}
          </ul>
        </>
      )}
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
    </div>
  );
}

/** Publish all that is on the screen, after one question that says how many. */
function ApproveShown({ items, total }: { items: WaitingRecipe[]; total: number }) {
  const queries = useQueryClient();
  const approve = useMutation({
    mutationFn: () =>
      dataOf(
        approveRecipes({
          body: { recipes: items.map(({ id, version_id }) => ({ id, version_id })) },
        }),
      ),
    onSuccess: () => queries.invalidateQueries(),
  });
  const left = approve.data?.left.length ?? 0;
  return (
    <div className={styles.all}>
      <p>{t('reviews.shown', { shown: items.length, total })}</p>
      <ConfirmButton
        label={t('reviews.all', { count: items.length })}
        question={t('reviews.all.question', { count: items.length })}
        confirmLabel={t('reviews.all.yes')}
        onConfirm={() => {
          if (!approve.isPending) approve.mutate();
        }}
      />
      <p role="status">
        {approve.data && t('reviews.all.done', { count: approve.data.approved })}{' '}
        {left > 0 && t('reviews.all.left', { count: left })}
      </p>
      {approve.error && <p role="alert">{describeProblem(approve.error)}</p>}
    </div>
  );
}

function WaitingCard({ item, search }: { item: WaitingRecipe; search: string }) {
  const author = item.author?.display_name ?? t(`reviews.author.${item.origin}`);
  const { card } = item;
  return (
    <li>
      <RecipePlate recipe={card} size="medium" className={styles.plate} />
      <small>{joinNames(card.countries.map(nameCountry))}</small>
      <h2>
        <Link to={`/admin/reviews/${item.id}${search}`}>{item.title}</Link>
      </h2>
      <p>{card.description}</p>
      <small>
        {t(item.first_time ? 'reviews.new' : 'reviews.change')},{' '}
        {t('reviews.sent', { author, date: formatDate(item.submitted_at) })}
        {!card.photo && `. ${t('reviews.noPhoto')}`}
      </small>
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
