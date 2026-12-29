import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { ShownOnce } from '@/components/ui/ShownOnce';
import { RequireUser } from '@/features/accounts/RequireUser';
import { formatDate, t } from '@/i18n';
import {
  createToken,
  dataOf,
  listTokens,
  revokeToken,
  type Scope,
  type TokenItem,
  type TokenRequest,
} from '@/lib/api';
import { Choices } from '@/components/forms/Choices';

import styles from './TokensPage.module.css';

const TOKENS = ['tokens'];
const SCOPES: Scope[] = [
  'recipe:read',
  'assistant:run',
  'kitchen:read',
  'kitchen:write',
  'household:read',
  'household:write',
];
const LIFETIMES = (['30', '7', '90'] as const).map(
  (days) => [days, t(`tokens.days.${days}`)] as const,
);

export function TokensPage() {
  return <RequireUser>{() => <Tokens />}</RequireUser>;
}

function Tokens() {
  const queries = useQueryClient();
  const [scopes, setScopes] = useState<readonly Scope[]>(['recipe:read']);
  const refresh = () => queries.invalidateQueries({ queryKey: TOKENS });
  const list = useQuery({
    queryKey: TOKENS,
    queryFn: ({ signal }) => dataOf(listTokens({ signal })),
  });
  const create = useMutation({
    mutationFn: (body: TokenRequest) => dataOf(createToken({ body })),
    onSuccess: refresh,
  });
  const revoke = useMutation({
    mutationFn: (id: string) => dataOf(revokeToken({ path: { token_id: id } })),
    onSuccess: refresh,
  });
  const problem = list.error ?? revoke.error;
  const items = list.data?.items ?? [];
  return (
    <FormPage title={t('tokens.title')} text={t('tokens.text')}>
      {create.data && (
        <ShownOnce
          key={create.data.item.id}
          text={t('tokens.created')}
          secret={create.data.token}
        />
      )}
      <Form
        submitLabel={t('tokens.create')}
        onSubmit={({ name = '', days }) =>
          create.mutateAsync({
            name,
            days: Number(days) as TokenRequest['days'],
            scopes: [...scopes],
          })
        }
      >
        <Field
          name="name"
          label={t('tokens.name')}
          hint={t('tokens.name.hint')}
          maxLength={60}
          required
        />
        <Choices
          title={t('tokens.scopes')}
          options={SCOPES.map((scope) => [scope, t(`tokens.scope.${scope}`)] as const)}
          chosen={scopes}
          onChange={setScopes}
        />
        <Field name="days" label={t('tokens.days')} choices={LIFETIMES} />
      </Form>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {items.length > 0 && (
        <section aria-labelledby="tokens-title">
          <h2 id="tokens-title">{t('tokens.list')}</h2>
          <ul className={styles.list}>
            {items.map((item) => (
              <Token
                key={item.id}
                item={item}
                onRevoke={() => {
                  revoke.mutate(item.id);
                }}
              />
            ))}
          </ul>
        </section>
      )}
    </FormPage>
  );
}

function Token({ item, onRevoke }: { item: TokenItem; onRevoke: () => void }) {
  const { name, scopes, expires_at, last_used_at } = item;
  return (
    <li>
      <strong>{name}</strong>
      {scopes.map((scope) => (
        <span key={scope}>{t(`tokens.scope.${scope}`)}</span>
      ))}
      <small>
        {t('tokens.until', { date: formatDate(expires_at) })}.{' '}
        {last_used_at ? t('tokens.used', { date: formatDate(last_used_at) }) : t('tokens.unused')}.
      </small>
      <ConfirmButton
        label={t('tokens.revoke', { name })}
        question={t('tokens.revoke.question', { name })}
        confirmLabel={t('tokens.revoke.confirm')}
        onConfirm={onRevoke}
      />
    </li>
  );
}
