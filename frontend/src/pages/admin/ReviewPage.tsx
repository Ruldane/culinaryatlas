import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { RecipeArticle } from '@/features/recipes/RecipeArticle';
import { t } from '@/i18n';
import { approveRecipe, dataOf, getReview, listReviews, returnRecipe } from '@/lib/api';

import styles from './ReviewPage.module.css';

export function ReviewPage() {
  return <RequireUser administrator>{() => <Review />}</RequireUser>;
}

/** Read a waiting recipe as readers would, then decide. */
function Review() {
  const { id = '' } = useParams();
  const country = useSearchParams()[0].get('country') ?? undefined;
  const search = country ? `?country=${country}` : '';
  const queries = useQueryClient();
  const navigate = useNavigate();
  const { data: review, error } = useQuery({
    queryKey: ['review', id],
    queryFn: ({ signal }) => dataOf(getReview({ path: { recipe_id: id }, signal })),
    gcTime: 0,
    retry: false,
  });
  const decide = useMutation({
    // The version goes with the decision: nobody approves words that they have not read.
    mutationFn: async ({ version_id, note }: { version_id: string; note?: string }) => {
      const path = { recipe_id: id };
      if (note === undefined) await dataOf(approveRecipe({ path, body: { version_id } }));
      else await dataOf(returnRecipe({ path, body: { version_id, note } }));
    },
    onSuccess: async () => {
      // The next one opens by itself: many recipes can wait at once.
      const { items } = await dataOf(listReviews({ query: { country } }));
      await navigate(`/admin/reviews${items[0] ? `/${items[0].id}` : ''}${search}`);
      await queries.invalidateQueries();
    },
  });
  if (error) return <Notice title={t('review.missing')} text={describeProblem(error)} />;
  if (!review) return <Waiting />;
  const { version_id } = review;
  return (
    <>
      <PageTitle>{t('review.title', { title: review.title })}</PageTitle>
      <p className={styles.back}>
        <Link to={`/admin/reviews${search}`}>{t('review.back')}</Link>
      </p>
      <RecipeArticle key={review.id} recipe={review.recipe} />
      <aside className={styles.decision} aria-labelledby="decision-title">
        <h2 id="decision-title">{t('review.decide')}</h2>
        <div>
          <p>{t(review.first_time ? 'review.approve.new' : 'review.approve.change')}</p>
          {decide.error && !decide.variables.note && (
            <p role="alert">{describeProblem(decide.error)}</p>
          )}
          <Button
            onClick={() => {
              if (!decide.isPending) decide.mutate({ version_id });
            }}
          >
            {t('review.approve')}
          </Button>
        </div>
        <Form
          submitLabel={t('review.return')}
          onSubmit={({ note = '' }) => decide.mutateAsync({ version_id, note })}
        >
          <Field
            name="note"
            label={t('review.note')}
            hint={t('review.note.hint')}
            lines={3}
            maxLength={1000}
            required
          />
        </Form>
      </aside>
    </>
  );
}
