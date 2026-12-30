import { useMutation } from '@tanstack/react-query';
import { type ReactNode, useEffect, useRef } from 'react';

import { Button } from '@/components/ui/Button';
import { ApiFailure } from '@/lib/api';

import styles from './Form.module.css';
import { describeProblem, RefusedFields } from './problems';

interface FormProps {
  submitLabel: string;
  /** Receive the values by field name. A rejected promise is explained above the fields. */
  onSubmit: (values: Record<string, string>) => Promise<unknown>;
  children?: ReactNode;
  /** Shown once the server has accepted the form. */
  success?: string;
}

/** A form that sends its fields to the server and shows what the server refused. */
export function Form({ submitLabel, onSubmit, children, success }: FormProps) {
  const { mutate, isPending, isSuccess, error } = useMutation({ mutationFn: onSubmit });
  const problem = useRef<HTMLParagraphElement>(null);
  const fields = error instanceof ApiFailure ? error.fields : [];

  useEffect(() => {
    if (error) problem.current?.focus();
  }, [error]);

  return (
    <form
      className={styles.form}
      onSubmit={(event) => {
        event.preventDefault();
        if (isPending) return;
        const values: Record<string, string> = {};
        new FormData(event.currentTarget).forEach((value, name) => {
          if (typeof value === 'string') values[name] = value;
        });
        mutate(values);
      }}
    >
      {error && (
        <p ref={problem} role="alert" tabIndex={-1} className={styles.problem}>
          {describeProblem(error)}
        </p>
      )}
      <RefusedFields value={fields}>{children}</RefusedFields>
      <div className={styles.actions}>
        {/* Not disabled while it waits: that would take the focus away. */}
        <Button type="submit" aria-disabled={isPending}>
          {submitLabel}
        </Button>
        <p role="status" className={styles.success}>
          {isSuccess ? success : null}
        </p>
      </div>
    </form>
  );
}
