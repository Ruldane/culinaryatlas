import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { useLinkToken } from '@/features/accounts/useLinkToken';
import { DinnerRoom } from '@/features/dinners/DinnerRoom';
import { useGuestRoom } from '@/features/dinners/useDinners';
import { formatMoment, t } from '@/i18n';

/** Where the guest arrives, with a link and without an account. */
export function TogetherPage() {
  const secret = useLinkToken('token');
  if (!secret) return <Notice title={t('dinners.missing')} text={t('link.missing.text')} />;
  return <Guest secret={secret} />;
}

function Guest({ secret }: { secret: string }) {
  const { room, note } = useGuestRoom(secret);
  if (room.error && !room.data) {
    return <Notice title={t('dinners.missing')} text={describeProblem(room.error)} />;
  }
  if (!room.data) return <Waiting />;
  const { host, guest, recipe, serve_at } = room.data;
  if (!guest.joined) {
    return (
      <FormPage
        title={t('dinners.invited', { name: host.name ?? '' })}
        text={t('dinners.invited.text', { recipe: recipe.title, moment: formatMoment(serve_at) })}
      >
        <Form
          submitLabel={t('dinners.join')}
          onSubmit={({ name = '' }) => note.mutateAsync({ name })}
        >
          <Field
            name="name"
            label={t('dinners.name')}
            hint={t('dinners.name.hint')}
            maxLength={40}
            required
          />
        </Form>
      </FormPage>
    );
  }
  return (
    <>
      <PageTitle>{recipe.title}</PageTitle>
      <DinnerRoom room={room.data} receivedAt={room.dataUpdatedAt} onProgress={note.mutate}>
        {note.error && <p role="alert">{describeProblem(note.error)}</p>}
      </DinnerRoom>
    </>
  );
}
