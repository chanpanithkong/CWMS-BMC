# M07 Wash and detailing operations — build brief

- **Required Capabilities:** jobs, stages, changes, stage events
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-052 | M | Open one active work order per authorized intake | The system shall open one active work order per authorized intake. Acceptance: AC-052 (Section 22). Trace: Rules: BR-JOB-01; Tables: jobs; API: API-JOB-006; UI: UI-JOB-01, UI-JOB-05 |
| FR-053 | M | Start only with accepted scope and custody evidence | The system shall start only with accepted scope and custody evidence. Acceptance: AC-053 (Section 22). Trace: Rules: BR-JOB-01; Tables: jobs; API: API-JOB-003; UI: UI-JOB-01, UI-JOB-05 |
| FR-054 | M | Enforce stage dependencies and recorded waiting periods | The system shall enforce stage dependencies and recorded waiting periods. Acceptance: AC-054 (Section 22). Trace: Rules: BR-JOB-02; Tables: stages; API: API-JOB-012; UI: UI-JOB-02, UI-JOB-05 |
| FR-055 | M | Require completed checklist evidence before stage completion | The system shall require completed checklist evidence before stage completion. Acceptance: AC-055 (Section 22). Trace: Rules: BR-JOB-02; Tables: stages; API: API-JOB-013; UI: UI-JOB-02, UI-JOB-05 |
| FR-056 | M | Obtain authorization for additional work and revised collection time | The system shall obtain authorization for additional work and revised collection time. Acceptance: AC-056 (Section 22). Trace: Rules: BR-JOB-03; Tables: changes; API: API-JOB-021; UI: UI-JOB-03 |
| FR-057 | M | Retain the original scope after refusal | The system shall retain the original scope after refusal. Acceptance: AC-057 (Section 22). Trace: Rules: BR-JOB-03; Tables: changes; API: API-JOB-022; UI: UI-JOB-03 |
| FR-058 | M | Record pauses and resumptions without deleting prior events | The system shall record pauses and resumptions without deleting prior events. Acceptance: AC-058 (Section 22). Trace: Tables: stage_events; API: API-JOB-028; UI: UI-JOB-04 |
| FR-059 | M | Retain the occupied bay during a pause unless explicitly released | The system shall retain the occupied bay during a pause unless explicitly released. Acceptance: AC-059 (Section 22). Trace: Tables: stage_events; API: API-JOB-027; UI: UI-JOB-04 |
| FR-060 | M | Retain completed tasks and material evidence on early cancellation | The system shall retain completed tasks and material evidence on early cancellation. Acceptance: AC-060 (Section 22). Trace: Tables: jobs; API: API-JOB-005; UI: UI-JOB-01, UI-JOB-05 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-JOB-01 | Jobs | Open one active work order per authorized intake. Repeated opening of intake IN17 returns J17. | Start only with accepted scope and custody evidence. A draft estimate cannot start paid work. |
| BR-JOB-02 | Stages | Enforce stage dependencies and recorded waiting periods. A finishing stage due at 11:00 cannot start at 10:59. | Require completed checklist evidence before stage completion. One unresolved mandatory item keeps the stage open. |
| BR-JOB-03 | Changes | Obtain authorization for additional work and revised collection time. A proposed USD 8 extra remains unbillable before acceptance. | Retain the original scope after refusal. A declined extra creates no task or charge. |

## Database tables

### `jobs`
_Jobs for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| estimate_id | UUID | FK→estimates; IDX | N | - | Reference to estimates in this network. |
| opened_at | TIMESTAMPTZ | IDX | N | - | Opened at. UTC instant. |
| promised_at | TIMESTAMPTZ | IDX | N | - | Promised at. UTC instant. |
| finished_at | TIMESTAMPTZ | IDX | Y | - | Finished at. UTC instant. |
| lead_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |

### `stages`
_Stages for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| service_id | UUID | FK→services; IDX | N | - | Reference to services in this network. |
| sequence_no | INTEGER | IDX | N | - | Sequence no. |
| predecessor_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| planned_min | INTEGER | - | N | - | Planned min. |
| started_at | TIMESTAMPTZ | IDX | Y | - | Started at. UTC instant. |
| ended_at | TIMESTAMPTZ | IDX | Y | - | Ended at. UTC instant. |
| ready_after | TIMESTAMPTZ | - | Y | - | Ready after. UTC instant. |
| checklist | JSONB | - | N | - | Checklist. |

### `changes`
_Changes for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| estimate_id | UUID | FK→estimates; IDX | N | - | Reference to estimates in this network. |
| reason | TEXT | - | N | - | Reason. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| decision_at | TIMESTAMPTZ | IDX | Y | - | Decision at. UTC instant. |
| evidence_ref | TEXT | IDX | Y | - | Evidence ref. |
| approved_by_ref | TEXT | IDX | Y | - | Approved by ref. |

