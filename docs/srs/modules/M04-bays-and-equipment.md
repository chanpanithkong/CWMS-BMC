# M04 Bays and equipment — build brief

- **Required Capabilities:** bays, allocations, equipment, outages
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-025 | M | Match bay capability and size to the vehicle and stage | The system shall match bay capability and size to the vehicle and stage. Acceptance: AC-025 (Section 22). Trace: Rules: BR-BAY-01; Tables: bays; API: API-BAY-005; UI: UI-BAY-01 |
| FR-026 | M | Flag affected reservations before blocking a bay | The system shall flag affected reservations before blocking a bay. Acceptance: AC-026 (Section 22). Trace: Rules: BR-BAY-01; Tables: bays; API: API-BAY-006; UI: UI-BAY-01 |
| FR-027 | M | Reject competing active allocations over the same blocked interval | The system shall reject competing active allocations over the same blocked interval. Acceptance: AC-027 (Section 22). Trace: Rules: BR-BAY-02; Tables: allocations; API: API-BAY-012; UI: UI-BAY-02, UI-BKG-05, UI-JOB-05 |
| FR-028 | M | Release expired holds before offering capacity | The system shall release expired holds before offering capacity. Acceptance: AC-028 (Section 22). Trace: Rules: BR-BAY-02; Tables: allocations; API: API-BAY-013; UI: UI-BAY-02, UI-BKG-05, UI-JOB-05 |
| FR-029 | M | Reserve scarce equipment for required stage intervals | The system shall reserve scarce equipment for required stage intervals. Acceptance: AC-029 (Section 22). Trace: Tables: equipment; API: API-BAY-019; UI: UI-BAY-03 |
| FR-030 | M | Remove unavailable equipment from recommendations | The system shall remove unavailable equipment from recommendations. Acceptance: AC-030 (Section 22). Trace: Tables: equipment; API: API-BAY-020; UI: UI-BAY-03 |
| FR-031 | M | Record planned and unexpected downtime against one resource | The system shall record planned and unexpected downtime against one resource. Acceptance: AC-031 (Section 22). Trace: Tables: outages; API: API-BAY-025; UI: UI-BAY-04 |
| FR-032 | M | Require a named clearance before return to service | The system shall require a named clearance before return to service. Acceptance: AC-032 (Section 22). Trace: Tables: outages; API: API-BAY-024; UI: UI-BAY-04 |
| FR-033 | M | Calculate occupied time and cleanup as separate half-open intervals | The system shall calculate occupied time and cleanup as separate half-open intervals. Acceptance: AC-033 (Section 22). Trace: Tables: allocations; API: API-BAY-012; UI: UI-BAY-02, UI-BKG-05, UI-JOB-05 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-BAY-01 | Bays | Match bay capability and size to the vehicle and stage. An interior-only bay is absent from wash choices. | Flag affected reservations before blocking a bay. Two future allocations create two review tasks. |
| BR-BAY-02 | Allocations | Reject competing active allocations over the same blocked interval. A stage ending 09:30 with ten minutes of cleanup blocks a 09:35 start. | Release expired holds before offering capacity. An expired hold cannot be converted into a confirmed slot. |

## Database tables

### `bays`
_Bays for bays and equipment. Module: M04 Bays and equipment. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| code | TEXT | - | N | - | Code. |
| capability | TEXT | - | N | - | Capability. |
| max_class | TEXT | - | N | - | Max class. |
| active | BOOLEAN | - | N | - | Active. |

### `allocations`
_Allocations for bays and equipment. Module: M04 Bays and equipment. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| bay_id | UUID | FK→bays; IDX | N | - | Reference to bays in this network. |
| booking_id | UUID | FK→bookings; IDX | Y | - | Reference to bookings in this network. |
| stage_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| hold_until | TIMESTAMPTZ | - | Y | - | Hold until. UTC instant. |
| buffer_min | INTEGER | - | N | - | Buffer min. |
| equipment_id | UUID | FK→equipment; IDX | Y | - | Reference to equipment in this network. |

### `equipment`
_Equipment for bays and equipment. Module: M04 Bays and equipment. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| asset_tag | TEXT | - | N | - | Asset tag. |
| kind | TEXT | - | N | - | Kind. |
| service_due | DATE | - | N | - | Service due. |
| available | BOOLEAN | - | N | - | Available. |

