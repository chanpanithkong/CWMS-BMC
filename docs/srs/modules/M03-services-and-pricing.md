# M03 Services and pricing — build brief

- **Required Capabilities:** services, packages, rates, promotions
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 8

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-017 | M | Version each service with duration and required bay type | The system shall version each service with duration and required bay type. Acceptance: AC-017 (Section 22). Trace: Rules: BR-CAT-01; Tables: services; API: API-CAT-005; UI: UI-CAT-01 |
| FR-018 | M | Prevent new bookings of retired services | The system shall prevent new bookings of retired services. Acceptance: AC-018 (Section 22). Trace: Rules: BR-CAT-01; Tables: services; API: API-CAT-006; UI: UI-CAT-01 |
| FR-019 | M | Store ordered component stages for each package revision | The system shall store ordered component stages for each package revision. Acceptance: AC-019 (Section 22). Trace: Rules: BR-CAT-02; Tables: packages; API: API-CAT-012; UI: UI-CAT-02 |
| FR-020 | M | Prevent charging included components twice | The system shall prevent charging included components twice. Acceptance: AC-020 (Section 22). Trace: Rules: BR-CAT-02; Tables: packages; API: API-CAT-013; UI: UI-CAT-02 |
| FR-021 | M | Resolve exactly one effective rate for vehicle class and branch | The system shall resolve exactly one effective rate for vehicle class and branch. Acceptance: AC-021 (Section 22). Trace: Rules: BR-CAT-03; Tables: rates; API: API-CAT-019; UI: UI-CAT-03 |
| FR-022 | M | Reject overlapping rates for one price key | The system shall reject overlapping rates for one price key. Acceptance: AC-022 (Section 22). Trace: Rules: BR-CAT-03; Tables: rates; API: API-CAT-020; UI: UI-CAT-03 |
| FR-023 | M | Restrict discounts to eligible approved lines | The system shall restrict discounts to eligible approved lines. Acceptance: AC-023 (Section 22). Trace: Rules: BR-CAT-04; Tables: promotions; API: API-CAT-026; UI: UI-CAT-04 |
| FR-024 | M | Block incompatible simultaneous offers | The system shall block incompatible simultaneous offers. Acceptance: AC-024 (Section 22). Trace: Rules: BR-CAT-04; Tables: promotions; API: API-CAT-027; UI: UI-CAT-04 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-CAT-01 | Services | Version each service with duration and required bay type. A new duration leaves existing bookings unchanged. | Prevent new bookings of retired services. An existing signed order retains its original service. |
| BR-CAT-02 | Packages | Store ordered component stages for each package revision. A wash and interior package creates two distinct stages. | Prevent charging included components twice. Included vacuuming creates no additional invoice line. |
| BR-CAT-03 | Rates | Resolve exactly one effective rate for vehicle class and branch. PP01 selects USD 18 for the sample SUV package. | Reject overlapping rates for one price key. Two active prices for the same scope fail validation. |
| BR-CAT-04 | Promotions | Restrict discounts to eligible approved lines. Ten percent of USD 30 yields USD 3. | Block incompatible simultaneous offers. Two nonstackable offers cannot both reduce one line. |

## Database tables

### `services`
_Services for services and pricing. Module: M03 Services and pricing. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| name_en | TEXT | - | N | - | Name en. |
| name_km | TEXT | - | N | - | Name km. |
| category | TEXT | - | N | - | Category. |
| duration_min | INTEGER | - | N | - | Duration min. |
| bay_type | TEXT | - | N | - | Bay type. |
| revision | INTEGER | - | N | - | Revision. |

### `packages`
_Packages for services and pricing. Module: M03 Services and pricing. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| title | TEXT | - | N | - | Title. |
| revision | INTEGER | - | N | - | Revision. |
| contents | JSONB | - | N | - | Contents. |
| valid_from | TIMESTAMPTZ | - | N | - | Valid from. UTC instant. |
| valid_to | TIMESTAMPTZ | - | Y | - | Valid to. UTC instant. |

### `rates`
_Rates for services and pricing. Module: M03 Services and pricing. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| service_id | UUID | FK→services; IDX | Y | - | Reference to services in this network. |
| package_id | UUID | FK→packages; IDX | Y | - | Reference to packages in this network. |
| class_code | TEXT | IDX | N | - | Class code. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| price | NUMERIC(18,4) | - | N | - | Price. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| tax_rate | NUMERIC(18,8) | - | N | - | Tax rate. Store exact rate at event time. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | Y | - | Ends at. UTC instant. |

