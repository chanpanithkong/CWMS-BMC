# M15 Reporting and integrations — build brief

- **Required Capabilities:** reports, messages, events, audits
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 8

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-121 | M | Limit operational reports to assigned branches | The system shall limit operational reports to assigned branches. Acceptance: AC-121 (Section 22). Trace: Rules: BR-GOV-01; Tables: reports; API: API-GOV-004; UI: UI-GOV-01, UI-GOV-05 |
| FR-122 | M | Recheck export permission on download | The system shall recheck export permission on download. Acceptance: AC-122 (Section 22). Trace: Rules: BR-GOV-01; Tables: reports; API: API-GOV-003; UI: UI-GOV-01, UI-GOV-05 |
| FR-123 | M | Deduplicate status messages by job and revision | The system shall deduplicate status messages by job and revision. Acceptance: AC-123 (Section 22). Trace: Rules: BR-GOV-02; Tables: messages; API: API-GOV-010; UI: UI-GOV-02 |
| FR-124 | M | Retain failures for controlled retry | The system shall retain failures for controlled retry. Acceptance: AC-124 (Section 22). Trace: Rules: BR-GOV-02; Tables: messages; API: API-GOV-011; UI: UI-GOV-02 |
| FR-125 | M | Authenticate incoming provider events before updating tender | The system shall authenticate incoming provider events before updating tender. Acceptance: AC-125 (Section 22). Trace: Tables: events; API: API-GOV-016; UI: UI-GOV-03 |
| FR-126 | M | Reject conflicting duplicate callbacks | The system shall reject conflicting duplicate callbacks. Acceptance: AC-126 (Section 22). Trace: Tables: events; API: API-GOV-015; UI: UI-GOV-03 |
| FR-127 | M | Record sensitive staff actions with actor and branch | The system shall record sensitive staff actions with actor and branch. Acceptance: AC-127 (Section 22). Trace: Tables: audits; API: API-GOV-020; UI: UI-GOV-04 |
| FR-128 | M | Limit exported evidence to approved fields | The system shall limit exported evidence to approved fields. Acceptance: AC-128 (Section 22). Trace: Tables: audits; API: API-GOV-019; UI: UI-GOV-04 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-GOV-01 | Reports | Limit operational reports to assigned branches. A PP01 report excludes SR01 transactions. | Recheck export permission on download. An expired export returns no file. |
| BR-GOV-02 | Messages | Deduplicate status messages by job and revision. Repeating ready status produces one notification. | Retain failures for controlled retry. A failed delivery does not reverse a passed inspection. |

## Database tables

### `reports`
_Reports for reporting and integrations. Module: M15 Reporting and integrations. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| owner_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| filters | JSONB | - | N | - | Filters. |
| report_code | TEXT | IDX | N | - | Report code. |
| artifact_ref | TEXT | IDX | Y | - | Artifact ref. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |

### `messages`
_Messages for reporting and integrations. Module: M15 Reporting and integrations. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| channel | TEXT | - | N | - | Channel. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| payload_ref | TEXT | IDX | N | - | Payload ref. |
| attempts | INTEGER | - | N | - | Attempts. |
| next_at | TIMESTAMPTZ | IDX | Y | - | Next at. UTC instant. |
| acknowledged_at | TIMESTAMPTZ | IDX | Y | - | Acknowledged at. UTC instant. |

### `events`
_Events for reporting and integrations. Module: M15 Reporting and integrations. Kind: ledger._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| provider | TEXT | - | N | - | Provider. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| payload_hash | TEXT | - | N | - | Payload hash. |
| received_at | TIMESTAMPTZ | IDX | N | - | Received at. UTC instant. |
| outcome | TEXT | - | N | - | Outcome. |
| payment_id | UUID | FK→payments; IDX | Y | - | Reference to payments in this network. |

