import { Field } from '@/components/forms/Field';
import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';

import styles from './SearchForm.module.css';

interface SearchFormProps {
  words: string | undefined;
  onSearch: (words: string) => void;
}

/** The words to look for. The filters beside the results do the rest. */
export function SearchForm({ words, onSearch }: SearchFormProps) {
  return (
    <search aria-label={t('search.label')}>
      <form
        className={styles.form}
        onSubmit={(event) => {
          event.preventDefault();
          const wanted = new FormData(event.currentTarget).get('query');
          onSearch(typeof wanted === 'string' ? wanted.trim() : '');
        }}
      >
        <Field
          name="query"
          type="search"
          label={t('search.query')}
          defaultValue={words}
          maxLength={100}
        />
        <Button type="submit">{t('search.submit')}</Button>
      </form>
    </search>
  );
}
