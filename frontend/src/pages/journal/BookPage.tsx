import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useRef, useState } from 'react';
import { useSearchParams } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Panel } from '@/components/ui/Panel';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { RecipePicker } from '@/features/recipes/RecipePicker';
import { useRecipe } from '@/features/recipes/useRecipe';
import { language, t } from '@/i18n';
import {
  type BookPage as Book,
  type BookChange,
  type BookRecipe,
  changeFamilyBook,
  dataOf,
  getFamilyBook,
  printFamilyBook,
} from '@/lib/api';
import { saveFile } from '@/lib/download';

import styles from './book.module.css';
import { BookIdeas } from './BookIdeas';
import { BookRecipes } from './BookRecipes';

const BOOK = ['book'];
const MOST = 60;

type RecipeName = Pick<BookRecipe, 'slug' | 'title'>;

/** Put a recipe at the end, once. */
function insert(recipes: readonly BookRecipe[], { slug, title }: RecipeName) {
  if (recipes.length >= MOST || recipes.some((one) => one.slug === slug)) return recipes;
  return [...recipes, { slug, title, mine: false }];
}

export function BookPage() {
  return <RequireUser>{() => <Loader />}</RequireUser>;
}

function Loader() {
  const [address] = useSearchParams();
  const wanted = address.get('recipe') ?? '';
  const { data: brought, isLoading } = useRecipe(wanted, wanted !== '');
  const { data, error } = useQuery({
    queryKey: BOOK,
    queryFn: ({ signal }) => dataOf(getFamilyBook({ signal })),
    // What the person is writing must not be replaced behind them.
    refetchOnWindowFocus: false,
    refetchOnMount: 'always',
    gcTime: 0,
  });
  return (
    <ToolPage
      tool="book"
      title={t('book.title')}
      text={t('book.text')}
      aside={<p>{t('book.paper')}</p>}
    >
      <Panel>
        {error && <p role="alert">{describeProblem(error)}</p>}
        {data && !isLoading ? <Editor book={data} brought={brought} /> : !error && <Waiting />}
      </Panel>
    </ToolPage>
  );
}

/** `brought`: the recipe that a link leads here with. */
function Editor({ book, brought }: { book: Book; brought?: RecipeName }) {
  const queries = useQueryClient();
  const [recipes, setRecipes] = useState(() =>
    brought ? insert(book.recipes, brought) : book.recipes,
  );
  const form = useRef<HTMLDivElement>(null);
  const save = async (values: Record<string, string>) => {
    const body: BookChange = {
      title: values.title ?? '',
      dedication: values.dedication ?? '',
      with_notes: values.with_notes === 'on',
      slugs: recipes.map(({ slug }) => slug),
    };
    queries.setQueryData(BOOK, await dataOf(changeFamilyBook({ body })));
  };
  const print = useMutation({
    mutationFn: async () => {
      const fields = form.current?.querySelector('form');
      if (!fields) return;
      const values = Object.fromEntries(new FormData(fields)) as Record<string, string>;
      await save(values);
      const file = await dataOf(printFamilyBook({ body: { language }, parseAs: 'blob' }));
      saveFile('family-book.pdf', file, 'application/pdf');
    },
  });
  const full = recipes.length >= MOST;
  const add = (recipe: RecipeName) => {
    print.reset();
    setRecipes((now) => insert(now, recipe));
  };
  return (
    <div className={styles.page} ref={form}>
      <Form submitLabel={t('book.save')} success={t('book.saved')} onSubmit={save}>
        <Field
          name="title"
          label={t('book.name')}
          hint={t('book.name.hint')}
          defaultValue={book.title}
          maxLength={80}
        />
        <Field
          name="dedication"
          label={t('book.dedication')}
          hint={t('book.dedication.hint')}
          lines={3}
          defaultValue={book.dedication}
          maxLength={600}
        />
        <label className={styles.notes}>
          <input type="checkbox" name="with_notes" defaultChecked={book.with_notes} />
          <span>
            {t('book.notes')}
            <small>{t('book.notes.hint')}</small>
          </span>
        </label>
        <BookRecipes
          recipes={recipes}
          gone={book.gone}
          onChange={(next) => {
            print.reset();
            setRecipes(next);
          }}
        />
      </Form>
      <div className={styles.print}>
        <Button
          aria-disabled={print.isPending || recipes.length === 0}
          onClick={() => {
            if (!print.isPending && recipes.length > 0) print.mutate();
          }}
        >
          {t('book.print')}
        </Button>
        <p role="status">
          {print.isPending
            ? t('book.printing')
            : print.isSuccess
              ? t('book.printed')
              : t('book.unsaved')}
        </p>
        {print.error && <p role="alert">{describeProblem(print.error)}</p>}
      </div>
      {full ? (
        <p role="status">{t('book.full', { count: MOST })}</p>
      ) : (
        <>
          <BookIdeas ideas={book.ideas} chosen={recipes} onAdd={add} />
          <RecipePicker
            label={t('book.search')}
            chosen={null}
            onChoose={(recipe) => {
              if (recipe) add(recipe);
            }}
          />
        </>
      )}
    </div>
  );
}
