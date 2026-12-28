# M02 Customers and vehicles — build brief

- **Required Capabilities:** customers, vehicles, custodians, consents
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 8

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-009 | M | Support a walk-in without a phone number | The system shall support a walk-in without a phone number. Acceptance: AC-009 (Section 22). Trace: Rules: BR-CRM-01; Tables: customers; API: API-CRM-004; UI: UI-CRM-01 |
| FR-010 | M | Require review before merging similar profiles | The system shall require review before merging similar profiles. Acceptance: AC-010 (Section 22). Trace: Rules: BR-CRM-01; Tables: customers; API: API-CRM-003; UI: UI-CRM-01 |
| FR-011 | M | Match normalized plates within the issuing region | The system shall match normalized plates within the issuing region. Acceptance: AC-011 (Section 22). Trace: Rules: BR-CRM-02; Tables: vehicles; API: API-CRM-009; UI: UI-CRM-02 |
| FR-012 | M | Allow temporary identification with visible distinguishing details | The system shall allow temporary identification with visible distinguishing details. Acceptance: AC-012 (Section 22). Trace: Rules: BR-CRM-02; Tables: vehicles; API: API-CRM-008; UI: UI-CRM-02 |
| FR-013 | M | Separate registered contact from authorized collector | The system shall separate registered contact from authorized collector. Acceptance: AC-013 (Section 22). Trace: Tables: custodians; API: API-CRM-015; UI: UI-CRM-03 |
| FR-014 | M | Recheck authority at collection | The system shall recheck authority at collection. Acceptance: AC-014 (Section 22). Trace: Tables: custodians; API: API-CRM-016; UI: UI-CRM-03 |
| FR-015 | M | Separate service photography from promotional use | The system shall separate service photography from promotional use. Acceptance: AC-015 (Section 22). Trace: Tables: consents; API: API-CRM-021; UI: UI-CRM-04 |
| FR-016 | M | Honor withdrawal before queued marketing dispatch | The system shall honor withdrawal before queued marketing dispatch. Acceptance: AC-016 (Section 22). Trace: Tables: consents; API: API-CRM-020; UI: UI-CRM-04 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-CRM-01 | Customers | Support a walk-in without a phone number. A guest can receive a printed collection ticket. | Require review before merging similar profiles. A shared household number keeps two customers distinct. |
| BR-CRM-02 | Vehicles | Match normalized plates within the issuing region. Two regions may have the same plate string. | Allow temporary identification with visible distinguishing details. An unplated vehicle gets a visit reference and requires manual verification. |

## Database tables

### `customers`
_Customers for customers and vehicles. Module: M02 Customers and vehicles. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| name | TEXT | - | N | - | Name. |
| phone | TEXT | - | Y | - | Phone. |
| preferred_language | TEXT | - | N | - | Preferred language. |
| contact_token | TEXT | - | Y | - | Contact token. |

### `vehicles`
_Vehicles for customers and vehicles. Module: M02 Customers and vehicles. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| registration_region | TEXT | - | Y | - | Registration region. |
| plate | TEXT | - | Y | - | Plate. |
| normalized_plate | TEXT | - | Y | - | Normalized plate. |
| make | TEXT | - | N | - | Make. |
| colour | TEXT | - | N | - | Colour. |
| class_code | TEXT | IDX | N | - | Class code. |
| temporary_ref | TEXT | IDX | Y | - | Temporary ref. |
| model | TEXT | - | Y | - | Model. |

### `custodians`
_Custodians for customers and vehicles. Module: M02 Customers and vehicles. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| authority | TEXT | - | N | - | Authority. |
| valid_until | TIMESTAMPTZ | - | Y | - | Valid until. UTC instant. |
| proof_ref | TEXT | IDX | Y | - | Proof ref. |

