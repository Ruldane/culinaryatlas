import { useId } from 'react';
import { Link } from 'react-router';

import { formatDate, t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import styles from './Provenance.module.css';

/** Where the recipe comes from, near its title. */
export function OriginLabel({ recipe }: { recipe: RecipeDetail }) {
  const source = recipe.source?.title ?? '';
  const { adapted_from: parent, author } = recipe;
  return (
    <p className={styles.origin} data-origin={recipe.origin}>
      {recipe.origin === 'user' && author ? (
        <>
          {t('recipe.origin.by')} <Link to={`/cooks/${author.handle}`}>{author.display_name}</Link>
        </>
      ) : (
        t(`recipe.origin.${recipe.origin}`, { source })
      )}
      {parent && (
        <>
          {' '}
          {t('recipe.adaptedFrom')} <Link to={`/recipes/${parent.slug}`}>{parent.title}</Link>.
        </>
      )}
    </p>
  );
}

/** Credits that the license of an imported recipe requires. */
export function Credits({ recipe }: { recipe: RecipeDetail }) {
  const id = useId();
  const { source, photo } = recipe;
  if (!source && photo?.rights !== 'licensed') return null;
  return (
    <section className={styles.credits} aria-labelledby={id}>
      <h2 id={id}>{t('recipe.credits')}</h2>
      {source && <SourceCredit source={source} />}
      {photo?.rights === 'licensed' && <PhotoCredit photo={photo} />}
    </section>
  );
}

function PhotoCredit({ photo }: { photo: NonNullable<RecipeDetail['photo']> }) {
  return (
    <p>
      {photo.source_url ? (
        <a href={photo.source_url} rel="external noreferrer">
          {t('recipe.credits.photo')}
        </a>
      ) : (
        t('recipe.credits.photo')
      )}{' '}
      {t('recipe.credits.photo.by', { attribution: photo.attribution ?? '' })}{' '}
      <a href={photo.license_url ?? ''} rel="license noreferrer">
        {photo.license}
      </a>
      {t('recipe.credits.photo.changes')}
    </p>
  );
}

function SourceCredit({ source }: { source: NonNullable<RecipeDetail['source']> }) {
  return (
    <>
      <p>
        <a href={source.url} rel="external noreferrer">
          {source.title}
        </a>
        {'. '}
        {t('recipe.credits.by', { attribution: source.attribution })}{' '}
        <a href={source.license_url} rel="license noreferrer">
          {source.license}
        </a>
        .
      </p>
      <p>
        {source.revision &&
          t('recipe.credits.version', {
            revision: source.revision,
            date: formatDate(source.retrieved_at),
          })}{' '}
        {source.changes}
      </p>
    </>
  );
}
