/** The only way to the backend. Features import from here, never from ./generated. */
import { client } from './generated/client.gen';

// The API shares the origin of the page, in development as in production.
client.setConfig({ baseUrl: window.location.origin });

export { getReadiness } from './generated/sdk.gen';
