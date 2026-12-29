import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useEffect } from 'react';
import { Link } from 'react-router';

import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { MoreButton } from '@/components/ui/MoreButton';
import { RequireUser } from '@/features/accounts/RequireUser';
import { unreadKey, useNews } from '@/features/community/useCommunity';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { formatMoment, t } from '@/i18n';
import { dataOf, type NotificationItem, readNotifications } from '@/lib/api';

import styles from './community.module.css';

export function NewsPage() {
  return <RequireUser>{() => <News />}</RequireUser>;
}

/** What happened. Seeing the page is reading it, and the new lines stay marked until it closes. */
function News() {
  const news = useNews();
  const queries = useQueryClient();
  const { mutate: markRead } = useMutation({
    mutationFn: () => dataOf(readNotifications()),
    onSuccess: () => queries.invalidateQueries({ queryKey: unreadKey }),
  });
  const items = news.data?.pages.flatMap((page) => page.items);
  const waiting = items?.some(({ read }) => !read) ?? false;

  useEffect(() => {
    if (waiting) markRead();
  }, [waiting, markRead]);

  return (
    <FormPage
      title={t('news.title')}
      aside={<Link to="/account/community">{t('account.community')}</Link>}
    >
      {news.error && <p role="alert">{describeProblem(news.error)}</p>}
      {items?.length === 0 && (
        <EmptyPlate foods={['lemon', 'garlic', 'pepper']}>
          <p>{t('news.empty')}</p>
        </EmptyPlate>
      )}
      <ul className={styles.news}>
        {items?.map((item) => (
          <li key={item.id} data-new={!item.read}>
            <Link to={addressOf(item)}>{sayWhat(item)}</Link>
            <small>{formatMoment(item.created_at)}</small>
          </li>
        ))}
      </ul>
      <MoreButton query={news} />
    </FormPage>
  );
}

function sayWhat({ kind, actor, recipe }: NotificationItem): string {
  return t(`news.${kind}`, {
    name: actor?.display_name ?? '',
    recipe: recipe?.title ?? t('news.recipe'),
  });
}

function addressOf({ kind, actor, recipe }: NotificationItem): string {
  if (kind === 'moderation') return '/account/decisions';
  if (kind === 'message') return `/messages/${actor?.handle ?? ''}`;
  if (kind === 'dinner') return '/dinners';
  if (kind === 'postcard') return '/postcards';
  if (kind === 'booking') return '/restaurant';
  if (kind === 'capsule') return '/capsules';
  if (kind === 'reminder') return '/reminders';
  if (kind === 'home') return '/our-home';
  if (kind === 'vote' || kind === 'winner') return '/vote';
  if (kind === 'follow') return `/cooks/${actor?.handle ?? ''}`;
  return recipe?.slug ? `/recipes/${recipe.slug}` : `/studio/${recipe?.id ?? ''}`;
}