### `outages`
_Outages for bays and equipment. Module: M04 Bays and equipment. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| bay_id | UUID | FK→bays; IDX | Y | - | Reference to bays in this network. |
| equipment_id | UUID | FK→equipment; IDX | Y | - | Reference to equipment in this network. |
| start_at | TIMESTAMPTZ | IDX | N | - | Start at. UTC instant. |
| end_at | TIMESTAMPTZ | IDX | N | - | End at. UTC instant. |
| reason | TEXT | - | N | - | Reason. |
| cleared_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| allocations | M04 Bays and equipment | held → confirmed → released; held → expired; held → released |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-BAY-001 | GET | /api/v1/bays | List bays (paged, filtered, sorted, scoped). | bay.bays:V | Query: page, page_size, sort, filter, q → 200 Page[BayListItem]; 401/403/422. |
| API-BAY-002 | POST | /api/v1/bays | Create bays (draft for documents). | bay.bays:C | BayCreate → 201 BayRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BAY-003 | GET | /api/v1/bays/{id} | Get one bays with lines and links. | bay.bays:V | → 200 BayRead; 404. |
| API-BAY-004 | PATCH | /api/v1/bays/{id} | Update bays (draft/editable fields only). | bay.bays:U | BayUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-005 | POST | /api/v1/bays/{id}/activate | Activate action on bays. | bay.bays:M | ActivateRequest (source ID, version where applicable, parameters) → 200 BayRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-006 | POST | /api/v1/bays/{id}/block | Block action on bays. | bay.bays:M | BlockRequest (source ID, version where applicable, parameters) → 200 BayRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-007 | GET | /api/v1/bays/{id}/history | Read-only view "history" of bays. | bay.bays:V | Query parameters → 200 HistoryResponse. |
| API-BAY-008 | GET | /api/v1/allocations | List allocations (paged, filtered, sorted, scoped). | bay.allocations:V | Query: page, page_size, sort, filter, q → 200 Page[AllocationListItem]; 401/403/422. |
| API-BAY-009 | POST | /api/v1/allocations | Create allocations (draft for documents). | bay.allocations:C | AllocationCreate → 201 AllocationRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BAY-010 | GET | /api/v1/allocations/{id} | Get one allocations with lines and links. | bay.allocations:V | → 200 AllocationRead; 404. |
| API-BAY-011 | PATCH | /api/v1/allocations/{id} | Update allocations (draft/editable fields only). | bay.allocations:U | AllocationUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-012 | POST | /api/v1/allocations/{id}/reserve | Lock availability and return a dated claim or a conflict. | bay.allocations:M | ReserveRequest (source ID, version where applicable, parameters) → 200 AllocationRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-013 | POST | /api/v1/allocations/{id}/release | Verify release gates and record the final disposition once. | bay.allocations:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 AllocationRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-014 | GET | /api/v1/allocations/{id}/history | Read-only view "history" of allocations. | bay.allocations:V | Query parameters → 200 HistoryResponse. |
| API-BAY-015 | GET | /api/v1/equipment | List equipment (paged, filtered, sorted, scoped). | bay.equipment:V | Query: page, page_size, sort, filter, q → 200 Page[EquipmentListItem]; 401/403/422. |
| API-BAY-016 | POST | /api/v1/equipment | Create equipment (draft for documents). | bay.equipment:C | EquipmentCreate → 201 EquipmentRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BAY-017 | GET | /api/v1/equipment/{id} | Get one equipment with lines and links. | bay.equipment:V | → 200 EquipmentRead; 404. |
| API-BAY-018 | PATCH | /api/v1/equipment/{id} | Update equipment (draft/editable fields only). | bay.equipment:U | EquipmentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-019 | POST | /api/v1/equipment/{id}/assign | Assign action on equipment. | bay.equipment:M | AssignRequest (source ID, version where applicable, parameters) → 200 EquipmentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-020 | POST | /api/v1/equipment/{id}/withdraw | Withdraw action on equipment. | bay.equipment:M | WithdrawRequest (source ID, version where applicable, parameters) → 200 EquipmentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-021 | GET | /api/v1/equipment/{id}/history | Read-only view "history" of equipment. | bay.equipment:V | Query parameters → 200 HistoryResponse. |
| API-BAY-022 | GET | /api/v1/outages | List outages (paged, filtered, sorted, scoped). | bay.outages:V | Query: page, page_size, sort, filter, q → 200 Page[OutageListItem]; 401/403/422. |
| API-BAY-023 | GET | /api/v1/outages/{id} | Get one outages with lines and links. | bay.outages:V | → 200 OutageRead; 404. |
| API-BAY-024 | POST | /api/v1/outages/{id}/close | Close action on outages. | bay.outages:M | CloseRequest (source ID, version where applicable, parameters) → 200 OutageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-025 | POST | /api/v1/outages/open | Open action on outages. | bay.outages:M | OpenRequest (source ID, version where applicable, parameters) → 200 OutageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-026 | GET | /api/v1/outages/{id}/history | Read-only view "history" of outages. | bay.outages:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-BAY-01 | Bays and equipment > Bays | /bay/bays | Match bay capability and size to the vehicle and stage. | List and record detail. Show branch id, code, capability, max class, active. | Filter, Inspect, activate, block | bay.bays: API-BAY-001–007 |
| UI-BAY-02 | Bays and equipment > Allocations | /bay/allocations | Reject competing active allocations over the same blocked interval. | List and record detail. Show bay id, booking id, stage id, starts at, ends at, hold until. | Filter, Inspect, reserve, release | bay.allocations: API-BAY-008–014 |
| UI-BAY-03 | Bays and equipment > Equipment | /bay/equipment | Reserve scarce equipment for required stage intervals. | List and record detail. Show branch id, asset tag, kind, service due, available. | Filter, Inspect, assign, withdraw | bay.equipment: API-BAY-015–021 |
| UI-BAY-04 | Bays and equipment > Outages | /bay/outages | Record planned and unexpected downtime against one resource. | List and record detail. Show bay id, equipment id, start at, end at, reason, cleared by. | Filter, Inspect, open, close | bay.outages: API-BAY-022–026 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-025 | Match bay capability and size to the vehicle and stage | FR-025; BR-BAY-01 | An interior-only bay is absent from wash choices. |
| AC-026 | Flag affected reservations before blocking a bay | FR-026; BR-BAY-01 | Two future allocations create two review tasks. |
| AC-027 | Reject competing active allocations over the same blocked interval | FR-027; BR-BAY-02 | A stage ending 09:30 with ten minutes of cleanup blocks a 09:35 start. |
| AC-028 | Release expired holds before offering capacity | FR-028; BR-BAY-02 | An expired hold cannot be converted into a confirmed slot. |
| AC-029 | Reserve scarce equipment for required stage intervals | FR-029 | A single extractor cannot be assigned to two overlapping stages. |
| AC-030 | Remove unavailable equipment from recommendations | FR-030 | A withdrawn extractor blocks new dependent assignments. |
| AC-031 | Record planned and unexpected downtime against one resource | FR-031 | A closure from 11:00 to 12:00 removes 60 minutes of capacity. |
| AC-032 | Require a named clearance before return to service | FR-032 | Elapsed time alone does not clear a blocked resource. |
| AC-033 | Calculate occupied time and cleanup as separate half-open intervals | FR-033 | W1 is busy for 30 minutes and closed for cleanup for 10 minutes. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-025 | Match bay capability and size to the vehicle and stage | 1 | BR-BAY-01 | bays | API-BAY-005 | UI-BAY-01 | AC-025 | AT-025 ; TS-013, TS-062, TS-073 |
| FR-026 | Flag affected reservations before blocking a bay | 1 | BR-BAY-01 | bays | API-BAY-006 | UI-BAY-01 | AC-026 | AT-026 |
| FR-027 | Reject competing active allocations over the same blocked interval | 1 | BR-BAY-02 | allocations | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-027 | AT-027 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 |
| FR-028 | Release expired holds before offering capacity | 1 | BR-BAY-02 | allocations | API-BAY-013 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-028 | AT-028 |
| FR-029 | Reserve scarce equipment for required stage intervals | 1 | — | equipment | API-BAY-019 | UI-BAY-03 | AC-029 | AT-029 ; TS-015 |
| FR-030 | Remove unavailable equipment from recommendations | 1 | — | equipment | API-BAY-020 | UI-BAY-03 | AC-030 | AT-030 |
| FR-031 | Record planned and unexpected downtime against one resource | 1 | — | outages | API-BAY-025 | UI-BAY-04 | AC-031 | AT-031 ; TS-016, TS-071, TS-073 |
| FR-032 | Require a named clearance before return to service | 1 | — | outages | API-BAY-024 | UI-BAY-04 | AC-032 | AT-032 |
| FR-033 | Calculate occupied time and cleanup as separate half-open intervals | 1 | — | allocations | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-033 | AT-033 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 |
