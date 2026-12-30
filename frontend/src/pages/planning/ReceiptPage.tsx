import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Panel } from '@/components/ui/Panel';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { describeReason, isRead, PhotoInput } from '@/features/planning/PhotoInput';
import { usePantry } from '@/features/planning/usePlanning';
import { ReceiptForm } from '@/features/receipts/ReceiptForm';
import { joinNames, t } from '@/i18n';
import { dataOf, getReceiptPhoto, type PutAway, readReceiptPhoto } from '@/lib/api';

export function ReceiptPage() {
  return <RequireUser>{() => <Loaded />}</RequireUser>;
}

function Loaded() {
  const { data: pantry, error } = usePantry();
  const [kept, setKept] = useState<PutAway>();
  return (
    <ToolPage
      tool="receipt"
      title={t('receipt.title')}
      text={t('receipt.text')}
      aside={<Link to="/pantry">{t('pantry.title')}</Link>}
    >
      <Panel>
        {error && <p role="alert">{describeProblem(error)}</p>}
        {!pantry && !error && <Waiting />}
        {kept && (
          <Kept
            kept={kept}
            onAgain={() => {
              setKept(undefined);
            }}
          />
        )}
        {pantry && !kept && <Reader reads={pantry.reads_photos} onKept={setKept} />}
      </Panel>
    </ToolPage>
  );
}

function Kept({ kept: { added, priced }, onAgain }: { kept: PutAway; onAgain: () => void }) {
  return (
    <div role="status">
      <p>{t('receipt.added', { names: joinNames(added) })}</p>
      <p>
        {priced.length > 0
          ? t('receipt.priced', { names: joinNames(priced) })
          : t('receipt.noPrice')}
      </p>
      <Button variant="secondary" onClick={onAgain}>
        {t('receipt.again')}
      </Button>
    </div>
  );
}

interface ReaderProps {
  reads: boolean;
  onKept: (kept: PutAway) => void;
}

/** A photo when the AI is open to this person, and always the lines by hand. */
function Reader({ reads, onKept }: ReaderProps) {
  const [byHand, setByHand] = useState(!reads);
  const upload = useMutation({
    mutationFn: (file: File) => dataOf(readReceiptPhoto({ body: file })),
  });
  const id = upload.data?.id;
  const { data: photo, error } = useQuery({
    queryKey: ['receipt-photo', id],
    queryFn: ({ signal }) => dataOf(getReceiptPhoto({ path: { photo_id: id ?? '' }, signal })),
    enabled: Boolean(id),
    refetchInterval: ({ state }) => (isRead(state.data?.status) ? false : 1000),
  });
  const problem = upload.error ?? error;
  const reading = upload.isPending || Boolean(id && !error && !isRead(photo?.status));
  if (byHand) {
    return (
      <>
        {!reads && <p>{t('receipt.off')}</p>}
        <ReceiptForm lines={[]} onKept={onKept} />
      </>
    );
  }
  return (
    <>
      <p>
        <strong>{t('receipt.privacy')}</strong>
      </p>
      {!reading && (
        <PhotoInput label={t(id ? 'shelf.again' : 'receipt.choose')} onFile={upload.mutate} />
      )}
      <p role="status">{reading && t('shelf.reading')}</p>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {photo?.status === 'failed' && (
        <p role="alert">
          {t('shelf.failed')}. {describeReason(photo.error)}
        </p>
      )}
      {photo?.status === 'succeeded' && photo.lines.length === 0 && <p>{t('receipt.nothing')}</p>}
      {photo?.status === 'succeeded' && photo.lines.length > 0 && (
        <>
          <p>{t('receipt.check')}</p>
          <ReceiptForm
            key={photo.id}
            lines={photo.lines}
            shop={photo.shop}
            day={photo.day}
            onKept={onKept}
          />
        </>
      )}
      {!reading && photo?.status !== 'succeeded' && (
        <div>
          <Button
            variant="secondary"
            onClick={() => {
              setByHand(true);
            }}
          >
            {t('receipt.byHand')}
          </Button>
        </div>
      )}
    </>
  );
}
