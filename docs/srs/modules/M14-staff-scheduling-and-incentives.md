# M14 Staff scheduling and incentives — build brief

- **Required Capabilities:** rosters, assignments, time entries, incentives
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 8

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-113 | M | Check assigned staff skills and duty intervals | The system shall check assigned staff skills and duty intervals. Acceptance: AC-113 (Section 22). Trace: Rules: BR-HR-01; Tables: rosters; API: API-HR-005; UI: UI-HR-01 |
| FR-114 | M | Prevent overlapping cross-branch duty | The system shall prevent overlapping cross-branch duty. Acceptance: AC-114 (Section 22). Trace: Rules: BR-HR-01; Tables: rosters; API: API-HR-006; UI: UI-HR-01 |
| FR-115 | M | Prevent overlapping exclusive assignments | The system shall prevent overlapping exclusive assignments. Acceptance: AC-115 (Section 22). Trace: Rules: BR-HR-02; Tables: assignments; API: API-HR-012; UI: UI-HR-02, UI-JOB-05 |
| FR-116 | M | Validate team contribution shares | The system shall validate team contribution shares. Acceptance: AC-116 (Section 22). Trace: Rules: BR-HR-02; Tables: assignments; API: API-HR-013; UI: UI-HR-02, UI-JOB-05 |
| FR-117 | M | Measure actual labor separately from elapsed bay time | The system shall measure actual labor separately from elapsed bay time. Acceptance: AC-117 (Section 22). Trace: Tables: time_entries; API: API-HR-019; UI: UI-HR-03 |
| FR-118 | M | Route manual time changes for approval | The system shall route manual time changes for approval. Acceptance: AC-118 (Section 22). Trace: Tables: time_entries; API: API-HR-020; UI: UI-HR-03 |
| FR-119 | M | Calculate incentives on eligible settled service revenue | The system shall calculate incentives on eligible settled service revenue. Acceptance: AC-119 (Section 22). Trace: Rules: BR-HR-04; Tables: incentives; API: API-HR-027; UI: UI-HR-04 |
| FR-120 | M | Adjust incentives after refunds | The system shall adjust incentives after refunds. Acceptance: AC-120 (Section 22). Trace: Rules: BR-HR-04; Tables: incentives; API: API-HR-028; UI: UI-HR-04 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-HR-01 | Rosters | Check assigned staff skills and duty intervals. A wash-only worker is excluded from polishing assignments. | Prevent overlapping cross-branch duty. An existing PP01 shift blocks simultaneous SR01 scheduling. |
| BR-HR-02 | Assignments | Prevent overlapping exclusive assignments. A technician working until 10:00 cannot start another task at 09:45. | Validate team contribution shares. A 60 and 40 percent split passes while 60 and 50 fails. |
| BR-HR-04 | Incentives | Calculate incentives on eligible settled service revenue. Ten percent of USD 27 yields a USD 2.70 pool. | Adjust incentives after refunds. A USD 5 eligible credit reduces the pool by USD 0.50. |

## Database tables

### `rosters`
_Rosters for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| user_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| skills | JSONB | - | N | - | Skills. |

### `assignments`
_Assignments for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| roster_id | UUID | FK→rosters; IDX | N | - | Reference to rosters in this network. |
| stage_id | UUID | FK→stages; IDX | N | - | Reference to stages in this network. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| share | NUMERIC(18,8) | - | N | - | Share. Store exact rate at event time. |
| exclusive | BOOLEAN | - | N | - | Exclusive. |

### `time_entries`
_Time entries for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| assignment_id | UUID | FK→assignments; IDX | N | - | Reference to assignments in this network. |
| clock_in | TIMESTAMPTZ | - | N | - | Clock in. UTC instant. |
| clock_out | TIMESTAMPTZ | - | Y | - | Clock out. UTC instant. |
| paused_min | INTEGER | - | N | - | Paused min. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |

