# M10 Memberships and rewards — build brief

- **Required Capabilities:** plans, memberships, redemptions, points
- **Depends on:** IAM and branch scope
- **Phase:** 2
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-079 | M | Bind prepaid plans to a versioned benefit and validity period | The system shall bind prepaid plans to a versioned benefit and validity period. Acceptance: AC-079 (Section 22). Trace: Rules: BR-MEM-01; Tables: plans; API: API-MEM-005; UI: UI-MEM-01 |
| FR-080 | M | Keep existing contracts on their sold terms | The system shall keep existing contracts on their sold terms. Acceptance: AC-080 (Section 22). Trace: Rules: BR-MEM-01; Tables: plans; API: API-MEM-006; UI: UI-MEM-01 |
| FR-081 | M | Verify settled purchase before activating prepaid benefits | The system shall verify settled purchase before activating prepaid benefits. Acceptance: AC-081 (Section 22). Trace: Rules: BR-MEM-02; Tables: memberships; API: API-MEM-012; UI: UI-MEM-02 |
| FR-082 | M | Check vehicle restrictions at redemption | The system shall check vehicle restrictions at redemption. Acceptance: AC-082 (Section 22). Trace: Rules: BR-MEM-02; Tables: memberships; API: API-MEM-013; UI: UI-MEM-02 |
| FR-083 | M | Lock the remaining balance when reserving a wash | The system shall lock the remaining balance when reserving a wash. Acceptance: AC-083 (Section 22). Trace: Rules: BR-MEM-03; Tables: redemptions; API: API-MEM-019; UI: UI-MEM-03 |
| FR-084 | M | Commit only once at authorized completion | The system shall commit only once at authorized completion. Acceptance: AC-084 (Section 22). Trace: Rules: BR-MEM-03; Tables: redemptions; API: API-MEM-020; UI: UI-MEM-03 |
| FR-085 | M | Award points only on eligible settled spend | The system shall award points only on eligible settled spend. Acceptance: AC-085 (Section 22). Trace: Tables: points; API: API-MEM-026; UI: UI-MEM-04 |
| FR-086 | M | Reverse only points affected by a credit | The system shall reverse only points affected by a credit. Acceptance: AC-086 (Section 22). Trace: Tables: points; API: API-MEM-025; UI: UI-MEM-04 |
| FR-087 | M | Restore a reserved benefit when an unused appointment is cancelled | The system shall restore a reserved benefit when an unused appointment is cancelled. Acceptance: AC-087 (Section 22). Trace: Tables: redemptions; API: API-MEM-021; UI: UI-MEM-03 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-MEM-01 | Plans | Bind prepaid plans to a versioned benefit and validity period. A five-wash plan grants exactly five uses. | Keep existing contracts on their sold terms. Retiring a plan prevents new enrollments only. |
| BR-MEM-02 | Memberships | Verify settled purchase before activating prepaid benefits. An unconfirmed payment grants zero available uses. | Check vehicle restrictions at redemption. A vehicle-specific plan rejects another vehicle. |
| BR-MEM-03 | Redemptions | Lock the remaining balance when reserving a wash. Two branches competing for the final use produce one hold. | Commit only once at authorized completion. One completed wash reduces five uses to four. |

## Database tables

### `plans`
_Plans for memberships and rewards. Module: M10 Memberships and rewards. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| revision | INTEGER | - | N | - | Revision. |
| benefit_service_id | UUID | FK→services; IDX | N | - | Reference to services in this network. |
| included_count | INTEGER | - | N | - | Included count. |
| valid_days | INTEGER | - | N | - | Valid days. |
| price | NUMERIC(18,4) | - | N | - | Price. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| terms | JSONB | - | N | - | Terms. |

### `memberships`
_Memberships for memberships and rewards. Module: M10 Memberships and rewards. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| plan_id | UUID | FK→plans; IDX | N | - | Reference to plans in this network. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | Y | - | Reference to vehicles in this network. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| sale_ref | TEXT | IDX | N | - | Sale ref. |

### `redemptions`
_Redemptions for memberships and rewards. Module: M10 Memberships and rewards. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| membership_id | UUID | FK→memberships; IDX | N | - | Reference to memberships in this network. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| units | INTEGER | - | N | - | Units. |
| held_until | TIMESTAMPTZ | - | Y | - | Held until. UTC instant. |
| committed_at | TIMESTAMPTZ | IDX | Y | - | Committed at. UTC instant. |
| reversal_ref | TEXT | IDX | Y | - | Reversal ref. |

