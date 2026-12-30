import type { ComponentType } from 'react';
import type { RouteObject } from 'react-router';

type PropsOf<Page> = Page extends ComponentType<infer Props> ? Props : never;
type Given<Page> = Partial<PropsOf<Page>> & { key?: string };

/**
 * A page at an address. Its code is only loaded when someone opens it.
 *
 * `props` tells apart two addresses that share one page. With a `key`, going from one address
 * to the other starts the page afresh.
 */
export function page<Name extends string, Page extends ComponentType<never>>(
  path: string,
  load: () => Promise<Record<Name, Page>>,
  name: Name,
  props?: Given<Page>,
): RouteObject {
  return {
    path,
    lazy: async () => {
      const Page = (await load())[name] as ComponentType<object>;
      const { key, ...rest } = props ?? {};
      return { element: <Page key={key} {...rest} /> };
    },
  };
}
