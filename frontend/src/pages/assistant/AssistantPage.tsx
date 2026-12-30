import { Link, useNavigate, useParams, useSearchParams } from 'react-router';

import { PageHeader } from '@/components/ui/PageHeader';
import { ButtonLink } from '@/components/ui/Button';
import { Page } from '@/components/ui/Page';
import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Notice } from '@/components/ui/Notice';
import { Waiting } from '@/components/ui/Waiting';
import { Panel } from '@/components/ui/Panel';
import { RequireUser } from '@/features/accounts/RequireUser';
import { RunView } from '@/features/assistant/RunView';
import {
  isActive,
  useAsk,
  useDeleteThread,
  useThread,
  useThreads,
} from '@/features/assistant/useAssistant';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { useRecipe } from '@/features/recipes/useRecipe';
import { formatDate, t } from '@/i18n';
import { ApiFailure, type RunRequest } from '@/lib/api';

import { ADAPTED_TO, SIZES } from './choices';
import styles from './assistant.module.css';

/** Ask for a recipe in plain words, or adapt one. Each conversation has its address. */
export function AssistantPage() {
  const { id } = useParams();
  const [address] = useSearchParams();
  const slug = address.get('recipe');
  return (
    <RequireUser>
      {() => (id ? <Conversation id={id} /> : slug ? <Adapt slug={slug} /> : <NewConversation />)}
    </RequireUser>
  );
}

function NewConversation() {
  const threads = useThreads();
  return (
    <ToolPage
      tool="assistant"
      title={t('assistant.title')}
      text={t('assistant.intro')}
      className={styles.page}
    >
      {threads.data?.writes === false && <p role="status">{t('assistant.off')}</p>}
      <Panel>
        <Ask label={t('assistant.question')} hint={t('assistant.question.hint')} />
      </Panel>
      {threads.error && <p role="alert">{describeProblem(threads.error)}</p>}
      {threads.data && threads.data.items.length > 0 && (
        <section aria-labelledby="threads-title">
          <h2 id="threads-title">{t('assistant.threads')}</h2>
          <ul className={styles.threads}>
            {threads.data.items.map((thread) => (
              <li key={thread.id}>
                <Link to={`/assistant/${thread.id}`}>{thread.title}</Link>
                <small>{formatDate(thread.updated_at)}</small>
              </li>
            ))}
          </ul>
        </section>
      )}
    </ToolPage>
  );
}

function Conversation({ id }: { id: string }) {
  const { data: thread, error } = useThread(id);
  const remove = useDeleteThread();
  const navigate = useNavigate();
  if (error instanceof ApiFailure && (error.status === 404 || error.status === 422)) {
    return <Notice title={t('assistant.missing')} text={t('assistant.missing.text')} />;
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!thread) return <Waiting />;
  const busy = isActive(thread.runs.at(-1));
  return (
    <Page title={thread.title} className={styles.page}>
      <PageHeader
        title={t('assistant.title')}
        text={thread.title}
        actions={
          <ButtonLink variant="secondary" to="/assistant">
            {t('assistant.new')}
          </ButtonLink>
        }
      />
      {thread.runs.map((run) => (
        <RunView key={run.id} run={run} />
      ))}
      {!busy && (
        <Ask
          key={thread.runs.length}
          label={t('assistant.more')}
          hint={t('assistant.more.hint')}
          threadId={id}
        />
      )}
      <ConfirmButton
        label={t('assistant.delete')}
        question={t('assistant.delete.question')}
        confirmLabel={t('assistant.delete.confirm')}
        onConfirm={() => {
          remove.mutate(id, { onSuccess: () => void navigate('/assistant') });
        }}
      />
      {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
    </Page>
  );
}

function Adapt({ slug }: { slug: string }) {
  const { data: recipe, error } = useRecipe(slug);
  const threads = useThreads();
  if (error instanceof ApiFailure && error.status === 404) {
    return <Notice title={t('recipe.missing.title')} text={t('recipe.missing.text')} />;
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!recipe) return <Waiting />;
  return (
    <Page title={t('assistant.adapt')} className={styles.page}>
      <PageHeader
        title={t('assistant.adapt.title', { title: recipe.title })}
        text={t('assistant.adapt.intro')}
      />
      {threads.data?.writes === false ? (
        <p role="status">{t('assistant.adapt.off')}</p>
      ) : (
        <Ask label={t('assistant.adapt.question')} hint={t('assistant.adapt.hint')} recipe={slug} />
      )}
      <p>
        <Link to={`/recipes/${slug}`}>{t('assistant.adapt.back')}</Link>
      </p>
    </Page>
  );
}

interface AskProps {
  label: string;
  hint: string;
  threadId?: string;
  recipe?: string;
}

function Ask({ label, hint, threadId, recipe }: AskProps) {
  const ask = useAsk();
  const navigate = useNavigate();
  return (
    <Form
      submitLabel={recipe ? t('assistant.adapt') : t('assistant.submit')}
      onSubmit={async ({ question = '', servings, appliance }) => {
        const body: RunRequest = { question };
        if (threadId) body.thread_id = threadId;
        if (recipe) body.recipe = recipe;
        if (servings) body.servings = Number(servings);
        if (appliance) body.appliance = appliance as NonNullable<RunRequest['appliance']>;
        const run = await ask.mutateAsync(body);
        if (!threadId) await navigate(`/assistant/${run.thread_id}`);
      }}
    >
      <Field name="question" label={label} hint={hint} lines={3} maxLength={1000} required />
      {recipe && (
        <>
          <Field name="servings" label={t('assistant.servings')} choices={SIZES} />
          <Field name="appliance" label={t('assistant.appliance')} choices={ADAPTED_TO} />
        </>
      )}
    </Form>
  );
}