### `stage_events`
_Stage events for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: ledger._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| stage_id | UUID | FK→stages; IDX | N | - | Reference to stages in this network. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| kind | TEXT | - | N | - | Kind. |
| event_at | TIMESTAMPTZ | IDX | N | - | Event at. UTC instant. |
| reason | TEXT | - | Y | - | Reason. |
| evidence | JSONB | - | N | - | Evidence. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| jobs | M07 Wash and detailing operations | open → active → checking → ready → collected; checking → rework → checking; open → cancelled; active → cancelled |
| stages | M07 Wash and detailing operations | planned → active → completed; active → paused → active; planned → cancelled |
| changes | M07 Wash and detailing operations | draft → submitted → approved; submitted → declined |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-JOB-001 | GET | /api/v1/jobs | List jobs (paged, filtered, sorted, scoped). | job.jobs:V | Query: page, page_size, sort, filter, q → 200 Page[JobListItem]; 401/403/422. |
| API-JOB-002 | GET | /api/v1/jobs/{id} | Get one jobs with lines and links. | job.jobs:V | → 200 JobRead; 404. |
| API-JOB-003 | POST | /api/v1/jobs/{id}/start | Start action on jobs. | job.jobs:M | StartRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-JOB-004 | POST | /api/v1/jobs/{id}/complete | Complete action on jobs. | job.jobs:M | CompleteRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-005 | POST | /api/v1/jobs/{id}/cancel | Cancel action on jobs. | job.jobs:M | CancelRequest (source ID, version where applicable, reason) → 200 JobRead; 409 INVALID_STATE, 422. |
| API-JOB-006 | POST | /api/v1/jobs/open | Open action on jobs. | job.jobs:M | OpenRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-007 | GET | /api/v1/jobs/{id}/history | Read-only view "history" of jobs. | job.jobs:V | Query parameters → 200 HistoryResponse. |
| API-JOB-008 | GET | /api/v1/stages | List stages (paged, filtered, sorted, scoped). | job.stages:V | Query: page, page_size, sort, filter, q → 200 Page[StageListItem]; 401/403/422. |
| API-JOB-009 | POST | /api/v1/stages | Create stages (draft for documents). | job.stages:C | StageCreate → 201 StageRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-JOB-010 | GET | /api/v1/stages/{id} | Get one stages with lines and links. | job.stages:V | → 200 StageRead; 404. |
| API-JOB-011 | PATCH | /api/v1/stages/{id} | Update stages (draft/editable fields only). | job.stages:U | StageUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-012 | POST | /api/v1/stages/{id}/start | Start action on stages. | job.stages:M | StartRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-JOB-013 | POST | /api/v1/stages/{id}/complete | Complete action on stages. | job.stages:M | CompleteRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-014 | POST | /api/v1/stages/{id}/pause | Pause action on stages. | job.stages:M | PauseRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-015 | POST | /api/v1/stages/{id}/resume | Resume action on stages. | job.stages:M | ResumeRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-016 | GET | /api/v1/stages/{id}/history | Read-only view "history" of stages. | job.stages:V | Query parameters → 200 HistoryResponse. |
| API-JOB-017 | GET | /api/v1/changes | List changes (paged, filtered, sorted, scoped). | job.changes:V | Query: page, page_size, sort, filter, q → 200 Page[ChangeListItem]; 401/403/422. |
| API-JOB-018 | POST | /api/v1/changes | Create changes (draft for documents). | job.changes:C | ChangeCreate → 201 ChangeRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-JOB-019 | GET | /api/v1/changes/{id} | Get one changes with lines and links. | job.changes:V | → 200 ChangeRead; 404. |
| API-JOB-020 | PATCH | /api/v1/changes/{id} | Update changes (draft/editable fields only). | job.changes:U | ChangeUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-021 | POST | /api/v1/changes/{id}/submit | Submit action on changes. | job.changes:M | SubmitRequest (source ID, version where applicable, parameters) → 200 ChangeRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-JOB-022 | POST | /api/v1/changes/{id}/approve | Check approval limit and separation of duties before recording the decision. | job.changes:M | ApproveRequest (source ID, version where applicable, parameters) → 200 ChangeRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-023 | POST | /api/v1/changes/{id}/decline | Decline action on changes. | job.changes:M | DeclineRequest (source ID, version where applicable, parameters) → 200 ChangeRead; 409 INVALID_STATE, 422. |
| API-JOB-024 | GET | /api/v1/changes/{id}/history | Read-only view "history" of changes. | job.changes:V | Query parameters → 200 HistoryResponse. |
| API-JOB-025 | GET | /api/v1/stage-events | List stage events (paged, filtered, sorted, scoped). | job.stage_events:V | Query: page, page_size, sort, filter, q → 200 Page[StageEventListItem]; 401/403/422. |
| API-JOB-026 | GET | /api/v1/stage-events/{id} | Get one stage events with lines and links. | job.stage_events:V | → 200 StageEventRead; 404. |
| API-JOB-027 | POST | /api/v1/stage-events/{id}/correct | Correct action on stage events. | job.stage_events:M | CorrectRequest (source ID, version where applicable, parameters) → 200 StageEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-028 | POST | /api/v1/stage-events/record | Record action on stage events. | job.stage_events:M | RecordRequest (source ID, version where applicable, parameters) → 200 StageEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-JOB-01 | Wash and detailing operations > Jobs | /job/jobs | Open one active work order per authorized intake. | List and record detail. Show inspection id, estimate id, opened at, promised at, finished at, lead id. | Filter, Inspect, open, start, complete, cancel | job.jobs: API-JOB-001–007 |
| UI-JOB-02 | Wash and detailing operations > Stages | /job/stages | Enforce stage dependencies and recorded waiting periods. | List and record detail. Show job id, service id, sequence no, predecessor id, planned min, started at. | Filter, Inspect, start, complete, pause, resume | job.stages: API-JOB-008–016 |
| UI-JOB-03 | Wash and detailing operations > Changes | /job/changes | Obtain authorization for additional work and revised collection time. | List and record detail. Show job id, estimate id, reason, requested by, decision at, evidence ref. | Filter, Inspect, submit, approve, decline | job.changes: API-JOB-017–024 |
| UI-JOB-04 | Wash and detailing operations > Stage events | /job/stage-events | Record pauses and resumptions without deleting prior events. | List and record detail. Show stage id, actor id, kind, event at, reason, evidence. | Filter, Inspect, record, correct | job.stage_events: API-JOB-025–028 |
| UI-JOB-05 | Wash and detailing operations > Live production board | /job/workspace | Live production board across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | job.jobs: API-JOB-001–007; job.stages: API-JOB-008–016; bay.allocations: API-BAY-008–014; hr.assignments: API-HR-008–014 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-052 | Open one active work order per authorized intake | FR-052; BR-JOB-01 | Repeated opening of intake IN17 returns J17. |
| AC-053 | Start only with accepted scope and custody evidence | FR-053; BR-JOB-01 | A draft estimate cannot start paid work. |
| AC-054 | Enforce stage dependencies and recorded waiting periods | FR-054; BR-JOB-02 | A finishing stage due at 11:00 cannot start at 10:59. |
| AC-055 | Require completed checklist evidence before stage completion | FR-055; BR-JOB-02 | One unresolved mandatory item keeps the stage open. |
| AC-056 | Obtain authorization for additional work and revised collection time | FR-056; BR-JOB-03 | A proposed USD 8 extra remains unbillable before acceptance. |
| AC-057 | Retain the original scope after refusal | FR-057; BR-JOB-03 | A declined extra creates no task or charge. |
| AC-058 | Record pauses and resumptions without deleting prior events | FR-058 | A 45 minute interval with 10 paused minutes yields 35 active minutes. |
| AC-059 | Retain the occupied bay during a pause unless explicitly released | FR-059 | A paused vehicle still blocks its bay. |
| AC-060 | Retain completed tasks and material evidence on early cancellation | FR-060 | A cancelled partial wash retains the posted 120 mL issue. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-052 | Open one active work order per authorized intake | 1 | BR-JOB-01 | jobs | API-JOB-006 | UI-JOB-01, UI-JOB-05 | AC-052 | AT-052 ; TS-025 |
| FR-053 | Start only with accepted scope and custody evidence | 1 | BR-JOB-01 | jobs | API-JOB-003 | UI-JOB-01, UI-JOB-05 | AC-053 | AT-053 |
| FR-054 | Enforce stage dependencies and recorded waiting periods | 1 | BR-JOB-02 | stages | API-JOB-012 | UI-JOB-02, UI-JOB-05 | AC-054 | AT-054 ; TS-026, TS-075 |
| FR-055 | Require completed checklist evidence before stage completion | 1 | BR-JOB-02 | stages | API-JOB-013 | UI-JOB-02, UI-JOB-05 | AC-055 | AT-055 |
| FR-056 | Obtain authorization for additional work and revised collection time | 1 | BR-JOB-03 | changes | API-JOB-021 | UI-JOB-03 | AC-056 | AT-056 ; TS-027, TS-069, TS-070 |
| FR-057 | Retain the original scope after refusal | 1 | BR-JOB-03 | changes | API-JOB-022 | UI-JOB-03 | AC-057 | AT-057 |
| FR-058 | Record pauses and resumptions without deleting prior events | 1 | — | stage_events | API-JOB-028 | UI-JOB-04 | AC-058 | AT-058 ; TS-028, TS-072 |
| FR-059 | Retain the occupied bay during a pause unless explicitly released | 1 | — | stage_events | API-JOB-027 | UI-JOB-04 | AC-059 | AT-059 |
| FR-060 | Retain completed tasks and material evidence on early cancellation | 1 | — | jobs | API-JOB-005 | UI-JOB-01, UI-JOB-05 | AC-060 | AT-060 |
