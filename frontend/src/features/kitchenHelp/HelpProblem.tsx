import { describeProblem } from '@/components/forms/problems';
import { hasMessage, t } from '@/i18n';
import type { KitchenHelp } from '@/lib/api';

/** Why there is no answer: the request was refused, or the model did not manage. */
export function HelpProblem({
  title,
  problem,
  help,
}: {
  title: string;
  /** A refusal that no form shows already. */
  problem?: Error | null;
  help: KitchenHelp | undefined;
}) {
  if (problem) return <p role="alert">{describeProblem(problem)}</p>;
  if (help?.status !== 'failed') return null;
  const key = `problem.${help.error ?? ''}`;
  return (
    <p role="alert">
      {title}. {hasMessage(key) ? t(key) : t('problem.unexpected')}
    </p>
  );
}
