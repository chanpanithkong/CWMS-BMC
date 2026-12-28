# M13 Fleet accounts — build brief

- **Required Capabilities:** accounts, fleet units, authorizations, statements
- **Depends on:** IAM and branch scope
- **Phase:** 2
- **Type:** Core
- **FRs:** 8

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-105 | M | Check available account credit before accepting deferred payment | The system shall check available account credit before accepting deferred payment. Acceptance: AC-105 (Section 22). Trace: Rules: BR-FLT-01; Tables: accounts; API: API-FLT-005; UI: UI-FLT-01 |
| FR-106 | M | Stop new credit on suspended accounts | The system shall stop new credit on suspended accounts. Acceptance: AC-106 (Section 22). Trace: Rules: BR-FLT-01; Tables: accounts; API: API-FLT-006; UI: UI-FLT-01 |
| FR-107 | M | Check vehicle enrollment against service date | The system shall check vehicle enrollment against service date. Acceptance: AC-107 (Section 22). Trace: Rules: BR-FLT-02; Tables: fleet_units; API: API-FLT-012; UI: UI-FLT-02 |
| FR-108 | M | Preserve historic cost centres | The system shall preserve historic cost centres. Acceptance: AC-108 (Section 22). Trace: Rules: BR-FLT-02; Tables: fleet_units; API: API-FLT-013; UI: UI-FLT-02 |
| FR-109 | M | Require valid fleet approval for the exact job scope | The system shall require valid fleet approval for the exact job scope. Acceptance: AC-109 (Section 22). Trace: Tables: authorizations; API: API-FLT-019; UI: UI-FLT-03 |
| FR-110 | M | Revalidate increases against the approved ceiling | The system shall revalidate increases against the approved ceiling. Acceptance: AC-110 (Section 22). Trace: Tables: authorizations; API: API-FLT-020; UI: UI-FLT-03 |
| FR-111 | M | Group eligible fleet invoices once per billing cycle | The system shall group eligible fleet invoices once per billing cycle. Acceptance: AC-111 (Section 22). Trace: Tables: statements; API: API-FLT-026; UI: UI-FLT-04, UI-GOV-05 |
| FR-112 | M | Allocate partial receipts by original invoice | The system shall allocate partial receipts by original invoice. Acceptance: AC-112 (Section 22). Trace: Tables: statements; API: API-FLT-027; UI: UI-FLT-04, UI-GOV-05 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-FLT-01 | Accounts | Check available account credit before accepting deferred payment. USD 90 open plus USD 15 exceeds a USD 100 limit. | Stop new credit on suspended accounts. Past receivables remain visible. |
| BR-FLT-02 | Fleet units | Check vehicle enrollment against service date. A removed vehicle cannot start a new fleet job. | Preserve historic cost centres. A transfer leaves last month's statement unchanged. |

## Database tables

### `accounts`
_Accounts for fleet accounts. Module: M13 Fleet accounts. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| name | TEXT | - | N | - | Name. |
| credit_limit | NUMERIC(18,4) | - | N | - | Credit limit. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| terms_days | INTEGER | - | N | - | Terms days. |
| active | BOOLEAN | - | N | - | Active. |

### `fleet_units`
_Fleet units for fleet accounts. Module: M13 Fleet accounts. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| account_id | UUID | FK→accounts; IDX | N | - | Reference to accounts in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| valid_from | DATE | - | N | - | Valid from. |
| valid_to | DATE | - | Y | - | Valid to. |
| cost_centre | TEXT | - | N | - | Cost centre. |

### `authorizations`
_Authorizations for fleet accounts. Module: M13 Fleet accounts. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| fleet_unit_id | UUID | FK→fleet_units; IDX | N | - | Reference to fleet units in this network. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| ceiling | NUMERIC(18,4) | - | N | - | Ceiling. In document currency. |
| approved_scope | JSONB | - | N | - | Approved scope. |
| reference | TEXT | - | N | - | Reference. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |

