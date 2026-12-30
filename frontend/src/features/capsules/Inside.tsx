import { useMutation } from '@tanstack/react-query';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { RecipeCards } from '@/features/recipes/RecipeCards';
import { t } from '@/i18n';
import type { HeldCapsule } from '@/lib/api';

import styles from './Inside.module.css';
import { Sound } from './Sound';

interface InsideProps {
  capsule: HeldCapsule;
  hear: () => Promise<Blob | File>;
  heading: 'h2' | 'h3' | 'h4';
}

/** What an open capsule holds: the words, the voice and the dish. */
export function Inside({ capsule, hear, heading }: InsideProps) {
  const voice = useMutation({ mutationFn: hear });
  return (
    <div className={styles.inside}>
      <blockquote>{capsule.words}</blockquote>
      {capsule.has_voice &&
        (voice.data ? (
          <Sound voice={voice.data} label={t('capsule.voice.of', { name: capsule.sender })} />
        ) : (
          <Button
            aria-disabled={voice.isPending}
            onClick={() => {
              if (!voice.isPending) voice.mutate();
            }}
          >
            {t('capsule.hear', { name: capsule.sender })}
          </Button>
        ))}
      {voice.error && <p role="alert">{describeProblem(voice.error)}</p>}
      {capsule.recipe && <RecipeCards heading={heading} recipes={[capsule.recipe]} />}
    </div>
  );
}
