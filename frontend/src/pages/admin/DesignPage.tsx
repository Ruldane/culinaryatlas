import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Button, type ButtonVariant } from '@/components/ui/Button';
import { List, ListRow } from '@/components/ui/List';
import { Page } from '@/components/ui/Page';
import { PageHeader } from '@/components/ui/PageHeader';
import { Panel } from '@/components/ui/Panel';
import { Section } from '@/components/ui/Section';
import { Segmented } from '@/components/ui/Segmented';
import { Tag } from '@/components/ui/Tag';
import { RequireUser } from '@/features/accounts/RequireUser';
import { GROUPS } from '@/features/kitchen/map';
import { Rooms } from '@/features/kitchen/Rooms';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { t } from '@/i18n';

import styles from './DesignPage.module.css';

const COLORS = [
  ...(['background', 'surface', 'tint', 'sun', 'border', 'control-border'] as const),
  ...(['ink', 'ink-soft', 'muted', 'accent', 'warm', 'leaf'] as const),
].map((name) => `--color-${name}`);
const PAINTS = [
  ...(['tomato', 'orange', 'lemon', 'cream', 'white', 'leaf'] as const),
  ...(['sprout', 'sea', 'rose', 'plum', 'cocoa', 'toast'] as const),
].map((name) => `--paint-${name}`);
const TITLES = ['hero', 'title', 'heading', 'lead'] as const;
const TEXTS = ['lead', 'body', 'small'] as const;
const VARIANTS = ['primary', 'secondary', 'plain'] as const satisfies ButtonVariant[];
const SEASONS = [
  ['spring', t('design.choices.spring')],
  ['autumn', t('design.choices.autumn')],
] as const;

export function DesignPage() {
  return <RequireUser administrator>{() => <DesignSystem />}</RequireUser>;
}

/** Every token and every component, drawn by the code that the other pages use. */
function DesignSystem() {
  const [season, setSeason] = useState<'spring' | 'autumn'>('spring');
  return (
    <Page title={t('design.title')}>
      <PageHeader title={t('design.title')} text={t('design.text')} />
      <Section title={t('design.colors')} text={t('design.colors.text')}>
        <Swatches names={COLORS} />
        <Swatches names={PAINTS} />
      </Section>
      <Section title={t('design.type')} text={t('design.type.text')}>
        <Samples sizes={TITLES} className={styles.titles} />
        <Samples sizes={TEXTS} />
      </Section>
      <Section title={t('design.buttons')} text={t('design.buttons.text')}>
        <div className={styles.row}>
          {VARIANTS.map((variant) => (
            <Button key={variant} variant={variant}>
              {variant}
            </Button>
          ))}
          <Button size="large">{t('design.buttons.large')}</Button>
          <Button aria-disabled>{t('design.buttons.off')}</Button>
        </div>
      </Section>
      <Section title={t('design.choices')}>
        <div className={styles.row}>
          <Segmented
            label={t('design.choices.label')}
            options={SEASONS}
            chosen={season}
            onChoose={setSeason}
          />
          <Tag>{t('design.tag.quiet')}</Tag>
          <Tag tone="waiting">{t('design.tag.waiting')}</Tag>
          <Tag tone="done">{t('design.tag.done')}</Tag>
        </div>
      </Section>
      <Section title={t('design.forms')}>
        <Panel className={styles.form}>
          <Field name="name" label={t('design.forms.name')} hint={t('design.forms.hint')} />
          <Field
            name="course"
            label={t('design.forms.course')}
            choices={[
              ['soup', t('design.forms.soup')],
              ['dessert', t('design.forms.dessert')],
            ]}
          />
          <Field name="words" label={t('design.forms.words')} lines={3} />
        </Panel>
      </Section>
      <Section title={t('design.panels')}>
        <div className={styles.pair}>
          <Panel>
            <p>{t('design.panels.plain')}</p>
            <List>
              <ListRow title={t('design.forms.soup')}>
                <Tag tone="done">{t('design.tag.done')}</Tag>
              </ListRow>
              <ListRow title={t('design.forms.dessert')}>
                <Tag>{t('design.tag.quiet')}</Tag>
              </ListRow>
            </List>
          </Panel>
          <Panel tone="sun">
            <p>{t('design.panels.sun')}</p>
          </Panel>
        </div>
        <EmptyPlate foods={['lemon', 'garlic', 'pepper']}>
          <p>{t('design.empty')}</p>
        </EmptyPlate>
      </Section>
      <Section title={t('design.doors')}>
        <div className={styles.pair}>
          {GROUPS.map(({ name, rooms }) => (
            <Rooms
              key={name}
              title={t(`kitchen.group.${name}`)}
              tone={name}
              rooms={rooms.slice(0, 2)}
            />
          ))}
        </div>
      </Section>
    </Page>
  );
}

function Swatches({ names }: { names: readonly string[] }) {
  return (
    <ul className={styles.swatches}>
      {names.map((name) => (
        <li key={name}>
          <span style={{ background: `var(${name})` }} />
          <code>{name}</code>
        </li>
      ))}
    </ul>
  );
}

function Samples({ sizes, className }: { sizes: readonly string[]; className?: string }) {
  return (
    <div className={className}>
      {sizes.map((size) => (
        <p key={size} className={styles.sample} style={{ fontSize: `var(--text-${size})` }}>
          {t('design.type.sample')} <code>--text-{size}</code>
        </p>
      ))}
    </div>
  );
}
