# M09 Consumables and purchasing — build brief

- **Required Capabilities:** products, receipts, standards, movements
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-070 | M | Convert purchases to one inventory base unit | The system shall convert purchases to one inventory base unit. Acceptance: AC-070 (Section 22). Trace: Rules: BR-INV-01; Tables: products; API: API-INV-005; UI: UI-INV-01 |
| FR-071 | M | Flag availability at or below reorder level | The system shall flag availability at or below reorder level. Acceptance: AC-071 (Section 22). Trace: Rules: BR-INV-01; Tables: products; API: API-INV-006; UI: UI-INV-01 |
| FR-072 | M | Reject duplicate supplier deliveries for the same product line | The system shall reject duplicate supplier deliveries for the same product line. Acceptance: AC-072 (Section 22). Trace: Rules: BR-INV-02; Tables: receipts; API: API-INV-012; UI: UI-INV-02 |
| FR-073 | M | Reverse only supported unconsumed quantities | The system shall reverse only supported unconsumed quantities. Acceptance: AC-073 (Section 22). Trace: Rules: BR-INV-02; Tables: receipts; API: API-INV-013; UI: UI-INV-02 |
| FR-074 | M | Version expected material usage by service and class | The system shall version expected material usage by service and class. Acceptance: AC-074 (Section 22). Trace: Tables: standards; API: API-INV-019; UI: UI-INV-03 |
| FR-075 | M | Keep estimates separate from actual consumption | The system shall keep estimates separate from actual consumption. Acceptance: AC-075 (Section 22). Trace: Tables: standards; API: API-INV-020; UI: UI-INV-03 |
| FR-076 | M | Post actual material use once against the stage | The system shall post actual material use once against the stage. Acceptance: AC-076 (Section 22). Trace: Rules: BR-INV-04; Tables: movements; API: API-INV-025; UI: UI-INV-04 |
| FR-077 | M | Include rework materials in actual costs | The system shall include rework materials in actual costs. Acceptance: AC-077 (Section 22). Trace: Rules: BR-INV-04; Tables: movements; API: API-INV-024; UI: UI-INV-04 |
| FR-078 | M | Report actual material variance against the captured service standard | The system shall report actual material variance against the captured service standard. Acceptance: AC-078 (Section 22). Trace: Tables: movements; API: API-INV-025; UI: UI-INV-04 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-INV-01 | Products | Convert purchases to one inventory base unit. Two 1,000 mL packs yield 2,000 mL. | Flag availability at or below reorder level. An available 200 mL triggers a 200 mL threshold. |
| BR-INV-02 | Receipts | Reject duplicate supplier deliveries for the same product line. Reposting delivery D17 leaves quantity unchanged. | Reverse only supported unconsumed quantities. A full receipt reversal after partial use requires review. |
| BR-INV-04 | Movements | Post actual material use once against the stage. A 120 mL issue from 2,000 leaves 1,880 mL. | Include rework materials in actual costs. A further 20 mL leaves 1,860 mL. |

## Database tables

### `products`
_Products for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| sku | TEXT | - | N | - | Sku. |
| label | TEXT | - | N | - | Label. |
| base_unit | TEXT | - | N | - | Base unit. |
| pack_qty | NUMERIC(18,6) | - | N | - | Pack qty. Record source precision and unit. |
| reorder_at | NUMERIC(18,6) | IDX | N | - | Reorder at. Record source precision and unit. |
| standard_cost | NUMERIC(18,6) | - | N | - | Standard cost. Historical cost basis. |
| currency | TEXT | - | N | - | Currency. |
| category | TEXT | - | N | - | Category. |

### `receipts`
_Receipts for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| product_id | UUID | FK→products; IDX | N | - | Reference to products in this network. |
| supplier_ref | TEXT | IDX | N | - | Supplier ref. |
| delivery_ref | TEXT | IDX | N | - | Delivery ref. |
| pack_count | NUMERIC(18,6) | - | N | - | Pack count. Record source precision and unit. |
| batch | TEXT | - | N | - | Batch. |
| unit_cost | NUMERIC(18,6) | - | N | - | Unit cost. Historical cost basis. |
| currency | TEXT | - | N | - | Currency. |
| line_ref | TEXT | IDX | N | - | Line ref. |

### `standards`
_Standards for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| product_id | UUID | FK→products; IDX | N | - | Reference to products in this network. |
| service_id | UUID | FK→services; IDX | N | - | Reference to services in this network. |
| class_code | TEXT | IDX | N | - | Class code. |
| expected | NUMERIC(18,6) | - | N | - | Expected. Record source precision and unit. |
| revision | INTEGER | - | N | - | Revision. |

