import { CountryPlate } from '@/features/atlas/CountryPlate';
import type { RecipeSummary } from '@/lib/api';

type Size = 'small' | 'medium' | 'large';

interface RecipePlateProps {
  recipe: Pick<RecipeSummary, 'slug' | 'countries' | 'photo'>;
  size: Size;
  className?: string;
}

/** Address of one copy of a photo. */
export function photoAddress(mediaId: string, size: Size): string {
  return `/api/v1/media/${mediaId}/${size}`;
}

/** The dish on its plate: the photo when there is one, or else the drawing. */
export function RecipePlate({ recipe, size, className }: RecipePlateProps) {
  const { photo } = recipe;
  return (
    <CountryPlate
      key={photo?.media_id}
      className={className}
      country={recipe.countries[0]?.code}
      seed={recipe.slug}
      photo={photo ? { src: photoAddress(photo.media_id, size), alt: photo.alt_text } : undefined}
    />
  );
}