### `audits`
_Audits for reporting and integrations. Module: M15 Reporting and integrations. Kind: ledger._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| action | TEXT | - | N | - | Action. |
| target_ref | TEXT | IDX | N | - | Target ref. |
| reason | TEXT | - | Y | - | Reason. |
| outcome | TEXT | - | N | - | Outcome. |
| at_time | TIMESTAMPTZ | - | N | - | At time. UTC instant. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-GOV-001 | GET | /api/v1/reports | List reports (paged, filtered, sorted, scoped). | gov.reports:V | Query: page, page_size, sort, filter, q → 200 Page[ReportListItem]; 401/403/422. |
| API-GOV-002 | GET | /api/v1/reports/{id} | Get one reports with lines and links. | gov.reports:V | → 200 ReportRead; 404. |
| API-GOV-003 | POST | /api/v1/reports/{id}/export | Export action on reports. | gov.reports:M | ExportRequest (source ID, version where applicable, parameters) → 200 ReportRead / 202 job; 409 INVALID_STATE, 422. |
| API-GOV-004 | POST | /api/v1/reports/run | Run action on reports. | gov.reports:M | RunRequest (source ID, version where applicable, parameters) → 200 ReportRead / 202 job; 409 INVALID_STATE, 422. |
| API-GOV-005 | GET | /api/v1/reports/{id}/history | Read-only view "history" of reports. | gov.reports:V | Query parameters → 200 HistoryResponse. |
| API-GOV-006 | GET | /api/v1/messages | List messages (paged, filtered, sorted, scoped). | gov.messages:V | Query: page, page_size, sort, filter, q → 200 Page[MessageListItem]; 401/403/422. |
| API-GOV-007 | POST | /api/v1/messages | Create messages (draft for documents). | gov.messages:C | MessageCreate → 201 MessageRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-GOV-008 | GET | /api/v1/messages/{id} | Get one messages with lines and links. | gov.messages:V | → 200 MessageRead; 404. |
| API-GOV-009 | PATCH | /api/v1/messages/{id} | Update messages (draft/editable fields only). | gov.messages:U | MessageUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-GOV-010 | POST | /api/v1/messages/{id}/dispatch | Dispatch action on messages. | gov.messages:M | DispatchRequest (source ID, version where applicable, parameters) → 200 MessageRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-GOV-011 | POST | /api/v1/messages/{id}/retry | Retry action on messages. | gov.messages:M | RetryRequest (source ID, version where applicable, parameters) → 200 MessageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-GOV-012 | GET | /api/v1/messages/{id}/history | Read-only view "history" of messages. | gov.messages:V | Query parameters → 200 HistoryResponse. |
| API-GOV-013 | GET | /api/v1/events | List events (paged, filtered, sorted, scoped). | gov.events:V | Query: page, page_size, sort, filter, q → 200 Page[EventListItem]; 401/403/422. |
| API-GOV-014 | GET | /api/v1/events/{id} | Get one events with lines and links. | gov.events:V | → 200 EventRead; 404. |
| API-GOV-015 | POST | /api/v1/events/{id}/reconcile | Compare source and committed events before applying a correction. | gov.events:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 EventRead; 409 INVALID_STATE, 422. |
| API-GOV-016 | POST | /api/v1/events/ingest | Authenticate and deduplicate the provider event before assigning a settlement. | gov.events:M | IngestRequest (source ID, version where applicable, parameters) → 200 EventRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-GOV-017 | GET | /api/v1/audits | List audits (paged, filtered, sorted, scoped). | gov.audits:V | Query: page, page_size, sort, filter, q → 200 Page[AuditListItem]; 401/403/422. |
| API-GOV-018 | GET | /api/v1/audits/{id} | Get one audits with lines and links. | gov.audits:V | → 200 AuditRead; 404. |
| API-GOV-019 | POST | /api/v1/audits/{id}/export | Export action on audits. | gov.audits:M | ExportRequest (source ID, version where applicable, parameters) → 200 AuditRead / 202 job; 409 INVALID_STATE, 422. |
| API-GOV-020 | POST | /api/v1/audits/record | Record action on audits. | gov.audits:M | RecordRequest (source ID, version where applicable, parameters) → 200 AuditRead; 409 INVALID_STATE, 422. Idempotency-Key. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-GOV-01 | Reporting and integrations > Reports | /gov/reports | Limit operational reports to assigned branches. | List and record detail. Show owner id, filters, report code, artifact ref, expires at. | Filter, Inspect, run, export | gov.reports: API-GOV-001–005 |
| UI-GOV-02 | Reporting and integrations > Messages | /gov/messages | Deduplicate status messages by job and revision. | List and record detail. Show channel, event ref, payload ref, attempts, next at, acknowledged at. | Filter, Inspect, dispatch, retry | gov.messages: API-GOV-006–012 |
| UI-GOV-03 | Reporting and integrations > Events | /gov/events | Authenticate incoming provider events before updating tender. | List and record detail. Show provider, event ref, payload hash, received at, outcome, payment id. | Filter, Inspect, ingest, reconcile | gov.events: API-GOV-013–016 |
| UI-GOV-04 | Reporting and integrations > Audits | /gov/audits | Record sensitive staff actions with actor and branch. | List and record detail. Show actor id, action, target ref, reason, outcome, at time. | Filter, Inspect, record, export | gov.audits: API-GOV-017–020 |
| UI-GOV-05 | Reporting and integrations > Branch performance | /gov/workspace | Branch performance across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | gov.reports: API-GOV-001–005; pay.shifts: API-PAY-017–021; flt.statements: API-FLT-022–028 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-121 | Limit operational reports to assigned branches | FR-121; BR-GOV-01 | A PP01 report excludes SR01 transactions. |
| AC-122 | Recheck export permission on download | FR-122; BR-GOV-01 | An expired export returns no file. |
| AC-123 | Deduplicate status messages by job and revision | FR-123; BR-GOV-02 | Repeating ready status produces one notification. |
| AC-124 | Retain failures for controlled retry | FR-124; BR-GOV-02 | A failed delivery does not reverse a passed inspection. |
| AC-125 | Authenticate incoming provider events before updating tender | FR-125 | Unverified payment evidence leaves the balance unchanged. |
| AC-126 | Reject conflicting duplicate callbacks | FR-126 | The same reference with a different amount opens review. |
| AC-127 | Record sensitive staff actions with actor and branch | FR-127 | Every key override identifies its approving manager. |
| AC-128 | Limit exported evidence to approved fields | FR-128 | A finance export omits customer photographs. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-121 | Limit operational reports to assigned branches | 1 | BR-GOV-01 | reports | API-GOV-004 | UI-GOV-01, UI-GOV-05 | AC-121 | AT-121 ; TS-057 |
| FR-122 | Recheck export permission on download | 1 | BR-GOV-01 | reports | API-GOV-003 | UI-GOV-01, UI-GOV-05 | AC-122 | AT-122 |
| FR-123 | Deduplicate status messages by job and revision | 1 | BR-GOV-02 | messages | API-GOV-010 | UI-GOV-02 | AC-123 | AT-123 ; TS-058 |
| FR-124 | Retain failures for controlled retry | 1 | BR-GOV-02 | messages | API-GOV-011 | UI-GOV-02 | AC-124 | AT-124 |
| FR-125 | Authenticate incoming provider events before updating tender | 1 | — | events | API-GOV-016 | UI-GOV-03 | AC-125 | AT-125 ; TS-059, TS-078, TS-080 |
| FR-126 | Reject conflicting duplicate callbacks | 1 | — | events | API-GOV-015 | UI-GOV-03 | AC-126 | AT-126 |
| FR-127 | Record sensitive staff actions with actor and branch | 1 | — | audits | API-GOV-020 | UI-GOV-04 | AC-127 | AT-127 ; TS-060 |
| FR-128 | Limit exported evidence to approved fields | 1 | — | audits | API-GOV-019 | UI-GOV-04 | AC-128 | AT-128 |