### `movements`
_Movements for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: ledger._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| product_id | UUID | FK→products; IDX | N | - | Reference to products in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| receipt_id | UUID | FK→receipts; IDX | Y | - | Reference to receipts in this network. |
| stage_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| delta | NUMERIC(18,6) | - | N | - | Delta. Record source precision and unit. |
| cost | NUMERIC(18,6) | - | N | - | Cost. Historical cost basis. |
| reason | TEXT | - | N | - | Reason. |
| reversed_id | UUID | FK→movements; IDX | Y | - | Reference to movements in this network. |
| event_at | TIMESTAMPTZ | IDX | N | - | Event at. UTC instant. |
| operation_key | TEXT | - | N | - | Operation key. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| receipts | M09 Consumables and purchasing | draft → posted → reversed |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-INV-001 | GET | /api/v1/products | List products (paged, filtered, sorted, scoped). | inv.products:V | Query: page, page_size, sort, filter, q → 200 Page[ProductListItem]; 401/403/422. |
| API-INV-002 | POST | /api/v1/products | Create products (draft for documents). | inv.products:C | ProductCreate → 201 ProductRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-INV-003 | GET | /api/v1/products/{id} | Get one products with lines and links. | inv.products:V | → 200 ProductRead; 404. |
| API-INV-004 | PATCH | /api/v1/products/{id} | Update products (draft/editable fields only). | inv.products:U | ProductUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-INV-005 | POST | /api/v1/products/{id}/activate | Activate action on products. | inv.products:M | ActivateRequest (source ID, version where applicable, parameters) → 200 ProductRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-006 | POST | /api/v1/products/{id}/retire | Retire action on products. | inv.products:M | RetireRequest (source ID, version where applicable, parameters) → 200 ProductRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-007 | GET | /api/v1/products/{id}/history | Read-only view "history" of products. | inv.products:V | Query parameters → 200 HistoryResponse. |
| API-INV-008 | GET | /api/v1/receipts | List receipts (paged, filtered, sorted, scoped). | inv.receipts:V | Query: page, page_size, sort, filter, q → 200 Page[ReceiptListItem]; 401/403/422. |
| API-INV-009 | POST | /api/v1/receipts | Create receipts (draft for documents). | inv.receipts:C | ReceiptCreate → 201 ReceiptRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-INV-010 | GET | /api/v1/receipts/{id} | Get one receipts with lines and links. | inv.receipts:V | → 200 ReceiptRead; 404. |
| API-INV-011 | PATCH | /api/v1/receipts/{id} | Update receipts (draft/editable fields only). | inv.receipts:U | ReceiptUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-INV-012 | POST | /api/v1/receipts/{id}/post | Validate source version, commit once and return the durable posting reference. | inv.receipts:M | PostRequest (source ID, version where applicable, parameters) → 200 ReceiptRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-INV-013 | POST | /api/v1/receipts/{id}/reverse | Append a compensating event with the original reference and reason. | inv.receipts:M | ReverseRequest (source ID, version where applicable, reason) → 200 ReceiptRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-014 | GET | /api/v1/receipts/{id}/history | Read-only view "history" of receipts. | inv.receipts:V | Query parameters → 200 HistoryResponse. |
| API-INV-015 | GET | /api/v1/standards | List standards (paged, filtered, sorted, scoped). | inv.standards:V | Query: page, page_size, sort, filter, q → 200 Page[StandardListItem]; 401/403/422. |
| API-INV-016 | POST | /api/v1/standards | Create standards (draft for documents). | inv.standards:C | StandardCreate → 201 StandardRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-INV-017 | GET | /api/v1/standards/{id} | Get one standards with lines and links. | inv.standards:V | → 200 StandardRead; 404. |
| API-INV-018 | PATCH | /api/v1/standards/{id} | Update standards (draft/editable fields only). | inv.standards:U | StandardUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-INV-019 | POST | /api/v1/standards/{id}/publish | Publish action on standards. | inv.standards:M | PublishRequest (source ID, version where applicable, parameters) → 200 StandardRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-020 | POST | /api/v1/standards/{id}/retire | Retire action on standards. | inv.standards:M | RetireRequest (source ID, version where applicable, parameters) → 200 StandardRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-021 | GET | /api/v1/standards/{id}/history | Read-only view "history" of standards. | inv.standards:V | Query parameters → 200 HistoryResponse. |
| API-INV-022 | GET | /api/v1/movements | List movements (paged, filtered, sorted, scoped). | inv.movements:V | Query: page, page_size, sort, filter, q → 200 Page[MovementListItem]; 401/403/422. |
| API-INV-023 | GET | /api/v1/movements/{id} | Get one movements with lines and links. | inv.movements:V | → 200 MovementRead; 404. |
| API-INV-024 | POST | /api/v1/movements/{id}/reverse | Append a compensating event with the original reference and reason. | inv.movements:M | ReverseRequest (source ID, version where applicable, reason) → 200 MovementRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-025 | POST | /api/v1/movements/record | Record action on movements. | inv.movements:M | RecordRequest (source ID, version where applicable, parameters) → 200 MovementRead; 409 INVALID_STATE, 422. Idempotency-Key. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-INV-01 | Consumables and purchasing > Products | /inv/products | Convert purchases to one inventory base unit. | List and record detail. Show sku, label, base unit, pack qty, reorder at, standard cost. | Filter, Inspect, activate, retire | inv.products: API-INV-001–007 |
| UI-INV-02 | Consumables and purchasing > Receipts | /inv/receipts | Reject duplicate supplier deliveries for the same product line. | List and record detail. Show branch id, product id, supplier ref, delivery ref, pack count, batch. | Filter, Inspect, post, reverse | inv.receipts: API-INV-008–014 |
| UI-INV-03 | Consumables and purchasing > Standards | /inv/standards | Version expected material usage by service and class. | List and record detail. Show product id, service id, class code, expected, revision. | Filter, Inspect, publish, retire | inv.standards: API-INV-015–021 |
| UI-INV-04 | Consumables and purchasing > Movements | /inv/movements | Post actual material use once against the stage. | List and record detail. Show product id, branch id, receipt id, stage id, delta, cost. | Filter, Inspect, record, reverse | inv.movements: API-INV-022–025 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-070 | Convert purchases to one inventory base unit | FR-070; BR-INV-01 | Two 1,000 mL packs yield 2,000 mL. |
| AC-071 | Flag availability at or below reorder level | FR-071; BR-INV-01 | An available 200 mL triggers a 200 mL threshold. |
| AC-072 | Reject duplicate supplier deliveries for the same product line | FR-072; BR-INV-02 | Reposting delivery D17 leaves quantity unchanged. |
| AC-073 | Reverse only supported unconsumed quantities | FR-073; BR-INV-02 | A full receipt reversal after partial use requires review. |
| AC-074 | Version expected material usage by service and class | FR-074 | SUV and sedan estimates retain different amounts. |
| AC-075 | Keep estimates separate from actual consumption | FR-075 | Planning 100 mL does not reduce inventory. |
| AC-076 | Post actual material use once against the stage | FR-076; BR-INV-04 | A 120 mL issue from 2,000 leaves 1,880 mL. |
| AC-077 | Include rework materials in actual costs | FR-077; BR-INV-04 | A further 20 mL leaves 1,860 mL. |
| AC-078 | Report actual material variance against the captured service standard | FR-078 | Actual 140 mL against 100 mL is 40 mL above standard. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-070 | Convert purchases to one inventory base unit | 1 | BR-INV-01 | products | API-INV-005 | UI-INV-01 | AC-070 | AT-070 ; TS-033 |
| FR-071 | Flag availability at or below reorder level | 1 | BR-INV-01 | products | API-INV-006 | UI-INV-01 | AC-071 | AT-071 |
| FR-072 | Reject duplicate supplier deliveries for the same product line | 1 | BR-INV-02 | receipts | API-INV-012 | UI-INV-02 | AC-072 | AT-072 ; TS-034 |
| FR-073 | Reverse only supported unconsumed quantities | 1 | BR-INV-02 | receipts | API-INV-013 | UI-INV-02 | AC-073 | AT-073 |
| FR-074 | Version expected material usage by service and class | 1 | — | standards | API-INV-019 | UI-INV-03 | AC-074 | AT-074 ; TS-035 |
| FR-075 | Keep estimates separate from actual consumption | 1 | — | standards | API-INV-020 | UI-INV-03 | AC-075 | AT-075 |
| FR-076 | Post actual material use once against the stage | 1 | BR-INV-04 | movements | API-INV-025 | UI-INV-04 | AC-076 | AT-076 ; TS-036, TS-075 |
| FR-077 | Include rework materials in actual costs | 1 | BR-INV-04 | movements | API-INV-024 | UI-INV-04 | AC-077 | AT-077 |
| FR-078 | Report actual material variance against the captured service standard | 1 | — | movements | API-INV-025 | UI-INV-04 | AC-078 | AT-078 ; TS-036, TS-075 |