### `statements`
_Statements for fleet accounts. Module: M13 Fleet accounts. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| account_id | UUID | FK→accounts; IDX | N | - | Reference to accounts in this network. |
| period_start | DATE | - | N | - | Period start. |
| period_end | DATE | - | N | - | Period end. |
| total | NUMERIC(18,4) | - | N | - | Total. In document currency. |
| allocations | JSONB | - | N | - | Allocations. |
| settled | NUMERIC(18,4) | - | N | - | Settled. In document currency. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| statements | M13 Fleet accounts | draft → issued → partial → settled; issued → settled |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-FLT-001 | GET | /api/v1/accounts | List accounts (paged, filtered, sorted, scoped). | flt.accounts:V | Query: page, page_size, sort, filter, q → 200 Page[AccountListItem]; 401/403/422. |
| API-FLT-002 | POST | /api/v1/accounts | Create accounts (draft for documents). | flt.accounts:C | AccountCreate → 201 AccountRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-FLT-003 | GET | /api/v1/accounts/{id} | Get one accounts with lines and links. | flt.accounts:V | → 200 AccountRead; 404. |
| API-FLT-004 | PATCH | /api/v1/accounts/{id} | Update accounts (draft/editable fields only). | flt.accounts:U | AccountUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-005 | POST | /api/v1/accounts/{id}/approve | Check approval limit and separation of duties before recording the decision. | flt.accounts:M | ApproveRequest (source ID, version where applicable, parameters) → 200 AccountRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-006 | POST | /api/v1/accounts/{id}/suspend | Suspend action on accounts. | flt.accounts:M | SuspendRequest (source ID, version where applicable, parameters) → 200 AccountRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-007 | GET | /api/v1/accounts/{id}/history | Read-only view "history" of accounts. | flt.accounts:V | Query parameters → 200 HistoryResponse. |
| API-FLT-008 | GET | /api/v1/fleet-units | List fleet units (paged, filtered, sorted, scoped). | flt.fleet_units:V | Query: page, page_size, sort, filter, q → 200 Page[FleetUnitListItem]; 401/403/422. |
| API-FLT-009 | POST | /api/v1/fleet-units | Create fleet units (draft for documents). | flt.fleet_units:C | FleetUnitCreate → 201 FleetUnitRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-FLT-010 | GET | /api/v1/fleet-units/{id} | Get one fleet units with lines and links. | flt.fleet_units:V | → 200 FleetUnitRead; 404. |
| API-FLT-011 | PATCH | /api/v1/fleet-units/{id} | Update fleet units (draft/editable fields only). | flt.fleet_units:U | FleetUnitUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-012 | POST | /api/v1/fleet-units/{id}/enroll | Enroll action on fleet units. | flt.fleet_units:M | EnrollRequest (source ID, version where applicable, parameters) → 200 FleetUnitRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-013 | POST | /api/v1/fleet-units/{id}/remove | Remove action on fleet units. | flt.fleet_units:M | RemoveRequest (source ID, version where applicable, parameters) → 200 FleetUnitRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-014 | GET | /api/v1/fleet-units/{id}/history | Read-only view "history" of fleet units. | flt.fleet_units:V | Query parameters → 200 HistoryResponse. |
| API-FLT-015 | GET | /api/v1/authorizations | List authorizations (paged, filtered, sorted, scoped). | flt.authorizations:V | Query: page, page_size, sort, filter, q → 200 Page[AuthorizationListItem]; 401/403/422. |
| API-FLT-016 | POST | /api/v1/authorizations | Create authorizations (draft for documents). | flt.authorizations:C | AuthorizationCreate → 201 AuthorizationRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-FLT-017 | GET | /api/v1/authorizations/{id} | Get one authorizations with lines and links. | flt.authorizations:V | → 200 AuthorizationRead; 404. |
| API-FLT-018 | PATCH | /api/v1/authorizations/{id} | Update authorizations (draft/editable fields only). | flt.authorizations:U | AuthorizationUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-019 | POST | /api/v1/authorizations/{id}/approve | Check approval limit and separation of duties before recording the decision. | flt.authorizations:M | ApproveRequest (source ID, version where applicable, parameters) → 200 AuthorizationRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-020 | POST | /api/v1/authorizations/{id}/revoke | Revoke action on authorizations. | flt.authorizations:M | RevokeRequest (source ID, version where applicable, reason) → 200 AuthorizationRead; 409 INVALID_STATE, 422. |
| API-FLT-021 | GET | /api/v1/authorizations/{id}/history | Read-only view "history" of authorizations. | flt.authorizations:V | Query parameters → 200 HistoryResponse. |
| API-FLT-022 | GET | /api/v1/statements | List statements (paged, filtered, sorted, scoped). | flt.statements:V | Query: page, page_size, sort, filter, q → 200 Page[StatementListItem]; 401/403/422. |
| API-FLT-023 | POST | /api/v1/statements | Create statements (draft for documents). | flt.statements:C | StatementCreate → 201 StatementRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-FLT-024 | GET | /api/v1/statements/{id} | Get one statements with lines and links. | flt.statements:V | → 200 StatementRead; 404. |
| API-FLT-025 | PATCH | /api/v1/statements/{id} | Update statements (draft/editable fields only). | flt.statements:U | StatementUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-026 | POST | /api/v1/statements/{id}/issue | Issue action on statements. | flt.statements:M | IssueRequest (source ID, version where applicable, parameters) → 200 StatementRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-027 | POST | /api/v1/statements/{id}/reconcile | Compare source and committed events before applying a correction. | flt.statements:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 StatementRead; 409 INVALID_STATE, 422. |
| API-FLT-028 | GET | /api/v1/statements/{id}/history | Read-only view "history" of statements. | flt.statements:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-FLT-01 | Fleet accounts > Accounts | /flt/accounts | Check available account credit before accepting deferred payment. | List and record detail. Show name, credit limit, currency, terms days, active. | Filter, Inspect, approve, suspend | flt.accounts: API-FLT-001–007 |
| UI-FLT-02 | Fleet accounts > Fleet units | /flt/fleet-units | Check vehicle enrollment against service date. | List and record detail. Show account id, vehicle id, valid from, valid to, cost centre. | Filter, Inspect, enroll, remove | flt.fleet_units: API-FLT-008–014 |
| UI-FLT-03 | Fleet accounts > Authorizations | /flt/authorizations | Require valid fleet approval for the exact job scope. | List and record detail. Show fleet unit id, job id, ceiling, approved scope, reference, expires at. | Filter, Inspect, approve, revoke | flt.authorizations: API-FLT-015–021 |
| UI-FLT-04 | Fleet accounts > Statements | /flt/statements | Group eligible fleet invoices once per billing cycle. | List and record detail. Show account id, period start, period end, total, allocations, settled. | Filter, Inspect, issue, reconcile | flt.statements: API-FLT-022–028 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-105 | Check available account credit before accepting deferred payment | FR-105; BR-FLT-01 | USD 90 open plus USD 15 exceeds a USD 100 limit. |
| AC-106 | Stop new credit on suspended accounts | FR-106; BR-FLT-01 | Past receivables remain visible. |
| AC-107 | Check vehicle enrollment against service date | FR-107; BR-FLT-02 | A removed vehicle cannot start a new fleet job. |
| AC-108 | Preserve historic cost centres | FR-108; BR-FLT-02 | A transfer leaves last month's statement unchanged. |
| AC-109 | Require valid fleet approval for the exact job scope | FR-109 | A USD 30 authorization covers an eligible USD 27 invoice. |
| AC-110 | Revalidate increases against the approved ceiling | FR-110 | An additional USD 8 exceeds the USD 30 ceiling. |
| AC-111 | Group eligible fleet invoices once per billing cycle | FR-111 | Three USD 27 invoices produce USD 81. |
| AC-112 | Allocate partial receipts by original invoice | FR-112 | USD 60 received leaves USD 21 open. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-105 | Check available account credit before accepting deferred payment | 2 | BR-FLT-01 | accounts | API-FLT-005 | UI-FLT-01 | AC-105 | AT-105 ; TS-049, TS-082 |
| FR-106 | Stop new credit on suspended accounts | 2 | BR-FLT-01 | accounts | API-FLT-006 | UI-FLT-01 | AC-106 | AT-106 |
| FR-107 | Check vehicle enrollment against service date | 2 | BR-FLT-02 | fleet_units | API-FLT-012 | UI-FLT-02 | AC-107 | AT-107 ; TS-050 |
| FR-108 | Preserve historic cost centres | 2 | BR-FLT-02 | fleet_units | API-FLT-013 | UI-FLT-02 | AC-108 | AT-108 |
| FR-109 | Require valid fleet approval for the exact job scope | 2 | — | authorizations | API-FLT-019 | UI-FLT-03 | AC-109 | AT-109 ; TS-051, TS-082 |
| FR-110 | Revalidate increases against the approved ceiling | 2 | — | authorizations | API-FLT-020 | UI-FLT-03 | AC-110 | AT-110 |
| FR-111 | Group eligible fleet invoices once per billing cycle | 2 | — | statements | API-FLT-026 | UI-FLT-04, UI-GOV-05 | AC-111 | AT-111 ; TS-052 |
| FR-112 | Allocate partial receipts by original invoice | 2 | — | statements | API-FLT-027 | UI-FLT-04, UI-GOV-05 | AC-112 | AT-112 |
