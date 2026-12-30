import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';
import { Link, useLocation } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { MoreButton } from '@/components/ui/MoreButton';
import { useCurrentUser } from '@/features/accounts/useSession';
import { formatDate, t } from '@/i18n';
import { addComment, type CommentItem, dataOf, deleteComment, editComment } from '@/lib/api';

import styles from './community.module.css';
import { Reactions } from './Reactions';
import { ReportForm } from './ReportForm';
import { useComments, useRefreshCommunity } from './useCommunity';

const LONGEST = 2000;

/** What readers say under a recipe. */
export function Comments({ slug }: { slug: string }) {
  const user = useCurrentUser();
  const { pathname } = useLocation();
  const comments = useComments(slug);
  const refresh = useRefreshCommunity();
  // A new form for the next comment.
  const [written, setWritten] = useState(0);
  const items = comments.data?.pages.flatMap((page) => page.items);
  return (
    <section className={styles.comments} aria-labelledby="comments-title">
      <h2 id="comments-title">{t('comments.title')}</h2>
      <Reactions slug={slug} />
      {user && (
        <Form
          key={written}
          submitLabel={t('comments.submit')}
          onSubmit={async ({ body = '' }) => {
            await dataOf(addComment({ path: { slug }, body: { body } }));
            await refresh();
            setWritten(written + 1);
          }}
        >
          <Field name="body" label={t('comments.body')} lines={3} maxLength={LONGEST} required />
        </Form>
      )}
      {user === null && (
        <p>
          <Link to="/sign-in" state={{ from: pathname }}>
            {t('comments.signIn')}
          </Link>
        </p>
      )}
      {comments.error && <p role="alert">{describeProblem(comments.error)}</p>}
      {items?.length === 0 && <p>{t('comments.empty')}</p>}
      <ul className={styles.list}>
        {items?.map((comment) => (
          <Comment key={comment.id} comment={comment} mayReport={Boolean(user)} />
        ))}
      </ul>
      <MoreButton query={comments} />
    </section>
  );
}

function Comment({ comment, mayReport }: { comment: CommentItem; mayReport: boolean }) {
  const [editing, setEditing] = useState(false);
  const refresh = useRefreshCommunity();
  const path = { comment_id: comment.id };
  const remove = useMutation({
    mutationFn: () => dataOf(deleteComment({ path })),
    onSuccess: refresh,
  });
  return (
    <li>
      <p className={styles.byline}>
        <Link to={`/cooks/${comment.author.handle}`}>{comment.author.display_name}</Link>{' '}
        <small>
          {formatDate(comment.created_at)}
          {comment.edited_at && `, ${t('comments.edited')}`}
        </small>
      </p>
      {editing ? (
        <Form
          submitLabel={t('comments.save')}
          onSubmit={async ({ body = '' }) => {
            await dataOf(editComment({ path, body: { body } }));
            await refresh();
            setEditing(false);
          }}
        >
          <Field
            name="body"
            label={t('comments.body')}
            defaultValue={comment.body}
            lines={3}
            maxLength={LONGEST}
            required
          />
        </Form>
      ) : (
        <p className={styles.words}>{comment.body}</p>
      )}
      {comment.mine ? (
        <div className={styles.actions}>
          <Button
            variant="secondary"
            onClick={() => {
              setEditing(!editing);
            }}
          >
            {t(editing ? 'comments.cancel' : 'comments.edit')}
          </Button>
          <ConfirmButton
            label={t('comments.delete')}
            question={t('comments.delete.question')}
            confirmLabel={t('comments.delete')}
            onConfirm={() => {
              remove.mutate();
            }}
          />
        </div>
      ) : (
        mayReport && <ReportForm target="comment" name={comment.id} />
      )}
      {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
    </li>
  );
}
