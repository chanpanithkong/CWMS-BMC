# M11 Billing and checkout — build brief

- **Required Capabilities:** invoices, lines, credits, documents
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 8

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-088 | M | Compute charges from approved billable lines on the server | The system shall compute charges from approved billable lines on the server. Acceptance: AC-088 (Section 22). Trace: Rules: BR-BIL-01; Tables: invoices; API: API-BIL-005; UI: UI-BIL-01, UI-BIL-05 |
| FR-089 | M | Block silent edits after issue | The system shall block silent edits after issue. Acceptance: AC-089 (Section 22). Trace: Rules: BR-BIL-01; Tables: invoices; API: API-BIL-006; UI: UI-BIL-01, UI-BIL-05 |
| FR-090 | M | Allocate discounts proportionally with deterministic rounding | The system shall allocate discounts proportionally with deterministic rounding. Acceptance: AC-090 (Section 22). Trace: Rules: BR-BIL-02; Tables: lines; API: API-BIL-012; UI: UI-BIL-02, UI-BIL-05 |
| FR-091 | M | Ensure line totals match invoice totals | The system shall ensure line totals match invoice totals. Acceptance: AC-091 (Section 22). Trace: Rules: BR-BIL-02; Tables: lines; API: API-BIL-013; UI: UI-BIL-02, UI-BIL-05 |
| FR-092 | M | Limit cumulative credits to the original net line | The system shall limit cumulative credits to the original net line. Acceptance: AC-092 (Section 22). Trace: Tables: credits; API: API-BIL-019; UI: UI-BIL-03 |
| FR-093 | M | Require independent approval before posting | The system shall require independent approval before posting. Acceptance: AC-093 (Section 22). Trace: Tables: credits; API: API-BIL-020; UI: UI-BIL-03 |
| FR-094 | M | Archive the issued receipt with original values | The system shall archive the issued receipt with original values. Acceptance: AC-094 (Section 22). Trace: Tables: documents; API: API-BIL-025; UI: UI-BIL-04 |
| FR-095 | M | Mark each reprint with a copy sequence | The system shall mark each reprint with a copy sequence. Acceptance: AC-095 (Section 22). Trace: Tables: documents; API: API-BIL-024; UI: UI-BIL-04 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-BIL-01 | Invoices | Compute charges from approved billable lines on the server. USD 18 plus 12 less 3 yields USD 27 at zero illustrative tax. | Block silent edits after issue. A settled invoice requires a linked credit. |
| BR-BIL-02 | Lines | Allocate discounts proportionally with deterministic rounding. USD 3 splits into USD 1.80 and USD 1.20 on USD 18 and USD 12. | Ensure line totals match invoice totals. USD 16.20 plus USD 10.80 equals USD 27. |

## Database tables

### `invoices`
_Invoices for billing and checkout. Module: M11 Billing and checkout. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| job_id | UUID | FK→jobs; IDX | Y | - | Reference to jobs in this network. |
| membership_id | UUID | FK→memberships; IDX | Y | - | Reference to memberships in this network. |
| currency | TEXT | - | N | - | Currency. |
| subtotal | NUMERIC(18,4) | - | N | - | Subtotal. In document currency. |
| discount | NUMERIC(18,4) | - | N | - | Discount. In document currency. |
| tax | NUMERIC(18,4) | - | N | - | Tax. In document currency. |
| total | NUMERIC(18,4) | - | N | - | Total. In document currency. |
| issued_at | TIMESTAMPTZ | IDX | Y | - | Issued at. UTC instant. |
| snapshot | JSONB | - | N | - | Snapshot. |
| authorization_id | UUID | FK→authorizations; IDX | Y | - | Reference to authorizations in this network. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |

### `lines`
_Lines for billing and checkout. Module: M11 Billing and checkout. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| service_id | UUID | FK→services; IDX | Y | - | Reference to services in this network. |
| package_id | UUID | FK→packages; IDX | Y | - | Reference to packages in this network. |
| source_ref | TEXT | IDX | N | - | Source ref. |
| gross | NUMERIC(18,4) | - | N | - | Gross. In document currency. |
| discount | NUMERIC(18,4) | - | N | - | Discount. In document currency. |
| tax | NUMERIC(18,4) | - | N | - | Tax. In document currency. |
| net | NUMERIC(18,4) | - | N | - | Net. In document currency. |

### `credits`
_Credits for billing and checkout. Module: M11 Billing and checkout. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| line_id | UUID | FK→lines; IDX | N | - | Reference to lines in this network. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| reason | TEXT | - | N | - | Reason. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this network. |

