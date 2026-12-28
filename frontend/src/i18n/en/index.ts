import { accounts } from './accounts';
import { assistant } from './assistant';
import { atlas } from './atlas';
import { common } from './common';
import { community } from './community';
import { cooking } from './cooking';
import { household } from './household';
import { imports } from './imports';
import { legal } from './legal';
import { library } from './library';
import { operations } from './operations';
import { planning } from './planning';
import { reading } from './reading';
import { recipes } from './recipes';
import { security } from './security';
import { studio } from './studio';

/** The texts by subject. No key stands in two of them. */
export const subjects = [
  common,
  accounts,
  recipes,
  atlas,
  assistant,
  community,
  cooking,
  studio,
  library,
  imports,
  household,
  planning,
  reading,
  security,
  operations,
  legal,
];

/** Every text of the interface. */
export const texts = {
  ...common,
  ...accounts,
  ...recipes,
  ...atlas,
  ...assistant,
  ...community,
  ...cooking,
  ...studio,
  ...library,
  ...imports,
  ...household,
  ...planning,
  ...reading,
  ...security,
  ...operations,
  ...legal,
};
