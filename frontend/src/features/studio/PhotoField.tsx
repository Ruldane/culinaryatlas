import { useMutation, useQuery } from '@tanstack/react-query';
import { useFormContext, useWatch } from 'react-hook-form';

import { Field } from '@/components/forms/Field';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { CountryPlate } from '@/features/atlas/CountryPlate';
import { photoAddress } from '@/features/recipes/RecipePlate';
import { t } from '@/i18n';
import { dataOf, getPhoto, uploadPhoto } from '@/lib/api';

import { type DraftValues, emptyPhoto } from './draftForm';
import styles from './PhotoField.module.css';

const RIGHTS = [
  ['own', t('photo.rights.own')],
  ['licensed', t('photo.rights.licensed')],
] as const;

/** The plate of the recipe. Drop a photo on it, or press it to choose one. */
export function PhotoField({ seed }: { seed: string }) {
  const { register, setValue, control } = useFormContext<DraftValues>();
  const [photo, countries] = useWatch({ control, name: ['photo', 'countries'] });
  const id = photo?.media_id;
  const upload = useMutation({
    mutationFn: (file: File) => dataOf(uploadPhoto({ body: file })),
    onSuccess: (media) => {
      setValue('photo', photo ? { ...photo, media_id: media.id } : emptyPhoto(media.id), {
        shouldDirty: true,
      });
    },
  });
  const { data: media } = useQuery({
    queryKey: ['media', id],
    queryFn: ({ signal }) => dataOf(getPhoto({ path: { media_id: id ?? '' }, signal })),
    enabled: Boolean(id),
    // The worker needs a moment to prepare the copies.
    refetchInterval: ({ state }) => (state.data?.status === 'processing' ? 800 : false),
  });
  const ready = id && media?.status === 'ready';
  const state = upload.isPending ? 'uploading' : (id && media?.status) || 'empty';
  return (
    <section className={styles.photo} aria-label={t('photo.title')}>
      <div className={styles.plate}>
        <CountryPlate
          key={ready ? id : 'drawing'}
          country={countries[0]?.code}
          seed={seed}
          photo={ready ? { src: photoAddress(id, 'medium'), alt: '' } : undefined}
        />
        <input
          type="file"
          accept="image/jpeg,image/png,image/webp"
          aria-label={t(id ? 'photo.replace' : 'photo.choose')}
          onChange={(event) => {
            const [file] = event.target.files ?? [];
            // The same file can be chosen again after a problem.
            event.target.value = '';
            if (file) upload.mutate(file);
          }}
        />
      </div>
      <p role="status" className={styles.state}>
        {!upload.error && t(`photo.state.${state}`)}
      </p>
      {upload.error && <p role="alert">{describeProblem(upload.error)}</p>}
      {photo && (
        <div className={styles.words}>
          <Field
            label={t('photo.alt')}
            hint={t('photo.alt.hint')}
            maxLength={200}
            {...register('photo.alt_text')}
          />
          <Field label={t('photo.rights')} choices={RIGHTS} {...register('photo.rights')} />
          {photo.rights === 'licensed' && (
            <>
              <Field label={t('photo.attribution')} {...register('photo.attribution')} />
              <Field label={t('photo.license')} {...register('photo.license')} />
              <Field type="url" label={t('photo.license_url')} {...register('photo.license_url')} />
              <Field type="url" label={t('photo.source_url')} {...register('photo.source_url')} />
            </>
          )}
          <Button
            variant="secondary"
            onClick={() => {
              setValue('photo', null, { shouldDirty: true });
            }}
          >
            {t('photo.remove')}
          </Button>
        </div>
      )}
    </section>
  );
}