### `promotions`
_Promotions for services and pricing. Module: M03 Services and pricing. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| eligible | JSONB | - | N | - | Eligible. |
| percent | NUMERIC(18,8) | - | N | - | Percent. Store exact rate at event time. |
| maximum | NUMERIC(18,4) | - | N | - | Maximum. In document currency. |
| stackable | BOOLEAN | - | N | - | Stackable. |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-CAT-001 | GET | /api/v1/services | List services (paged, filtered, sorted, scoped). | cat.services:V | Query: page, page_size, sort, filter, q → 200 Page[ServiceListItem]; 401/403/422. |
| API-CAT-002 | POST | /api/v1/services | Create services (draft for documents). | cat.services:C | ServiceCreate → 201 ServiceRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-CAT-003 | GET | /api/v1/services/{id} | Get one services with lines and links. | cat.services:V | → 200 ServiceRead; 404. |
| API-CAT-004 | PATCH | /api/v1/services/{id} | Update services (draft/editable fields only). | cat.services:U | ServiceUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-005 | POST | /api/v1/services/{id}/publish | Publish action on services. | cat.services:M | PublishRequest (source ID, version where applicable, parameters) → 200 ServiceRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-006 | POST | /api/v1/services/{id}/retire | Retire action on services. | cat.services:M | RetireRequest (source ID, version where applicable, parameters) → 200 ServiceRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-007 | GET | /api/v1/services/{id}/history | Read-only view "history" of services. | cat.services:V | Query parameters → 200 HistoryResponse. |
| API-CAT-008 | GET | /api/v1/packages | List packages (paged, filtered, sorted, scoped). | cat.packages:V | Query: page, page_size, sort, filter, q → 200 Page[PackageListItem]; 401/403/422. |
| API-CAT-009 | POST | /api/v1/packages | Create packages (draft for documents). | cat.packages:C | PackageCreate → 201 PackageRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-CAT-010 | GET | /api/v1/packages/{id} | Get one packages with lines and links. | cat.packages:V | → 200 PackageRead; 404. |
| API-CAT-011 | PATCH | /api/v1/packages/{id} | Update packages (draft/editable fields only). | cat.packages:U | PackageUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-012 | POST | /api/v1/packages/{id}/publish | Publish action on packages. | cat.packages:M | PublishRequest (source ID, version where applicable, parameters) → 200 PackageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-013 | POST | /api/v1/packages/{id}/retire | Retire action on packages. | cat.packages:M | RetireRequest (source ID, version where applicable, parameters) → 200 PackageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-014 | GET | /api/v1/packages/{id}/history | Read-only view "history" of packages. | cat.packages:V | Query parameters → 200 HistoryResponse. |
| API-CAT-015 | GET | /api/v1/rates | List rates (paged, filtered, sorted, scoped). | cat.rates:V | Query: page, page_size, sort, filter, q → 200 Page[RateListItem]; 401/403/422. |
| API-CAT-016 | POST | /api/v1/rates | Create rates (draft for documents). | cat.rates:C | RateCreate → 201 RateRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-CAT-017 | GET | /api/v1/rates/{id} | Get one rates with lines and links. | cat.rates:V | → 200 RateRead; 404. |
| API-CAT-018 | PATCH | /api/v1/rates/{id} | Update rates (draft/editable fields only). | cat.rates:U | RateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-019 | POST | /api/v1/rates/{id}/publish | Publish action on rates. | cat.rates:M | PublishRequest (source ID, version where applicable, parameters) → 200 RateRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-020 | POST | /api/v1/rates/{id}/expire | Expire action on rates. | cat.rates:M | ExpireRequest (source ID, version where applicable, parameters) → 200 RateRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-021 | GET | /api/v1/rates/{id}/history | Read-only view "history" of rates. | cat.rates:V | Query parameters → 200 HistoryResponse. |
| API-CAT-022 | GET | /api/v1/promotions | List promotions (paged, filtered, sorted, scoped). | cat.promotions:V | Query: page, page_size, sort, filter, q → 200 Page[PromotionListItem]; 401/403/422. |
| API-CAT-023 | POST | /api/v1/promotions | Create promotions (draft for documents). | cat.promotions:C | PromotionCreate → 201 PromotionRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-CAT-024 | GET | /api/v1/promotions/{id} | Get one promotions with lines and links. | cat.promotions:V | → 200 PromotionRead; 404. |
| API-CAT-025 | PATCH | /api/v1/promotions/{id} | Update promotions (draft/editable fields only). | cat.promotions:U | PromotionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-026 | POST | /api/v1/promotions/{id}/activate | Activate action on promotions. | cat.promotions:M | ActivateRequest (source ID, version where applicable, parameters) → 200 PromotionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-027 | POST | /api/v1/promotions/{id}/suspend | Suspend action on promotions. | cat.promotions:M | SuspendRequest (source ID, version where applicable, parameters) → 200 PromotionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-028 | GET | /api/v1/promotions/{id}/history | Read-only view "history" of promotions. | cat.promotions:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-CAT-01 | Services and pricing > Services | /cat/services | Version each service with duration and required bay type. | List and record detail. Show code, name en, name km, category, duration min, bay type. | Filter, Inspect, publish, retire | cat.services: API-CAT-001–007 |
| UI-CAT-02 | Services and pricing > Packages | /cat/packages | Store ordered component stages for each package revision. | List and record detail. Show code, title, revision, contents, valid from, valid to. | Filter, Inspect, publish, retire | cat.packages: API-CAT-008–014 |
| UI-CAT-03 | Services and pricing > Rates | /cat/rates | Resolve exactly one effective rate for vehicle class and branch. | List and record detail. Show service id, package id, class code, branch id, price, currency. | Filter, Inspect, publish, expire | cat.rates: API-CAT-015–021 |
| UI-CAT-04 | Services and pricing > Promotions | /cat/promotions | Restrict discounts to eligible approved lines. | List and record detail. Show code, starts at, ends at, eligible, percent, maximum. | Filter, Inspect, activate, suspend | cat.promotions: API-CAT-022–028 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-017 | Version each service with duration and required bay type | FR-017; BR-CAT-01 | A new duration leaves existing bookings unchanged. |
| AC-018 | Prevent new bookings of retired services | FR-018; BR-CAT-01 | An existing signed order retains its original service. |
| AC-019 | Store ordered component stages for each package revision | FR-019; BR-CAT-02 | A wash and interior package creates two distinct stages. |
| AC-020 | Prevent charging included components twice | FR-020; BR-CAT-02 | Included vacuuming creates no additional invoice line. |
| AC-021 | Resolve exactly one effective rate for vehicle class and branch | FR-021; BR-CAT-03 | PP01 selects USD 18 for the sample SUV package. |
| AC-022 | Reject overlapping rates for one price key | FR-022; BR-CAT-03 | Two active prices for the same scope fail validation. |
| AC-023 | Restrict discounts to eligible approved lines | FR-023; BR-CAT-04 | Ten percent of USD 30 yields USD 3. |
| AC-024 | Block incompatible simultaneous offers | FR-024; BR-CAT-04 | Two nonstackable offers cannot both reduce one line. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-017 | Version each service with duration and required bay type | 1 | BR-CAT-01 | services | API-CAT-005 | UI-CAT-01 | AC-017 | AT-017 ; TS-009 |
| FR-018 | Prevent new bookings of retired services | 1 | BR-CAT-01 | services | API-CAT-006 | UI-CAT-01 | AC-018 | AT-018 |
| FR-019 | Store ordered component stages for each package revision | 1 | BR-CAT-02 | packages | API-CAT-012 | UI-CAT-02 | AC-019 | AT-019 ; TS-010 |
| FR-020 | Prevent charging included components twice | 1 | BR-CAT-02 | packages | API-CAT-013 | UI-CAT-02 | AC-020 | AT-020 |
| FR-021 | Resolve exactly one effective rate for vehicle class and branch | 1 | BR-CAT-03 | rates | API-CAT-019 | UI-CAT-03 | AC-021 | AT-021 ; TS-011 |
| FR-022 | Reject overlapping rates for one price key | 1 | BR-CAT-03 | rates | API-CAT-020 | UI-CAT-03 | AC-022 | AT-022 |
| FR-023 | Restrict discounts to eligible approved lines | 1 | BR-CAT-04 | promotions | API-CAT-026 | UI-CAT-04 | AC-023 | AT-023 ; TS-012 |
| FR-024 | Block incompatible simultaneous offers | 1 | BR-CAT-04 | promotions | API-CAT-027 | UI-CAT-04 | AC-024 | AT-024 |
