import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import {
  ALLERGENS,
  DIETS,
  OTHER_GROUPS,
  readList,
  useChangePreferences,
  usePreferences,
} from '@/features/household/usePreferences';
import { HowItWorks } from '@/features/help/HowItWorks';
import { t } from '@/i18n';
import type { Appliance, FoodGroup, Preferences } from '@/lib/api';

import { Choices } from '@/components/forms/Choices';
import styles from './household.module.css';

const APPLIANCES = [
  'oven',
  'stovetop',
  'microwave',
  'air_fryer',
  'slow_cooker',
  'pressure_cooker',
  'rice_cooker',
  'steamer',
  'grill',
  'blender',
  'stand_mixer',
] as const satisfies readonly Appliance[];

export function PreferencesPage() {
  return <RequireUser>{() => <Loaded />}</RequireUser>;
}

function Loaded() {
  const { data, error } = usePreferences();
  if (error) return <p role="alert">{describeProblem(error)}</p>;
  if (!data) return <Waiting />;
  return (
    <div className={styles.page}>
      <PageTitle>{t('preferences.title')}</PageTitle>
      <h1>{t('preferences.title')}</h1>
      <HowItWorks tool="preferences" />
      <p>{t('preferences.intro')}</p>
      <p className={styles.safety}>{t('preferences.safety')}</p>
      <Editor saved={data} />
    </div>
  );
}

function Editor({ saved }: { saved: Preferences }) {
  const change = useChangePreferences();
  const [groups, setGroups] = useState<readonly FoodGroup[]>(saved.excluded_groups);
  const [appliances, setAppliances] = useState<readonly Appliance[]>(saved.appliances);

  return (
    <Form
      submitLabel={t('preferences.save')}
      success={t('preferences.saved')}
      onSubmit={(values) =>
        change.mutateAsync({
          excluded_groups: [...groups],
          excluded_foods: readList(values.excluded_foods ?? ''),
          household_size: values.household_size ? Number(values.household_size) : null,
          appliances: [...appliances],
        })
      }
    >
      <div className={styles.diets} role="group" aria-label={t('preferences.diets')}>
        <span aria-hidden="true">{t('preferences.diets')}</span>
        {(['vegetarian', 'vegan'] as const).map((diet) => (
          <button
            key={diet}
            type="button"
            className="quiet"
            onClick={() => {
              setGroups([...new Set([...groups, ...DIETS[diet]])]);
            }}
          >
            {t(`preferences.diet.${diet}`)}
          </button>
        ))}
      </div>
      <Choices
        title={t('preferences.allergens')}
        options={ALLERGENS.map((group) => [group, t(`group.${group}`)] as const)}
        chosen={groups}
        onChange={setGroups}
      />
      <Choices
        title={t('preferences.others')}
        options={OTHER_GROUPS.map((group) => [group, t(`group.${group}`)] as const)}
        chosen={groups}
        onChange={setGroups}
      />
      <Field
        name="excluded_foods"
        label={t('preferences.foods')}
        hint={t('preferences.foods.hint')}
        lines={3}
        defaultValue={saved.excluded_foods.join('\n')}
      />
      <Field
        name="household_size"
        type="number"
        min={1}
        max={20}
        label={t('preferences.size')}
        defaultValue={saved.household_size ?? ''}
      />
      <Choices
        title={t('preferences.appliances')}
        hint={t('preferences.appliances.hint')}
        options={APPLIANCES.map((name) => [name, t(`appliance.${name}`)] as const)}
        chosen={appliances}
        onChange={setAppliances}
      />
    </Form>
  );
}
