# M08 Quality and collection — build brief

- **Required Capabilities:** checks, reworks, handovers, incidents
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-061 | M | Apply a service-specific checklist to completed work | The system shall apply a service-specific checklist to completed work. Acceptance: AC-061 (Section 22). Trace: Rules: BR-QAC-01; Tables: checks; API: API-QAC-004; UI: UI-QAC-01, UI-QAC-05 |
| FR-062 | M | Require independent final review for configured premium packages | The system shall require independent final review for configured premium packages. Acceptance: AC-062 (Section 22). Trace: Rules: BR-QAC-01; Tables: checks; API: API-QAC-003; UI: UI-QAC-01, UI-QAC-05 |
| FR-063 | M | Link failed checks to corrective work without new customer charges | The system shall link failed checks to corrective work without new customer charges. Acceptance: AC-063 (Section 22). Trace: Rules: BR-QAC-02; Tables: reworks; API: API-QAC-009; UI: UI-QAC-02 |
| FR-064 | M | Require a passing recheck before closure | The system shall require a passing recheck before closure. Acceptance: AC-064 (Section 22). Trace: Rules: BR-QAC-02; Tables: reworks; API: API-QAC-008; UI: UI-QAC-02 |
| FR-065 | M | Verify collection authority, quality and payment clearance together | The system shall verify collection authority, quality and payment clearance together. Acceptance: AC-065 (Section 22). Trace: Rules: BR-QAC-03; Tables: handovers; API: API-QAC-015; UI: UI-QAC-03, UI-QAC-05 |
| FR-066 | M | Complete collection and key return once | The system shall complete collection and key return once. Acceptance: AC-066 (Section 22). Trace: Rules: BR-QAC-03; Tables: handovers; API: API-QAC-016; UI: UI-QAC-03, UI-QAC-05 |
| FR-067 | M | Compare disputed condition with time-stamped intake evidence | The system shall compare disputed condition with time-stamped intake evidence. Acceptance: AC-067 (Section 22). Trace: Tables: incidents; API: API-QAC-021; UI: UI-QAC-04 |
| FR-068 | M | Preserve evidence while an incident is under review | The system shall preserve evidence while an incident is under review. Acceptance: AC-068 (Section 22). Trace: Tables: incidents; API: API-QAC-020; UI: UI-QAC-04 |
| FR-069 | M | Allow deferred clearance only within valid fleet authority or an independently approved financial exception | The system shall allow deferred clearance only within valid fleet authority or an independently approved financial exception. Acceptance: AC-069 (Section 22). Trace: Tables: handovers; API: API-QAC-015; UI: UI-QAC-03, UI-QAC-05 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-QAC-01 | Checks | Apply a service-specific checklist to completed work. A failed glass check blocks ready status. | Require independent final review for configured premium packages. The sole assigned detailer cannot approve that job. |
| BR-QAC-02 | Reworks | Link failed checks to corrective work without new customer charges. One missed interior area creates one no-charge correction. | Require a passing recheck before closure. A second failure leaves the correction open. |
| BR-QAC-03 | Handovers | Verify collection authority, quality and payment clearance together. An unpaid private job cannot be released without a recorded exception. | Complete collection and key return once. A duplicate confirmation emits no second key return. |

## Database tables

### `checks`
_Checks for quality and collection. Module: M08 Quality and collection. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| stage_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| template_revision | INTEGER | - | N | - | Template revision. |
| results | JSONB | - | N | - | Results. |
| reviewer_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| checked_at | TIMESTAMPTZ | IDX | N | - | Checked at. UTC instant. |

### `reworks`
_Reworks for quality and collection. Module: M08 Quality and collection. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| check_id | UUID | FK→checks; IDX | N | - | Reference to checks in this network. |
| stage_id | UUID | FK→stages; IDX | N | - | Reference to stages in this network. |
| reason | TEXT | - | N | - | Reason. |
| owner_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| opened_at | TIMESTAMPTZ | IDX | N | - | Opened at. UTC instant. |
| closed_at | TIMESTAMPTZ | IDX | Y | - | Closed at. UTC instant. |

### `handovers`
_Handovers for quality and collection. Module: M08 Quality and collection. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| collector_ref | TEXT | IDX | N | - | Collector ref. |
| verification_ref | TEXT | IDX | N | - | Verification ref. |
| key_event_id | UUID | FK→key_events; IDX | Y | - | Reference to key events in this network. |
| released_at | TIMESTAMPTZ | IDX | Y | - | Released at. UTC instant. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |
| exception_reason | TEXT | - | Y | - | Exception reason. |

