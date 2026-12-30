import { useQuery } from '@tanstack/react-query';
import { useSearchParams } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Waiting } from '@/components/ui/Waiting';
import { Panel } from '@/components/ui/Panel';
import { LeftOutNote } from '@/features/household/LeftOutNote';
import { MatchLines } from '@/features/household/MatchLines';
import { readList } from '@/features/household/usePreferences';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { formatMinutes } from '@/i18n/quantity';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { joinNames, t } from '@/i18n';
import { ApiFailure, dataOf, matchIngredients, type MatchList } from '@/lib/api';

import styles from './household.module.css';

const TIMES = [20, 30, 45, 60, 120];
const MOST_INGREDIENTS = 30;

/** Recipes for what is in the kitchen. The address holds the question, so it can be kept. */
export function MatchPage() {
  const [address, setAddress] = useSearchParams();
  const have = address.getAll('have');
  const time = address.get('max_time') ?? '';
  return (
    <ToolPage tool="match" title={t('match.title')} className={styles.page}>
      <Panel>
        <Form
          key={address.toString()}
          submitLabel={t('match.submit')}
          onSubmit={(values) => {
            const items = readList(values.have ?? '');
            if (items.length === 0 || items.length > MOST_INGREDIENTS) return refuse('have');
            const wanted = new URLSearchParams(items.map((item) => ['have', item]));
            if (values.max_time) wanted.set('max_time', values.max_time);
            setAddress(wanted);
            return Promise.resolve();
          }}
        >
          <Field
            name="have"
            label={t('match.have')}
            hint={t('match.have.hint')}
            lines={3}
            defaultValue={have.join(', ')}
          />
          <Field
            name="max_time"
            label={t('search.maxTime')}
            defaultValue={time}
            choices={[
              ['', t('search.anyTime')],
              ...TIMES.map(
                (minutes) =>
                  [
                    String(minutes),
                    t('search.maxTime.option', { time: formatMinutes(minutes) }),
                  ] as const,
              ),
            ]}
          />
        </Form>
      </Panel>
      {have.length > 0 && <Results have={have} maxTime={Number(time) || undefined} />}
    </ToolPage>
  );
}

function refuse(field: string) {
  const error = { code: 'invalid_request', message: '', request_id: '', fields: [field] };
  return Promise.reject(new ApiFailure({ error }, new Response(null, { status: 422 })));
}

function Results({ have, maxTime }: { have: string[]; maxTime: number | undefined }) {
  const query = { have, max_time: maxTime };
  const { data, error } = useQuery({
    queryKey: ['matches', query],
    queryFn: ({ signal }) => dataOf(matchIngredients({ query, signal })),
  });
  if (error) return <p role="alert">{describeProblem(error)}</p>;
  if (!data) return <Waiting />;
  const matches = new Map(data.items.map((match) => [match.recipe.slug, match]));
  return (
    <section aria-labelledby="matches-title">
      <h2 id="matches-title">{t('match.results')}</h2>
      <Notes answer={data} />
      <RecipeRows
        recipes={data.items.map(({ recipe }) => recipe)}
        action={({ slug }) => {
          const match = matches.get(slug);
          return match && <MatchLines match={match} />;
        }}
      />
    </section>
  );
}

function Notes({ answer }: { answer: MatchList }) {
  const { items, unknown, left_out_foods, left_out_groups } = answer;
  const anyLeftOut = left_out_groups.length + left_out_foods.length > 0;
  return (
    <div className={styles.notes} role="status">
      <LeftOutNote groups={left_out_groups} foods={left_out_foods} />
      {unknown.length > 0 && <p>{t('match.unknown', { names: joinNames(unknown) })}</p>}
      {items.length === 0 && <p>{anyLeftOut ? t('match.none.left') : t('match.none')}</p>}
    </div>
  );
}