### `consents`
_Consents for customers and vehicles. Module: M02 Customers and vehicles. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| purpose | TEXT | - | N | - | Purpose. |
| channel | TEXT | - | N | - | Channel. |
| decision | TEXT | - | N | - | Decision. |
| at_time | TIMESTAMPTZ | - | N | - | At time. UTC instant. |
| evidence_ref | TEXT | IDX | Y | - | Evidence ref. |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-CRM-001 | GET | /api/v1/customers | List customers (paged, filtered, sorted, scoped). | crm.customers:V | Query: page, page_size, sort, filter, q → 200 Page[CustomerListItem]; 401/403/422. |
| API-CRM-002 | GET | /api/v1/customers/{id} | Get one customers with lines and links. | crm.customers:V | → 200 CustomerRead; 404. |
| API-CRM-003 | POST | /api/v1/customers/{id}/merge | Merge action on customers. | crm.customers:M | MergeRequest (source ID, version where applicable, parameters) → 200 CustomerRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-004 | POST | /api/v1/customers/register | Register action on customers. | crm.customers:M | RegisterRequest (source ID, version where applicable, parameters) → 200 CustomerRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-005 | GET | /api/v1/customers/{id}/history | Read-only view "history" of customers. | crm.customers:V | Query parameters → 200 HistoryResponse. |
| API-CRM-006 | GET | /api/v1/vehicles | List vehicles (paged, filtered, sorted, scoped). | crm.vehicles:V | Query: page, page_size, sort, filter, q → 200 Page[VehicleListItem]; 401/403/422. |
| API-CRM-007 | GET | /api/v1/vehicles/{id} | Get one vehicles with lines and links. | crm.vehicles:V | → 200 VehicleRead; 404. |
| API-CRM-008 | POST | /api/v1/vehicles/{id}/verify | Verify action on vehicles. | crm.vehicles:M | VerifyRequest (source ID, version where applicable, parameters) → 200 VehicleRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-009 | POST | /api/v1/vehicles/register | Register action on vehicles. | crm.vehicles:M | RegisterRequest (source ID, version where applicable, parameters) → 200 VehicleRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-010 | GET | /api/v1/vehicles/{id}/history | Read-only view "history" of vehicles. | crm.vehicles:V | Query parameters → 200 HistoryResponse. |
| API-CRM-011 | GET | /api/v1/custodians | List custodians (paged, filtered, sorted, scoped). | crm.custodians:V | Query: page, page_size, sort, filter, q → 200 Page[CustodianListItem]; 401/403/422. |
| API-CRM-012 | POST | /api/v1/custodians | Create custodians (draft for documents). | crm.custodians:C | CustodianCreate → 201 CustodianRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-CRM-013 | GET | /api/v1/custodians/{id} | Get one custodians with lines and links. | crm.custodians:V | → 200 CustodianRead; 404. |
| API-CRM-014 | PATCH | /api/v1/custodians/{id} | Update custodians (draft/editable fields only). | crm.custodians:U | CustodianUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-015 | POST | /api/v1/custodians/{id}/assign | Assign action on custodians. | crm.custodians:M | AssignRequest (source ID, version where applicable, parameters) → 200 CustodianRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-016 | POST | /api/v1/custodians/{id}/revoke | Revoke action on custodians. | crm.custodians:M | RevokeRequest (source ID, version where applicable, reason) → 200 CustodianRead; 409 INVALID_STATE, 422. |
| API-CRM-017 | GET | /api/v1/custodians/{id}/history | Read-only view "history" of custodians. | crm.custodians:V | Query parameters → 200 HistoryResponse. |
| API-CRM-018 | GET | /api/v1/consents | List consents (paged, filtered, sorted, scoped). | crm.consents:V | Query: page, page_size, sort, filter, q → 200 Page[ConsentListItem]; 401/403/422. |
| API-CRM-019 | GET | /api/v1/consents/{id} | Get one consents with lines and links. | crm.consents:V | → 200 ConsentRead; 404. |
| API-CRM-020 | POST | /api/v1/consents/{id}/withdraw | Withdraw action on consents. | crm.consents:M | WithdrawRequest (source ID, version where applicable, parameters) → 200 ConsentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-021 | POST | /api/v1/consents/record | Record action on consents. | crm.consents:M | RecordRequest (source ID, version where applicable, parameters) → 200 ConsentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-022 | GET | /api/v1/consents/{id}/history | Read-only view "history" of consents. | crm.consents:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-CRM-01 | Customers and vehicles > Customers | /crm/customers | Support a walk-in without a phone number. | List and record detail. Show name, phone, preferred language, contact token. | Filter, Inspect, register, merge | crm.customers: API-CRM-001–005 |
| UI-CRM-02 | Customers and vehicles > Vehicles | /crm/vehicles | Match normalized plates within the issuing region. | List and record detail. Show registration region, plate, normalized plate, make, colour, class code. | Filter, Inspect, register, verify | crm.vehicles: API-CRM-006–010 |
| UI-CRM-03 | Customers and vehicles > Custodians | /crm/custodians | Separate registered contact from authorized collector. | List and record detail. Show vehicle id, customer id, authority, valid until, proof ref. | Filter, Inspect, assign, revoke | crm.custodians: API-CRM-011–017 |
| UI-CRM-04 | Customers and vehicles > Consents | /crm/consents | Separate service photography from promotional use. | List and record detail. Show customer id, purpose, channel, decision, at time, evidence ref. | Filter, Inspect, record, withdraw | crm.consents: API-CRM-018–022 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-009 | Support a walk-in without a phone number | FR-009; BR-CRM-01 | A guest can receive a printed collection ticket. |
| AC-010 | Require review before merging similar profiles | FR-010; BR-CRM-01 | A shared household number keeps two customers distinct. |
| AC-011 | Match normalized plates within the issuing region | FR-011; BR-CRM-02 | Two regions may have the same plate string. |
| AC-012 | Allow temporary identification with visible distinguishing details | FR-012; BR-CRM-02 | An unplated vehicle gets a visit reference and requires manual verification. |
| AC-013 | Separate registered contact from authorized collector | FR-013 | One vehicle can have two active contacts with different rights. |
| AC-014 | Recheck authority at collection | FR-014 | A revoked contact cannot collect using an old message. |
| AC-015 | Separate service photography from promotional use | FR-015 | Intake consent alone never permits advertising. |
| AC-016 | Honor withdrawal before queued marketing dispatch | FR-016 | A queued promotion is suppressed after withdrawal. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-009 | Support a walk-in without a phone number | 1 | BR-CRM-01 | customers | API-CRM-004 | UI-CRM-01 | AC-009 | AT-009 ; TS-005 |
| FR-010 | Require review before merging similar profiles | 1 | BR-CRM-01 | customers | API-CRM-003 | UI-CRM-01 | AC-010 | AT-010 |
| FR-011 | Match normalized plates within the issuing region | 1 | BR-CRM-02 | vehicles | API-CRM-009 | UI-CRM-02 | AC-011 | AT-011 ; TS-006, TS-066 |
| FR-012 | Allow temporary identification with visible distinguishing details | 1 | BR-CRM-02 | vehicles | API-CRM-008 | UI-CRM-02 | AC-012 | AT-012 |
| FR-013 | Separate registered contact from authorized collector | 1 | — | custodians | API-CRM-015 | UI-CRM-03 | AC-013 | AT-013 ; TS-007, TS-081 |
| FR-014 | Recheck authority at collection | 1 | — | custodians | API-CRM-016 | UI-CRM-03 | AC-014 | AT-014 |
| FR-015 | Separate service photography from promotional use | 1 | — | consents | API-CRM-021 | UI-CRM-04 | AC-015 | AT-015 ; TS-008, TS-067 |
| FR-016 | Honor withdrawal before queued marketing dispatch | 1 | — | consents | API-CRM-020 | UI-CRM-04 | AC-016 | AT-016 |
