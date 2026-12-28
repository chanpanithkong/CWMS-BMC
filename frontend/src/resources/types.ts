// What a record page needs to know about one SRS resource. The page itself is components/records/record-page.tsx.
import type { LucideIcon } from "lucide-react";
import type React from "react";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type Row = Record<string, any>;

export type Kind = "text" | "doc" | "status" | "word" | "date" | "datetime" | "money" | "quantity" | "number" | "percent" | "bool" | "ref" | "list" | "words" | "minutes";

export interface Column {
  key: string;
  label: string;
  kind?: Kind;
  /** Only in the detail, not in the list */
  detail?: boolean;
  /** Hidden in the list below this width */
  from?: "md" | "lg" | "xl";
  /** The field with the currency or the unit */
  unit?: string;
  /** Show something else than the plain value */
  show?: (row: Row, km: boolean) => React.ReactNode;
}

export type FieldKind =
  | "text" | "area" | "number" | "money" | "select" | "ref" | "date" | "datetime" | "bool" | "branch"
  | "items" | "services" | "checklist" | "zones" | "tags" | "skills" | "eligible" | "hours" | "policy" | "photo";

export interface Field {
  key: string;
  label: string;
  kind?: FieldKind;
  required?: boolean;
  help?: string;
  options?: readonly string[];
  /** Which records can be chosen (see REFS) and an extra filter for them */
  ref?: string;
  query?: (form: Row, row?: Row) => Record<string, string>;
  /** Start value; a function gets the record of an action */
  start?: unknown;
  when?: (form: Row, row?: Row) => boolean;
  step?: string;
  wide?: boolean;
}

export interface Action {
  verb: string;
  label: string;
  icon: LucideIcon;
  tone?: "danger" | "primary";
  when: (row: Row) => boolean;
  fields?: Field[];
  /** Asked before the action when there are no fields */
  text?: string;
  /** Default "manage" */
  perm?: string;
  /** Changes the answers into what the server wants */
  send?: (form: Row, row: Row) => Row;
}

export interface Command {
  label: string;
  title?: string;
  /** Path below the resource; empty = POST on the list */
  verb?: string;
  perm: string;
  fields: Field[];
  text?: string;
  send?: (form: Row) => Row;
}

export interface Resource {
  /** Address on the screen, e.g. "/crm/customers" */
  href: string;
  /** Address of the API, e.g. "/customers" */
  api: string;
  module: string;
  title: string;
  text: string;
  icon: LucideIcon;
  /** What a record is called in the title of its window */
  name: (row: Row) => string;
  columns: Column[];
  status?: { key: string; options: readonly string[] };
  filters?: { key: string; label: string; options: readonly string[] }[];
  dated?: boolean;
  search?: string;
  create?: Command;
  /** Other commands that make a record, e.g. "Generate" */
  edit?: { fields: Field[]; when: (row: Row) => boolean; send?: (form: Row, row: Row) => Row };
  actions?: Action[];
  extra?: React.ComponentType<{ row: Row; reload: () => void }>;
}
