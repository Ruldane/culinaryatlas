import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { List, ListRow } from '@/components/ui/List';
import { Panel } from '@/components/ui/Panel';
import { Tag, type TagTone } from '@/components/ui/Tag';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { useStartRecipe } from '@/features/studio/useStudio';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { formatDate, t } from '@/i18n';
import { dataOf, listOwnRecipes, type OwnRecipe } from '@/lib/api';

const TONES = {
  editing: 'quiet',
  submitted: 'waiting',
  returned: 'waiting',
  published: 'done',
  withdrawn: 'quiet',
} as const satisfies Record<OwnRecipe['status'] | 'withdrawn', TagTone>;

export function StudioPage() {
  return <RequireUser>{() => <Studio />}</RequireUser>;
}

/** The recipes of a cook, and where each one stands. */
function Studio() {
  const start = useStartRecipe();
  const { data, error } = useQuery({
    queryKey: ['own-recipes'],
    queryFn: async ({ signal }) => (await dataOf(listOwnRecipes({ signal }))).items,
  });
  const problem = start.error ?? error;
  return (
    <ToolPage
      tool="studio"
      title={t('studio.title')}
      text={t('studio.text')}
      actions={
        <Button
          onClick={() => {
            if (!start.isPending) start.mutate(undefined);
          }}
        >
          {t('studio.start')}
        </Button>
      }
    >
      <Panel>
        {problem && <p role="alert">{describeProblem(problem)}</p>}
        {data?.length === 0 && (
          <EmptyPlate foods={['wheat', 'egg', 'butter', 'milk']}>
            <p>{t('studio.empty')}</p>
          </EmptyPlate>
        )}
        {data && data.length > 0 && (
          <List>
            {data.map((recipe) => (
              <OwnRecipeRow key={recipe.id} recipe={recipe} />
            ))}
          </List>
        )}
      </Panel>
    </ToolPage>
  );
}

function OwnRecipeRow({ recipe }: { recipe: OwnRecipe }) {
  const status = recipe.withdrawn ? 'withdrawn' : recipe.status;
  return (
    <ListRow
      title={<Link to={`/studio/${recipe.id}`}>{recipe.title || t('studio.untitled')}</Link>}
    >
      <Tag tone={TONES[status]}>{t(`studio.status.${status}`)}</Tag>
      <small>{t('studio.updated', { date: formatDate(recipe.updated_at) })}</small>
      {recipe.slug && <Link to={`/recipes/${recipe.slug}`}>{t('studio.public')}</Link>}
    </ListRow>
  );
}