### `incentives`
_Incentives for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| user_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| eligible | NUMERIC(18,4) | - | N | - | Eligible. In document currency. |
| rate | NUMERIC(18,8) | - | N | - | Rate. Store exact rate at event time. |
| share | NUMERIC(18,8) | - | N | - | Share. Store exact rate at event time. |
| accrued | NUMERIC(18,4) | - | N | - | Accrued. In document currency. |
| reversal_id | UUID | FK→incentives; IDX | Y | - | Reference to incentives in this network. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| incentives | M14 Staff scheduling and incentives | draft → approved → reversed |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-HR-001 | GET | /api/v1/rosters | List rosters (paged, filtered, sorted, scoped). | hr.rosters:V | Query: page, page_size, sort, filter, q → 200 Page[RosterListItem]; 401/403/422. |
| API-HR-002 | POST | /api/v1/rosters | Create rosters (draft for documents). | hr.rosters:C | RosterCreate → 201 RosterRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-003 | GET | /api/v1/rosters/{id} | Get one rosters with lines and links. | hr.rosters:V | → 200 RosterRead; 404. |
| API-HR-004 | PATCH | /api/v1/rosters/{id} | Update rosters (draft/editable fields only). | hr.rosters:U | RosterUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-HR-005 | POST | /api/v1/rosters/{id}/publish | Publish action on rosters. | hr.rosters:M | PublishRequest (source ID, version where applicable, parameters) → 200 RosterRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-006 | POST | /api/v1/rosters/{id}/withdraw | Withdraw action on rosters. | hr.rosters:M | WithdrawRequest (source ID, version where applicable, parameters) → 200 RosterRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-007 | GET | /api/v1/rosters/{id}/history | Read-only view "history" of rosters. | hr.rosters:V | Query parameters → 200 HistoryResponse. |
| API-HR-008 | GET | /api/v1/assignments | List assignments (paged, filtered, sorted, scoped). | hr.assignments:V | Query: page, page_size, sort, filter, q → 200 Page[AssignmentListItem]; 401/403/422. |
| API-HR-009 | POST | /api/v1/assignments | Create assignments (draft for documents). | hr.assignments:C | AssignmentCreate → 201 AssignmentRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-010 | GET | /api/v1/assignments/{id} | Get one assignments with lines and links. | hr.assignments:V | → 200 AssignmentRead; 404. |
| API-HR-011 | PATCH | /api/v1/assignments/{id} | Update assignments (draft/editable fields only). | hr.assignments:U | AssignmentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-HR-012 | POST | /api/v1/assignments/{id}/assign | Assign action on assignments. | hr.assignments:M | AssignRequest (source ID, version where applicable, parameters) → 200 AssignmentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-013 | POST | /api/v1/assignments/{id}/release | Verify release gates and record the final disposition once. | hr.assignments:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 AssignmentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-014 | GET | /api/v1/assignments/{id}/history | Read-only view "history" of assignments. | hr.assignments:V | Query parameters → 200 HistoryResponse. |
| API-HR-015 | GET | /api/v1/time-entries | List time entries (paged, filtered, sorted, scoped). | hr.time_entries:V | Query: page, page_size, sort, filter, q → 200 Page[TimeEntrieListItem]; 401/403/422. |
| API-HR-016 | POST | /api/v1/time-entries | Create time entries (draft for documents). | hr.time_entries:C | TimeEntrieCreate → 201 TimeEntrieRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-017 | GET | /api/v1/time-entries/{id} | Get one time entries with lines and links. | hr.time_entries:V | → 200 TimeEntrieRead; 404. |
| API-HR-018 | PATCH | /api/v1/time-entries/{id} | Update time entries (draft/editable fields only). | hr.time_entries:U | TimeEntrieUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-HR-019 | POST | /api/v1/time-entries/{id}/start | Start action on time entries. | hr.time_entries:M | StartRequest (source ID, version where applicable, parameters) → 200 TimeEntrieRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-HR-020 | POST | /api/v1/time-entries/{id}/stop | Stop action on time entries. | hr.time_entries:M | StopRequest (source ID, version where applicable, parameters) → 200 TimeEntrieRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-021 | POST | /api/v1/time-entries/{id}/approve | Check approval limit and separation of duties before recording the decision. | hr.time_entries:M | ApproveRequest (source ID, version where applicable, parameters) → 200 TimeEntrieRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-022 | GET | /api/v1/time-entries/{id}/history | Read-only view "history" of time entries. | hr.time_entries:V | Query parameters → 200 HistoryResponse. |
| API-HR-023 | GET | /api/v1/incentives | List incentives (paged, filtered, sorted, scoped). | hr.incentives:V | Query: page, page_size, sort, filter, q → 200 Page[IncentiveListItem]; 401/403/422. |
| API-HR-024 | POST | /api/v1/incentives | Create incentives (draft for documents). | hr.incentives:C | IncentiveCreate → 201 IncentiveRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-025 | GET | /api/v1/incentives/{id} | Get one incentives with lines and links. | hr.incentives:V | → 200 IncentiveRead; 404. |
| API-HR-026 | PATCH | /api/v1/incentives/{id} | Update incentives (draft/editable fields only). | hr.incentives:U | IncentiveUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-HR-027 | POST | /api/v1/incentives/{id}/calculate | Compute all applicable amounts from versioned inputs on the server. | hr.incentives:M | CalculateRequest (source ID, version where applicable, parameters) → 200 IncentiveRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-028 | POST | /api/v1/incentives/{id}/approve | Check approval limit and separation of duties before recording the decision. | hr.incentives:M | ApproveRequest (source ID, version where applicable, parameters) → 200 IncentiveRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-029 | POST | /api/v1/incentives/{id}/reverse | Append a compensating event with the original reference and reason. | hr.incentives:M | ReverseRequest (source ID, version where applicable, reason) → 200 IncentiveRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-030 | GET | /api/v1/incentives/{id}/history | Read-only view "history" of incentives. | hr.incentives:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-HR-01 | Staff scheduling and incentives > Rosters | /hr/rosters | Check assigned staff skills and duty intervals. | List and record detail. Show user id, branch id, starts at, ends at, skills. | Filter, Inspect, publish, withdraw | hr.rosters: API-HR-001–007 |
| UI-HR-02 | Staff scheduling and incentives > Assignments | /hr/assignments | Prevent overlapping exclusive assignments. | List and record detail. Show roster id, stage id, starts at, ends at, share, exclusive. | Filter, Inspect, assign, release | hr.assignments: API-HR-008–014 |
| UI-HR-03 | Staff scheduling and incentives > Time entries | /hr/time-entries | Measure actual labor separately from elapsed bay time. | List and record detail. Show assignment id, clock in, clock out, paused min, approved by. | Filter, Inspect, start, stop, approve | hr.time_entries: API-HR-015–022 |
| UI-HR-04 | Staff scheduling and incentives > Incentives | /hr/incentives | Calculate incentives on eligible settled service revenue. | List and record detail. Show invoice id, user id, eligible, rate, share, accrued. | Filter, Inspect, calculate, approve, reverse | hr.incentives: API-HR-023–030 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-113 | Check assigned staff skills and duty intervals | FR-113; BR-HR-01 | A wash-only worker is excluded from polishing assignments. |
| AC-114 | Prevent overlapping cross-branch duty | FR-114; BR-HR-01 | An existing PP01 shift blocks simultaneous SR01 scheduling. |
| AC-115 | Prevent overlapping exclusive assignments | FR-115; BR-HR-02 | A technician working until 10:00 cannot start another task at 09:45. |
| AC-116 | Validate team contribution shares | FR-116; BR-HR-02 | A 60 and 40 percent split passes while 60 and 50 fails. |
| AC-117 | Measure actual labor separately from elapsed bay time | FR-117 | Two workers active for 30 minutes yield 60 labor minutes. |
| AC-118 | Route manual time changes for approval | FR-118 | An edited duration is excluded until approved. |
| AC-119 | Calculate incentives on eligible settled service revenue | FR-119; BR-HR-04 | Ten percent of USD 27 yields a USD 2.70 pool. |
| AC-120 | Adjust incentives after refunds | FR-120; BR-HR-04 | A USD 5 eligible credit reduces the pool by USD 0.50. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-113 | Check assigned staff skills and duty intervals | 1 | BR-HR-01 | rosters | API-HR-005 | UI-HR-01 | AC-113 | AT-113 ; TS-053 |
| FR-114 | Prevent overlapping cross-branch duty | 1 | BR-HR-01 | rosters | API-HR-006 | UI-HR-01 | AC-114 | AT-114 |
| FR-115 | Prevent overlapping exclusive assignments | 1 | BR-HR-02 | assignments | API-HR-012 | UI-HR-02, UI-JOB-05 | AC-115 | AT-115 ; TS-054, TS-083 |
| FR-116 | Validate team contribution shares | 1 | BR-HR-02 | assignments | API-HR-013 | UI-HR-02, UI-JOB-05 | AC-116 | AT-116 |
| FR-117 | Measure actual labor separately from elapsed bay time | 1 | — | time_entries | API-HR-019 | UI-HR-03 | AC-117 | AT-117 ; TS-055, TS-072 |
| FR-118 | Route manual time changes for approval | 1 | — | time_entries | API-HR-020 | UI-HR-03 | AC-118 | AT-118 |
| FR-119 | Calculate incentives on eligible settled service revenue | 1 | BR-HR-04 | incentives | API-HR-027 | UI-HR-04 | AC-119 | AT-119 ; TS-056, TS-083 |
| FR-120 | Adjust incentives after refunds | 1 | BR-HR-04 | incentives | API-HR-028 | UI-HR-04 | AC-120 | AT-120 |