### `points`
_Points for memberships and rewards. Module: M10 Memberships and rewards. Kind: ledger._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| delta | INTEGER | - | N | - | Delta. |
| reason | TEXT | - | N | - | Reason. |
| prior_id | UUID | FK→points; IDX | Y | - | Reference to points in this network. |
| event_at | TIMESTAMPTZ | IDX | N | - | Event at. UTC instant. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| memberships | M10 Memberships and rewards | pending → active → suspended; suspended → active; active → expired |
| redemptions | M10 Memberships and rewards | reserved → committed; reserved → released |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-MEM-001 | GET | /api/v1/plans | List plans (paged, filtered, sorted, scoped). | mem.plans:V | Query: page, page_size, sort, filter, q → 200 Page[PlanListItem]; 401/403/422. |
| API-MEM-002 | POST | /api/v1/plans | Create plans (draft for documents). | mem.plans:C | PlanCreate → 201 PlanRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-MEM-003 | GET | /api/v1/plans/{id} | Get one plans with lines and links. | mem.plans:V | → 200 PlanRead; 404. |
| API-MEM-004 | PATCH | /api/v1/plans/{id} | Update plans (draft/editable fields only). | mem.plans:U | PlanUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-005 | POST | /api/v1/plans/{id}/publish | Publish action on plans. | mem.plans:M | PublishRequest (source ID, version where applicable, parameters) → 200 PlanRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-006 | POST | /api/v1/plans/{id}/retire | Retire action on plans. | mem.plans:M | RetireRequest (source ID, version where applicable, parameters) → 200 PlanRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-007 | GET | /api/v1/plans/{id}/history | Read-only view "history" of plans. | mem.plans:V | Query parameters → 200 HistoryResponse. |
| API-MEM-008 | GET | /api/v1/memberships | List memberships (paged, filtered, sorted, scoped). | mem.memberships:V | Query: page, page_size, sort, filter, q → 200 Page[MembershipListItem]; 401/403/422. |
| API-MEM-009 | POST | /api/v1/memberships | Create memberships (draft for documents). | mem.memberships:C | MembershipCreate → 201 MembershipRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-MEM-010 | GET | /api/v1/memberships/{id} | Get one memberships with lines and links. | mem.memberships:V | → 200 MembershipRead; 404. |
| API-MEM-011 | PATCH | /api/v1/memberships/{id} | Update memberships (draft/editable fields only). | mem.memberships:U | MembershipUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-012 | POST | /api/v1/memberships/{id}/activate | Activate action on memberships. | mem.memberships:M | ActivateRequest (source ID, version where applicable, parameters) → 200 MembershipRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-013 | POST | /api/v1/memberships/{id}/suspend | Suspend action on memberships. | mem.memberships:M | SuspendRequest (source ID, version where applicable, parameters) → 200 MembershipRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-014 | GET | /api/v1/memberships/{id}/history | Read-only view "history" of memberships. | mem.memberships:V | Query parameters → 200 HistoryResponse. |
| API-MEM-015 | GET | /api/v1/redemptions | List redemptions (paged, filtered, sorted, scoped). | mem.redemptions:V | Query: page, page_size, sort, filter, q → 200 Page[RedemptionListItem]; 401/403/422. |
| API-MEM-016 | POST | /api/v1/redemptions | Create redemptions (draft for documents). | mem.redemptions:C | RedemptionCreate → 201 RedemptionRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-MEM-017 | GET | /api/v1/redemptions/{id} | Get one redemptions with lines and links. | mem.redemptions:V | → 200 RedemptionRead; 404. |
| API-MEM-018 | PATCH | /api/v1/redemptions/{id} | Update redemptions (draft/editable fields only). | mem.redemptions:U | RedemptionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-019 | POST | /api/v1/redemptions/{id}/reserve | Lock availability and return a dated claim or a conflict. | mem.redemptions:M | ReserveRequest (source ID, version where applicable, parameters) → 200 RedemptionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-020 | POST | /api/v1/redemptions/{id}/commit | Commit action on redemptions. | mem.redemptions:M | CommitRequest (source ID, version where applicable, parameters) → 200 RedemptionRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-MEM-021 | POST | /api/v1/redemptions/{id}/release | Verify release gates and record the final disposition once. | mem.redemptions:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 RedemptionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-022 | GET | /api/v1/redemptions/{id}/history | Read-only view "history" of redemptions. | mem.redemptions:V | Query parameters → 200 HistoryResponse. |
| API-MEM-023 | GET | /api/v1/points | List points (paged, filtered, sorted, scoped). | mem.points:V | Query: page, page_size, sort, filter, q → 200 Page[PointListItem]; 401/403/422. |
| API-MEM-024 | GET | /api/v1/points/{id} | Get one points with lines and links. | mem.points:V | → 200 PointRead; 404. |
| API-MEM-025 | POST | /api/v1/points/{id}/reverse | Append a compensating event with the original reference and reason. | mem.points:M | ReverseRequest (source ID, version where applicable, reason) → 200 PointRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-026 | POST | /api/v1/points/award | Award action on points. | mem.points:M | AwardRequest (source ID, version where applicable, parameters) → 200 PointRead; 409 INVALID_STATE, 422. Idempotency-Key. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-MEM-01 | Memberships and rewards > Plans | /mem/plans | Bind prepaid plans to a versioned benefit and validity period. | List and record detail. Show code, revision, benefit service id, included count, valid days, price. | Filter, Inspect, publish, retire | mem.plans: API-MEM-001–007 |
| UI-MEM-02 | Memberships and rewards > Memberships | /mem/memberships | Verify settled purchase before activating prepaid benefits. | List and record detail. Show plan id, customer id, vehicle id, starts at, ends at, sale ref. | Filter, Inspect, activate, suspend | mem.memberships: API-MEM-008–014 |
| UI-MEM-03 | Memberships and rewards > Redemptions | /mem/redemptions | Lock the remaining balance when reserving a wash. | List and record detail. Show membership id, job id, units, held until, committed at, reversal ref. | Filter, Inspect, reserve, commit, release | mem.redemptions: API-MEM-015–022 |
| UI-MEM-04 | Memberships and rewards > Points | /mem/points | Award points only on eligible settled spend. | List and record detail. Show customer id, invoice id, delta, reason, prior id, event at. | Filter, Inspect, award, reverse | mem.points: API-MEM-023–026 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-079 | Bind prepaid plans to a versioned benefit and validity period | FR-079; BR-MEM-01 | A five-wash plan grants exactly five uses. |
| AC-080 | Keep existing contracts on their sold terms | FR-080; BR-MEM-01 | Retiring a plan prevents new enrollments only. |
| AC-081 | Verify settled purchase before activating prepaid benefits | FR-081; BR-MEM-02 | An unconfirmed payment grants zero available uses. |
| AC-082 | Check vehicle restrictions at redemption | FR-082; BR-MEM-02 | A vehicle-specific plan rejects another vehicle. |
| AC-083 | Lock the remaining balance when reserving a wash | FR-083; BR-MEM-03 | Two branches competing for the final use produce one hold. |
| AC-084 | Commit only once at authorized completion | FR-084; BR-MEM-03 | One completed wash reduces five uses to four. |
| AC-085 | Award points only on eligible settled spend | FR-085 | One point per whole USD on USD 27 yields 27 points. |
| AC-086 | Reverse only points affected by a credit | FR-086 | A USD 5 eligible refund reduces 27 to 22. |
| AC-087 | Restore a reserved benefit when an unused appointment is cancelled | FR-087 | One released hold restores availability from four to five. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-079 | Bind prepaid plans to a versioned benefit and validity period | 2 | BR-MEM-01 | plans | API-MEM-005 | UI-MEM-01 | AC-079 | AT-079 ; TS-037 |
| FR-080 | Keep existing contracts on their sold terms | 2 | BR-MEM-01 | plans | API-MEM-006 | UI-MEM-01 | AC-080 | AT-080 |
| FR-081 | Verify settled purchase before activating prepaid benefits | 2 | BR-MEM-02 | memberships | API-MEM-012 | UI-MEM-02 | AC-081 | AT-081 ; TS-038, TS-076 |
| FR-082 | Check vehicle restrictions at redemption | 2 | BR-MEM-02 | memberships | API-MEM-013 | UI-MEM-02 | AC-082 | AT-082 |
| FR-083 | Lock the remaining balance when reserving a wash | 2 | BR-MEM-03 | redemptions | API-MEM-019 | UI-MEM-03 | AC-083 | AT-083 ; TS-039, TS-076 |
| FR-084 | Commit only once at authorized completion | 2 | BR-MEM-03 | redemptions | API-MEM-020 | UI-MEM-03 | AC-084 | AT-084 |
| FR-085 | Award points only on eligible settled spend | 2 | — | points | API-MEM-026 | UI-MEM-04 | AC-085 | AT-085 ; TS-040 |
| FR-086 | Reverse only points affected by a credit | 2 | — | points | API-MEM-025 | UI-MEM-04 | AC-086 | AT-086 |
| FR-087 | Restore a reserved benefit when an unused appointment is cancelled | 2 | — | redemptions | API-MEM-021 | UI-MEM-03 | AC-087 | AT-087 |
