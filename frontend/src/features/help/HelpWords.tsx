import { t } from '@/i18n';

import type { Tool } from './tools';

const PARTS = ['does', 'asks', 'gives'] as const;

/** What a tool does, what it asks and what comes out. */
export function HelpWords({ tool, className }: { tool: Tool; className?: string }) {
  return (
    <dl className={className}>
      {PARTS.map((part) => (
        <div key={part}>
          <dt>{t(`help.${part}`)}</dt>
          <dd>{t(`help.${tool}.${part}`)}</dd>
        </div>
      ))}
    </dl>
  );
}
