import { Link } from 'react-router';

import { joinNames, t } from '@/i18n';
import type { FoodGroup } from '@/lib/api';

interface LeftOutNoteProps {
  groups: FoodGroup[];
  foods: string[];
}

/** Say what was left out, so that a short list is no mystery. */
export function LeftOutNote({ groups, foods }: LeftOutNoteProps) {
  const names = [...groups.map((group) => t(`group.${group}`)), ...foods];
  if (names.length === 0) return null;
  return (
    <p>
      {t('match.leftOut', { names: joinNames(names) })}{' '}
      <Link to="/preferences">{t('match.leftOut.change')}</Link>
    </p>
  );
}
