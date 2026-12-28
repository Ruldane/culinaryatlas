import type { ErrorResponse } from './generated/types.gen';

/** A request that did not succeed. `code` is stable and has a text in the interface. */
export class ApiFailure extends Error {
  readonly status: number;
  readonly code: string;
  /** Names of the refused fields, without their position in the request. */
  readonly fields: string[];
  readonly retryAfterSeconds: number;

  constructor(error: unknown, response: Response | undefined) {
    const detail = isErrorResponse(error) ? error.error : undefined;
    const code = detail?.code ?? (response ? 'unexpected' : 'unreachable');
    super(code);
    this.name = 'ApiFailure';
    this.status = response?.status ?? 0;
    this.code = code;
    this.fields = (detail?.fields ?? []).map((field) => field.replace(/^(body|query|path)\./, ''));
    this.retryAfterSeconds = Number(response?.headers.get('retry-after') ?? 0);
  }
}

function isErrorResponse(value: unknown): value is ErrorResponse {
  return typeof value === 'object' && value !== null && 'error' in value;
}

interface Result<T> {
  data?: T;
  error?: unknown;
  response?: Response;
}

/** Return the data of a request, or throw an ApiFailure. */
export async function dataOf<T>(request: Promise<Result<T>>): Promise<T> {
  const { data, error, response } = await request;
  if (error !== undefined || !response?.ok) throw new ApiFailure(error, response);
  return data as T;
}
