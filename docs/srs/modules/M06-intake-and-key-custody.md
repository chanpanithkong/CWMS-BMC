# M06 Intake and key custody — build brief

- **Required Capabilities:** inspections, photos, key events, estimates
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-043 | M | Record visible condition by vehicle zone before work | The system shall record visible condition by vehicle zone before work. Acceptance: AC-043 (Section 22). Trace: Rules: BR-INT-01; Tables: inspections; API: API-INT-004; UI: UI-INT-01, UI-INT-05 |
| FR-044 | M | Capture acknowledgment or a documented exception | The system shall capture acknowledgment or a documented exception. Acceptance: AC-044 (Section 22). Trace: Rules: BR-INT-01; Tables: inspections; API: API-INT-003; UI: UI-INT-01, UI-INT-05 |
| FR-045 | M | Bind every image to its visit and permitted purpose | The system shall bind every image to its visit and permitted purpose. Acceptance: AC-045 (Section 22). Trace: Rules: BR-INT-02; Tables: photos; API: API-INT-009; UI: UI-INT-02, UI-INT-05 |
| FR-046 | M | Remove restricted evidence from ordinary staff view | The system shall remove restricted evidence from ordinary staff view. Acceptance: AC-046 (Section 22). Trace: Rules: BR-INT-02; Tables: photos; API: API-INT-008; UI: UI-INT-02, UI-INT-05 |
| FR-047 | M | Assign a unique active key tag at check-in | The system shall assign a unique active key tag at check-in. Acceptance: AC-047 (Section 22). Trace: Rules: BR-INT-03; Tables: key_events; API: API-INT-014; UI: UI-INT-03, UI-INT-05, UI-QAC-05 |
| FR-048 | M | Record each transfer of custody in sequence | The system shall record each transfer of custody in sequence. Acceptance: AC-048 (Section 22). Trace: Rules: BR-INT-03; Tables: key_events; API: API-INT-013; UI: UI-INT-03, UI-INT-05, UI-QAC-05 |
| FR-049 | M | Show itemized scope and total before work begins | The system shall show itemized scope and total before work begins. Acceptance: AC-049 (Section 22). Trace: Rules: BR-INT-04; Tables: estimates; API: API-INT-019; UI: UI-INT-04, UI-INT-05 |
| FR-050 | M | Freeze the accepted revision and customer evidence | The system shall freeze the accepted revision and customer evidence. Acceptance: AC-050 (Section 22). Trace: Rules: BR-INT-04; Tables: estimates; API: API-INT-020; UI: UI-INT-04, UI-INT-05 |
| FR-051 | M | Require customer evidence tied to the precise offer version and collection promise | The system shall require customer evidence tied to the precise offer version and collection promise. Acceptance: AC-051 (Section 22). Trace: Tables: estimates; API: API-INT-020; UI: UI-INT-04, UI-INT-05 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-INT-01 | Inspections | Record visible condition by vehicle zone before work. A left-door mark is visible on the handover comparison. | Capture acknowledgment or a documented exception. An unsigned intake without an exception cannot start. |
| BR-INT-02 | Photos | Bind every image to its visit and permitted purpose. An unrelated customer's consent cannot authorize upload. | Remove restricted evidence from ordinary staff view. Redacted photos remain inaccessible through a previous link. |
| BR-INT-03 | Key events | Assign a unique active key tag at check-in. Tag K17 cannot be held for two vehicles at once. | Record each transfer of custody in sequence. A transfer from a former holder fails. |
| BR-INT-04 | Estimates | Show itemized scope and total before work begins. USD 18 package plus USD 12 add-on less USD 3 shows USD 27. | Freeze the accepted revision and customer evidence. A later price edit cannot change revision 1. |

## Database tables

### `inspections`
_Inspections for intake and key custody. Module: M06 Intake and key custody. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| ticket_id | UUID | FK→tickets; IDX | N | - | Reference to tickets in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| inspector_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| condition_map | JSONB | - | N | - | Condition map. |
| belongings | JSONB | - | N | - | Belongings. |
| acknowledged_at | TIMESTAMPTZ | IDX | Y | - | Acknowledged at. UTC instant. |
| exception_reason | TEXT | - | Y | - | Exception reason. |

### `photos`
_Photos for intake and key custody. Module: M06 Intake and key custody. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| stage_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| purpose | TEXT | - | N | - | Purpose. |
| zone | TEXT | - | N | - | Zone. |
| object_ref | TEXT | IDX | N | - | Object ref. |
| checksum | TEXT | - | N | - | Checksum. |
| consent_id | UUID | FK→consents; IDX | N | - | Reference to consents in this network. |
| captured_at | TIMESTAMPTZ | IDX | N | - | Captured at. UTC instant. |
| expires_at | TIMESTAMPTZ | IDX | Y | - | Expires at. UTC instant. |

