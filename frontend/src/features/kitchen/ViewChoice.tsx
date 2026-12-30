import { useState } from 'react';

import { Segmented } from '@/components/ui/Segmented';
import { t } from '@/i18n';
import { readStored, store } from '@/lib/stored';

export type View = 'pictures' | 'list';

const VIEWS = [
  ['pictures', t('kitchen.view.pictures')],
  ['list', t('kitchen.view.list')],
] as const satisfies readonly (readonly [View, string])[];

/** One choice for every page of doors, kept in this browser. */
export function useView() {
  const [view, setView] = useState<View>(
    readStored('kitchen-view') === 'list' ? 'list' : 'pictures',
  );
  const choose = (wanted: View) => {
    setView(wanted);
    store('kitchen-view', wanted);
  };
  return [view, choose] as const;
}

interface ViewChoiceProps {
  view: View;
  onChoose: (view: View) => void;
}

/** Doors with what is behind them, or their names only. */
export function ViewChoice({ view, onChoose }: ViewChoiceProps) {
  return <Segmented label={t('kitchen.view')} options={VIEWS} chosen={view} onChoose={onChoose} />;
}
