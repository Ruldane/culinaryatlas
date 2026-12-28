import { createContext } from 'react';

import { hasMessage, t } from '@/i18n';
import { ApiFailure } from '@/lib/api';

/** Names of the fields that the server refused, for the fields of the same form. */
export const RefusedFields = createContext<readonly string[]>([]);

/** Explain a failure to the person, without its technical cause. */
export function describeProblem(error: unknown): string {
  if (!(error instanceof ApiFailure)) return t('problem.unexpected');
  const key = `problem.${error.code}`;
  const minutes = Math.max(1, Math.ceil(error.retryAfterSeconds / 60));
  return t(hasMessage(key) ? key : 'problem.unexpected', { minutes });
}