### `key_events`
_Key events for intake and key custody. Module: M06 Intake and key custody. Kind: ledger._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| tag | TEXT | - | N | - | Tag. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| recipient_ref | TEXT | IDX | N | - | Recipient ref. |
| action | TEXT | - | N | - | Action. |
| event_at | TIMESTAMPTZ | IDX | N | - | Event at. UTC instant. |
| previous_id | UUID | FK→key_events; IDX | Y | - | Reference to key events in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |

### `estimates`
_Estimates for intake and key custody. Module: M06 Intake and key custody. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| revision | INTEGER | - | N | - | Revision. |
| lines | JSONB | - | N | - | Lines. |
| gross | NUMERIC(18,4) | - | N | - | Gross. In document currency. |
| discount | NUMERIC(18,4) | - | N | - | Discount. In document currency. |
| tax | NUMERIC(18,4) | - | N | - | Tax. In document currency. |
| total | NUMERIC(18,4) | - | N | - | Total. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| evidence_ref | TEXT | IDX | Y | - | Evidence ref. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |
| supersedes_id | UUID | FK→estimates; IDX | Y | - | Reference to estimates in this network. |
| promised_at | TIMESTAMPTZ | IDX | N | - | Promised at. UTC instant. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| estimates | M06 Intake and key custody | draft → submitted → accepted; submitted → declined; submitted → expired |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-INT-001 | GET | /api/v1/inspections | List inspections (paged, filtered, sorted, scoped). | int.inspections:V | Query: page, page_size, sort, filter, q → 200 Page[InspectionListItem]; 401/403/422. |
| API-INT-002 | GET | /api/v1/inspections/{id} | Get one inspections with lines and links. | int.inspections:V | → 200 InspectionRead; 404. |
| API-INT-003 | POST | /api/v1/inspections/{id}/acknowledge | Capture dated acceptance and the exact record revision. | int.inspections:M | AcknowledgeRequest (source ID, version where applicable, parameters) → 200 InspectionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-004 | POST | /api/v1/inspections/record | Record action on inspections. | int.inspections:M | RecordRequest (source ID, version where applicable, parameters) → 200 InspectionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-005 | GET | /api/v1/inspections/{id}/history | Read-only view "history" of inspections. | int.inspections:V | Query parameters → 200 HistoryResponse. |
| API-INT-006 | GET | /api/v1/photos | List photos (paged, filtered, sorted, scoped). | int.photos:V | Query: page, page_size, sort, filter, q → 200 Page[PhotoListItem]; 401/403/422. |
| API-INT-007 | GET | /api/v1/photos/{id} | Get one photos with lines and links. | int.photos:V | → 200 PhotoRead; 404. |
| API-INT-008 | POST | /api/v1/photos/{id}/redact | Redact action on photos. | int.photos:M | RedactRequest (source ID, version where applicable, parameters) → 200 PhotoRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-009 | POST | /api/v1/photos/register | Register action on photos. | int.photos:M | RegisterRequest (source ID, version where applicable, parameters) → 200 PhotoRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-010 | GET | /api/v1/photos/{id}/history | Read-only view "history" of photos. | int.photos:V | Query parameters → 200 HistoryResponse. |
| API-INT-011 | GET | /api/v1/key-events | List key events (paged, filtered, sorted, scoped). | int.key_events:V | Query: page, page_size, sort, filter, q → 200 Page[KeyEventListItem]; 401/403/422. |
| API-INT-012 | GET | /api/v1/key-events/{id} | Get one key events with lines and links. | int.key_events:V | → 200 KeyEventRead; 404. |
| API-INT-013 | POST | /api/v1/key-events/{id}/reconcile | Compare source and committed events before applying a correction. | int.key_events:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 KeyEventRead; 409 INVALID_STATE, 422. |
| API-INT-014 | POST | /api/v1/key-events/record | Record action on key events. | int.key_events:M | RecordRequest (source ID, version where applicable, parameters) → 200 KeyEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-015 | GET | /api/v1/estimates | List estimates (paged, filtered, sorted, scoped). | int.estimates:V | Query: page, page_size, sort, filter, q → 200 Page[EstimateListItem]; 401/403/422. |
| API-INT-016 | POST | /api/v1/estimates | Create estimates (draft for documents). | int.estimates:C | EstimateCreate → 201 EstimateRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-INT-017 | GET | /api/v1/estimates/{id} | Get one estimates with lines and links. | int.estimates:V | → 200 EstimateRead; 404. |
| API-INT-018 | PATCH | /api/v1/estimates/{id} | Update estimates (draft/editable fields only). | int.estimates:U | EstimateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-INT-019 | POST | /api/v1/estimates/{id}/submit | Submit action on estimates. | int.estimates:M | SubmitRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-INT-020 | POST | /api/v1/estimates/{id}/accept | Accept action on estimates. | int.estimates:M | AcceptRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-021 | POST | /api/v1/estimates/{id}/decline | Decline action on estimates. | int.estimates:M | DeclineRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE, 422. |
| API-INT-022 | GET | /api/v1/estimates/{id}/history | Read-only view "history" of estimates. | int.estimates:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-INT-01 | Intake and key custody > Inspections | /int/inspections | Record visible condition by vehicle zone before work. | List and record detail. Show ticket id, vehicle id, inspector id, condition map, belongings, acknowledged at. | Filter, Inspect, record, acknowledge | int.inspections: API-INT-001–005 |
| UI-INT-02 | Intake and key custody > Photos | /int/photos | Bind every image to its visit and permitted purpose. | List and record detail. Show inspection id, stage id, purpose, zone, object ref, checksum. | Filter, Inspect, register, redact | int.photos: API-INT-006–010 |
| UI-INT-03 | Intake and key custody > Key events | /int/key-events | Assign a unique active key tag at check-in. | List and record detail. Show inspection id, tag, actor id, recipient ref, action, event at. | Filter, Inspect, record, reconcile | int.key_events: API-INT-011–014 |
| UI-INT-04 | Intake and key custody > Estimates | /int/estimates | Show itemized scope and total before work begins. | List and record detail. Show inspection id, revision, lines, gross, discount, tax. | Filter, Inspect, submit, accept, decline | int.estimates: API-INT-015–022 |
| UI-INT-05 | Intake and key custody > Condition review | /int/workspace | Condition review across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | int.inspections: API-INT-001–005; int.photos: API-INT-006–010; int.key_events: API-INT-011–014; int.estimates: API-INT-015–022 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-043 | Record visible condition by vehicle zone before work | FR-043; BR-INT-01 | A left-door mark is visible on the handover comparison. |
| AC-044 | Capture acknowledgment or a documented exception | FR-044; BR-INT-01 | An unsigned intake without an exception cannot start. |
| AC-045 | Bind every image to its visit and permitted purpose | FR-045; BR-INT-02 | An unrelated customer's consent cannot authorize upload. |
| AC-046 | Remove restricted evidence from ordinary staff view | FR-046; BR-INT-02 | Redacted photos remain inaccessible through a previous link. |
| AC-047 | Assign a unique active key tag at check-in | FR-047; BR-INT-03 | Tag K17 cannot be held for two vehicles at once. |
| AC-048 | Record each transfer of custody in sequence | FR-048; BR-INT-03 | A transfer from a former holder fails. |
| AC-049 | Show itemized scope and total before work begins | FR-049; BR-INT-04 | USD 18 package plus USD 12 add-on less USD 3 shows USD 27. |
| AC-050 | Freeze the accepted revision and customer evidence | FR-050; BR-INT-04 | A later price edit cannot change revision 1. |
| AC-051 | Require customer evidence tied to the precise offer version and collection promise | FR-051 | Acceptance of revision 1 cannot authorize a revised USD 35 total. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-043 | Record visible condition by vehicle zone before work | 1 | BR-INT-01 | inspections | API-INT-004 | UI-INT-01, UI-INT-05 | AC-043 | AT-043 ; TS-021, TS-066, TS-067, TS-068 |
| FR-044 | Capture acknowledgment or a documented exception | 1 | BR-INT-01 | inspections | API-INT-003 | UI-INT-01, UI-INT-05 | AC-044 | AT-044 |
| FR-045 | Bind every image to its visit and permitted purpose | 1 | BR-INT-02 | photos | API-INT-009 | UI-INT-02, UI-INT-05 | AC-045 | AT-045 ; TS-022, TS-067, TS-084, TS-086 |
| FR-046 | Remove restricted evidence from ordinary staff view | 1 | BR-INT-02 | photos | API-INT-008 | UI-INT-02, UI-INT-05 | AC-046 | AT-046 |
| FR-047 | Assign a unique active key tag at check-in | 1 | BR-INT-03 | key_events | API-INT-014 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-047 | AT-047 ; TS-023, TS-068 |
| FR-048 | Record each transfer of custody in sequence | 1 | BR-INT-03 | key_events | API-INT-013 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-048 | AT-048 |
| FR-049 | Show itemized scope and total before work begins | 1 | BR-INT-04 | estimates | API-INT-019 | UI-INT-04, UI-INT-05 | AC-049 | AT-049 ; TS-024, TS-070 |
| FR-050 | Freeze the accepted revision and customer evidence | 1 | BR-INT-04 | estimates | API-INT-020 | UI-INT-04, UI-INT-05 | AC-050 | AT-050 |
| FR-051 | Require customer evidence tied to the precise offer version and collection promise | 1 | — | estimates | API-INT-020 | UI-INT-04, UI-INT-05 | AC-051 | AT-051 |
