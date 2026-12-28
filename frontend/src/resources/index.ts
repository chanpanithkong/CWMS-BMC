import { THIRD } from "@/resources/money";
import { FIRST } from "@/resources/people-and-prices";
import { PHASE2 } from "@/resources/phase2";
import type { Resource } from "@/resources/types";
import { SECOND } from "@/resources/work";
import { PeopleOf, VehiclesOf } from "@/resources/extras";

const EXTRAS: Record<string, Resource["extra"]> = { "/crm/customers": VehiclesOf, "/crm/vehicles": PeopleOf };

/** All record pages. app/[module]/[resource]/page.tsx shows them. */
export const RESOURCES: Resource[] = [...FIRST, ...SECOND, ...THIRD, ...PHASE2].map((r) => ({ ...r, extra: r.extra ?? EXTRAS[r.href] }));
export const byHref = (href: string) => RESOURCES.find((r) => r.href === href);
