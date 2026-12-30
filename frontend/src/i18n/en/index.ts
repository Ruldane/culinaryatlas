import { accounts } from './accounts';
import { assistant } from './assistant';
import { atlas } from './atlas';
import { basket } from './basket';
import { batch } from './batch';
import { book } from './book';
import { lessons } from './lessons';
import { capsules } from './capsules';
import { common } from './common';
import { community } from './community';
import { cooking } from './cooking';
import { design } from './design';
import { dinners } from './dinners';
import { duels } from './duels';
import { ghosts } from './ghosts';
import { help } from './help';
import { homes } from './homes';
import { household } from './household';
import { ideas } from './ideas';
import { imports } from './imports';
import { journal } from './journal';
import { journeys } from './journeys';
import { legal } from './legal';
import { library } from './library';
import { memories } from './memories';
import { operations } from './operations';
import { planning } from './planning';
import { postcards } from './postcards';
import { reading } from './reading';
import { pocket } from './pocket';
import { receipts } from './receipts';
import { recipes } from './recipes';
import { reminders } from './reminders';
import { security } from './security';
import { shops } from './shops';
import { studio } from './studio';
import { suppers } from './suppers';
import { time } from './time';
import { weather } from './weather';

/** The texts by subject. No key stands in two of them. */
export const subjects = [
  common,
  accounts,
  pocket,
  receipts,
  recipes,
  reminders,
  atlas,
  assistant,
  community,
  cooking,
  studio,
  library,
  imports,
  help,
  homes,
  household,
  planning,
  reading,
  security,
  operations,
  legal,
  basket,
  batch,
  book,
  lessons,
  shops,
  ideas,
  journal,
  design,
  dinners,
  postcards,
  time,
  memories,
  journeys,
  duels,
  weather,
  suppers,
  ghosts,
  capsules,
];

/** Every text of the interface. */
export const texts = {
  ...common,
  ...accounts,
  ...pocket,
  ...receipts,
  ...recipes,
  ...reminders,
  ...atlas,
  ...assistant,
  ...community,
  ...cooking,
  ...studio,
  ...library,
  ...imports,
  ...help,
  ...homes,
  ...household,
  ...planning,
  ...reading,
  ...security,
  ...operations,
  ...legal,
  ...basket,
  ...batch,
  ...book,
  ...lessons,
  ...shops,
  ...ideas,
  ...journal,
  ...design,
  ...dinners,
  ...postcards,
  ...time,
  ...memories,
  ...journeys,
  ...duels,
  ...weather,
  ...suppers,
  ...ghosts,
  ...capsules,
};