### `documents`
_Documents for billing and checkout. Module: M11 Billing and checkout. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| locale | TEXT | - | N | - | Locale. |
| artifact_ref | TEXT | IDX | N | - | Artifact ref. |
| template_version | INTEGER | - | N | - | Template version. |
| copy_no | INTEGER | IDX | N | - | Copy no. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| invoices | M11 Billing and checkout | draft → issued → settled; issued → voided |
| credits | M11 Billing and checkout | draft → approved → posted |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-BIL-001 | GET | /api/v1/invoices | List invoices (paged, filtered, sorted, scoped). | bil.invoices:V | Query: page, page_size, sort, filter, q → 200 Page[InvoiceListItem]; 401/403/422. |
| API-BIL-002 | POST | /api/v1/invoices | Create invoices (draft for documents). | bil.invoices:C | InvoiceCreate → 201 InvoiceRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BIL-003 | GET | /api/v1/invoices/{id} | Get one invoices with lines and links. | bil.invoices:V | → 200 InvoiceRead; 404. |
| API-BIL-004 | PATCH | /api/v1/invoices/{id} | Update invoices (draft/editable fields only). | bil.invoices:U | InvoiceUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-005 | POST | /api/v1/invoices/{id}/issue | Issue action on invoices. | bil.invoices:M | IssueRequest (source ID, version where applicable, parameters) → 200 InvoiceRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-006 | POST | /api/v1/invoices/{id}/void | Void action on invoices. | bil.invoices:M | VoidRequest (source ID, version where applicable, reason) → 200 InvoiceRead; 409 INVALID_STATE, 422. |
| API-BIL-007 | GET | /api/v1/invoices/{id}/history | Read-only view "history" of invoices. | bil.invoices:V | Query parameters → 200 HistoryResponse. |
| API-BIL-008 | GET | /api/v1/lines | List lines (paged, filtered, sorted, scoped). | bil.lines:V | Query: page, page_size, sort, filter, q → 200 Page[LineListItem]; 401/403/422. |
| API-BIL-009 | POST | /api/v1/lines | Create lines (draft for documents). | bil.lines:C | LineCreate → 201 LineRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BIL-010 | GET | /api/v1/lines/{id} | Get one lines with lines and links. | bil.lines:V | → 200 LineRead; 404. |
| API-BIL-011 | PATCH | /api/v1/lines/{id} | Update lines (draft/editable fields only). | bil.lines:U | LineUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-012 | POST | /api/v1/lines/{id}/calculate | Compute all applicable amounts from versioned inputs on the server. | bil.lines:M | CalculateRequest (source ID, version where applicable, parameters) → 200 LineRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-013 | POST | /api/v1/lines/{id}/verify | Verify action on lines. | bil.lines:M | VerifyRequest (source ID, version where applicable, parameters) → 200 LineRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-014 | GET | /api/v1/lines/{id}/history | Read-only view "history" of lines. | bil.lines:V | Query parameters → 200 HistoryResponse. |
| API-BIL-015 | GET | /api/v1/credits | List credits (paged, filtered, sorted, scoped). | bil.credits:V | Query: page, page_size, sort, filter, q → 200 Page[CreditListItem]; 401/403/422. |
| API-BIL-016 | POST | /api/v1/credits | Create credits (draft for documents). | bil.credits:C | CreditCreate → 201 CreditRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BIL-017 | GET | /api/v1/credits/{id} | Get one credits with lines and links. | bil.credits:V | → 200 CreditRead; 404. |
| API-BIL-018 | PATCH | /api/v1/credits/{id} | Update credits (draft/editable fields only). | bil.credits:U | CreditUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-019 | POST | /api/v1/credits/{id}/approve | Check approval limit and separation of duties before recording the decision. | bil.credits:M | ApproveRequest (source ID, version where applicable, parameters) → 200 CreditRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-020 | POST | /api/v1/credits/{id}/post | Validate source version, commit once and return the durable posting reference. | bil.credits:M | PostRequest (source ID, version where applicable, parameters) → 200 CreditRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-BIL-021 | GET | /api/v1/credits/{id}/history | Read-only view "history" of credits. | bil.credits:V | Query parameters → 200 HistoryResponse. |
| API-BIL-022 | GET | /api/v1/documents | List documents (paged, filtered, sorted, scoped). | bil.documents:V | Query: page, page_size, sort, filter, q → 200 Page[DocumentListItem]; 401/403/422. |
| API-BIL-023 | GET | /api/v1/documents/{id} | Get one documents with lines and links. | bil.documents:V | → 200 DocumentRead; 404. |
| API-BIL-024 | POST | /api/v1/documents/{id}/reprint | Reprint action on documents. | bil.documents:M | ReprintRequest (source ID, version where applicable, parameters) → 200 DocumentRead; 409 INVALID_STATE, 422. |
| API-BIL-025 | POST | /api/v1/documents/generate | Generate action on documents. | bil.documents:M | GenerateRequest (source ID, version where applicable, parameters) → 200 DocumentRead / 202 job; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-026 | GET | /api/v1/documents/{id}/history | Read-only view "history" of documents. | bil.documents:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-BIL-01 | Billing and checkout > Invoices | /bil/invoices | Compute charges from approved billable lines on the server. | List and record detail. Show job id, membership id, currency, subtotal, discount, tax. | Filter, Inspect, issue, void | bil.invoices: API-BIL-001–007 |
| UI-BIL-02 | Billing and checkout > Lines | /bil/lines | Allocate discounts proportionally with deterministic rounding. | List and record detail. Show invoice id, service id, package id, source ref, gross, discount. | Filter, Inspect, calculate, verify | bil.lines: API-BIL-008–014 |
| UI-BIL-03 | Billing and checkout > Credits | /bil/credits | Limit cumulative credits to the original net line. | List and record detail. Show invoice id, line id, amount, reason, approved by, requested by. | Filter, Inspect, approve, post | bil.credits: API-BIL-015–021 |
| UI-BIL-04 | Billing and checkout > Documents | /bil/documents | Archive the issued receipt with original values. | List and record detail. Show invoice id, locale, artifact ref, template version, copy no. | Filter, Inspect, generate, reprint | bil.documents: API-BIL-022–026 |
| UI-BIL-05 | Billing and checkout > Checkout | /bil/workspace | Checkout across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | bil.invoices: API-BIL-001–007; bil.lines: API-BIL-008–014; pay.payments: API-PAY-001–008 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-088 | Compute charges from approved billable lines on the server | FR-088; BR-BIL-01 | USD 18 plus 12 less 3 yields USD 27 at zero illustrative tax. |
| AC-089 | Block silent edits after issue | FR-089; BR-BIL-01 | A settled invoice requires a linked credit. |
| AC-090 | Allocate discounts proportionally with deterministic rounding | FR-090; BR-BIL-02 | USD 3 splits into USD 1.80 and USD 1.20 on USD 18 and USD 12. |
| AC-091 | Ensure line totals match invoice totals | FR-091; BR-BIL-02 | USD 16.20 plus USD 10.80 equals USD 27. |
| AC-092 | Limit cumulative credits to the original net line | FR-092 | A USD 11 credit against USD 10.80 fails. |
| AC-093 | Require independent approval before posting | FR-093 | The requesting cashier cannot approve the credit. |
| AC-094 | Archive the issued receipt with original values | FR-094 | A later rate change leaves the first receipt intact. |
| AC-095 | Mark each reprint with a copy sequence | FR-095 | A second print creates no second sale. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-088 | Compute charges from approved billable lines on the server | 1 | BR-BIL-01 | invoices | API-BIL-005 | UI-BIL-01, UI-BIL-05 | AC-088 | AT-088 ; TS-041, TS-077, TS-079, TS-085 |
| FR-089 | Block silent edits after issue | 1 | BR-BIL-01 | invoices | API-BIL-006 | UI-BIL-01, UI-BIL-05 | AC-089 | AT-089 |
| FR-090 | Allocate discounts proportionally with deterministic rounding | 1 | BR-BIL-02 | lines | API-BIL-012 | UI-BIL-02, UI-BIL-05 | AC-090 | AT-090 ; TS-042, TS-069 |
| FR-091 | Ensure line totals match invoice totals | 1 | BR-BIL-02 | lines | API-BIL-013 | UI-BIL-02, UI-BIL-05 | AC-091 | AT-091 |
| FR-092 | Limit cumulative credits to the original net line | 1 | — | credits | API-BIL-019 | UI-BIL-03 | AC-092 | AT-092 ; TS-043, TS-080 |
| FR-093 | Require independent approval before posting | 1 | — | credits | API-BIL-020 | UI-BIL-03 | AC-093 | AT-093 |
| FR-094 | Archive the issued receipt with original values | 1 | — | documents | API-BIL-025 | UI-BIL-04 | AC-094 | AT-094 ; TS-044, TS-085 |
| FR-095 | Mark each reprint with a copy sequence | 1 | — | documents | API-BIL-024 | UI-BIL-04 | AC-095 | AT-095 |