### `incidents`
_Incidents for quality and collection. Module: M08 Quality and collection. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| zone | TEXT | - | N | - | Zone. |
| description | TEXT | - | N | - | Description. |
| evidence_refs | JSONB | - | N | - | Evidence refs. |
| owner_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| decision | TEXT | - | Y | - | Decision. |
| hold | BOOLEAN | - | N | - | Hold. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| reworks | M08 Quality and collection | open → closed |
| handovers | M08 Quality and collection | draft → verified → released |
| incidents | M08 Quality and collection | open → resolved |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-QAC-001 | GET | /api/v1/checks | List checks (paged, filtered, sorted, scoped). | qac.checks:V | Query: page, page_size, sort, filter, q → 200 Page[CheckListItem]; 401/403/422. |
| API-QAC-002 | GET | /api/v1/checks/{id} | Get one checks with lines and links. | qac.checks:V | → 200 CheckRead; 404. |
| API-QAC-003 | POST | /api/v1/checks/{id}/approve | Check approval limit and separation of duties before recording the decision. | qac.checks:M | ApproveRequest (source ID, version where applicable, parameters) → 200 CheckRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-004 | POST | /api/v1/checks/record | Record action on checks. | qac.checks:M | RecordRequest (source ID, version where applicable, parameters) → 200 CheckRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-005 | GET | /api/v1/checks/{id}/history | Read-only view "history" of checks. | qac.checks:V | Query parameters → 200 HistoryResponse. |
| API-QAC-006 | GET | /api/v1/reworks | List reworks (paged, filtered, sorted, scoped). | qac.reworks:V | Query: page, page_size, sort, filter, q → 200 Page[ReworkListItem]; 401/403/422. |
| API-QAC-007 | GET | /api/v1/reworks/{id} | Get one reworks with lines and links. | qac.reworks:V | → 200 ReworkRead; 404. |
| API-QAC-008 | POST | /api/v1/reworks/{id}/close | Close action on reworks. | qac.reworks:M | CloseRequest (source ID, version where applicable, parameters) → 200 ReworkRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-009 | POST | /api/v1/reworks/open | Open action on reworks. | qac.reworks:M | OpenRequest (source ID, version where applicable, parameters) → 200 ReworkRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-010 | GET | /api/v1/reworks/{id}/history | Read-only view "history" of reworks. | qac.reworks:V | Query parameters → 200 HistoryResponse. |
| API-QAC-011 | GET | /api/v1/handovers | List handovers (paged, filtered, sorted, scoped). | qac.handovers:V | Query: page, page_size, sort, filter, q → 200 Page[HandoverListItem]; 401/403/422. |
| API-QAC-012 | POST | /api/v1/handovers | Create handovers (draft for documents). | qac.handovers:C | HandoverCreate → 201 HandoverRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-QAC-013 | GET | /api/v1/handovers/{id} | Get one handovers with lines and links. | qac.handovers:V | → 200 HandoverRead; 404. |
| API-QAC-014 | PATCH | /api/v1/handovers/{id} | Update handovers (draft/editable fields only). | qac.handovers:U | HandoverUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-015 | POST | /api/v1/handovers/{id}/verify | Verify action on handovers. | qac.handovers:M | VerifyRequest (source ID, version where applicable, parameters) → 200 HandoverRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-016 | POST | /api/v1/handovers/{id}/release | Verify release gates and record the final disposition once. | qac.handovers:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 HandoverRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-017 | GET | /api/v1/handovers/{id}/history | Read-only view "history" of handovers. | qac.handovers:V | Query parameters → 200 HistoryResponse. |
| API-QAC-018 | GET | /api/v1/incidents | List incidents (paged, filtered, sorted, scoped). | qac.incidents:V | Query: page, page_size, sort, filter, q → 200 Page[IncidentListItem]; 401/403/422. |
| API-QAC-019 | GET | /api/v1/incidents/{id} | Get one incidents with lines and links. | qac.incidents:V | → 200 IncidentRead; 404. |
| API-QAC-020 | POST | /api/v1/incidents/{id}/resolve | Resolve action on incidents. | qac.incidents:M | ResolveRequest (source ID, version where applicable, parameters) → 200 IncidentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-021 | POST | /api/v1/incidents/open | Open action on incidents. | qac.incidents:M | OpenRequest (source ID, version where applicable, parameters) → 200 IncidentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-QAC-022 | GET | /api/v1/incidents/{id}/history | Read-only view "history" of incidents. | qac.incidents:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-QAC-01 | Quality and collection > Checks | /qac/checks | Apply a service-specific checklist to completed work. | List and record detail. Show job id, stage id, template revision, results, reviewer id, checked at. | Filter, Inspect, record, approve | qac.checks: API-QAC-001–005 |
| UI-QAC-02 | Quality and collection > Reworks | /qac/reworks | Link failed checks to corrective work without new customer charges. | List and record detail. Show check id, stage id, reason, owner id, opened at, closed at. | Filter, Inspect, open, close | qac.reworks: API-QAC-006–010 |
| UI-QAC-03 | Quality and collection > Handovers | /qac/handovers | Verify collection authority, quality and payment clearance together. | List and record detail. Show job id, collector ref, verification ref, key event id, released at, approved by. | Filter, Inspect, verify, release | qac.handovers: API-QAC-011–017 |
| UI-QAC-04 | Quality and collection > Incidents | /qac/incidents | Compare disputed condition with time-stamped intake evidence. | List and record detail. Show job id, zone, description, evidence refs, owner id, decision. | Filter, Inspect, open, resolve | qac.incidents: API-QAC-018–022 |
| UI-QAC-05 | Quality and collection > Collection desk | /qac/workspace | Collection desk across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | qac.checks: API-QAC-001–005; qac.handovers: API-QAC-011–017; int.key_events: API-INT-011–014 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-061 | Apply a service-specific checklist to completed work | FR-061; BR-QAC-01 | A failed glass check blocks ready status. |
| AC-062 | Require independent final review for configured premium packages | FR-062; BR-QAC-01 | The sole assigned detailer cannot approve that job. |
| AC-063 | Link failed checks to corrective work without new customer charges | FR-063; BR-QAC-02 | One missed interior area creates one no-charge correction. |
| AC-064 | Require a passing recheck before closure | FR-064; BR-QAC-02 | A second failure leaves the correction open. |
| AC-065 | Verify collection authority, quality and payment clearance together | FR-065; BR-QAC-03 | An unpaid private job cannot be released without a recorded exception. |
| AC-066 | Complete collection and key return once | FR-066; BR-QAC-03 | A duplicate confirmation emits no second key return. |
| AC-067 | Compare disputed condition with time-stamped intake evidence | FR-067 | A reported door mark links to the original zone record. |
| AC-068 | Preserve evidence while an incident is under review | FR-068 | Routine cleanup skips files on hold. |
| AC-069 | Allow deferred clearance only within valid fleet authority or an independently approved financial exception | FR-069 | A USD 27 charge under a valid USD 30 authority passes the financial check. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-061 | Apply a service-specific checklist to completed work | 1 | BR-QAC-01 | checks | API-QAC-004 | UI-QAC-01, UI-QAC-05 | AC-061 | AT-061 ; TS-029, TS-074 |
| FR-062 | Require independent final review for configured premium packages | 1 | BR-QAC-01 | checks | API-QAC-003 | UI-QAC-01, UI-QAC-05 | AC-062 | AT-062 |
| FR-063 | Link failed checks to corrective work without new customer charges | 1 | BR-QAC-02 | reworks | API-QAC-009 | UI-QAC-02 | AC-063 | AT-063 ; TS-030, TS-074 |
| FR-064 | Require a passing recheck before closure | 1 | BR-QAC-02 | reworks | API-QAC-008 | UI-QAC-02 | AC-064 | AT-064 |
| FR-065 | Verify collection authority, quality and payment clearance together | 1 | BR-QAC-03 | handovers | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-065 | AT-065 ; TS-031, TS-074, TS-081 |
| FR-066 | Complete collection and key return once | 1 | BR-QAC-03 | handovers | API-QAC-016 | UI-QAC-03, UI-QAC-05 | AC-066 | AT-066 |
| FR-067 | Compare disputed condition with time-stamped intake evidence | 1 | — | incidents | API-QAC-021 | UI-QAC-04 | AC-067 | AT-067 ; TS-032, TS-084 |
| FR-068 | Preserve evidence while an incident is under review | 1 | — | incidents | API-QAC-020 | UI-QAC-04 | AC-068 | AT-068 |
| FR-069 | Allow deferred clearance only within valid fleet authority or an independently approved financial exception | 1 | — | handovers | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-069 | AT-069 ; TS-031, TS-074, TS-081 |
