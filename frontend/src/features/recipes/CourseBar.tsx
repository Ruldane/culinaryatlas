import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';

import styles from './CourseBar.module.css';
import { CoursePicture } from './CoursePicture';
import { type Course, COURSES } from './filters';

interface CourseBarProps {
  chosen: Course | undefined;
  onChoose: (course: Course | undefined) => void;
}

/** The kinds of dishes, as a row of drawings. */
export function CourseBar({ chosen, onChoose }: CourseBarProps) {
  return (
    <div role="group" aria-label={t('recipe.course')} className={styles.bar}>
      {[undefined, ...COURSES].map((course) => (
        <Button
          key={course ?? 'all'}

          aria-pressed={chosen === course}
          onClick={() => {
            onChoose(chosen === course ? undefined : course);
          }}
        >
          <CoursePicture kind={course ?? 'all'} />
          {t(course ? `recipe.course.${course}` : 'recipe.course.all')}
        </Button>
      ))}
    </div>
  );
}
