# M12 Payments and reconciliation — build brief

- **Required Capabilities:** payments, refunds, shifts, journals
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-096 | M | Apply a confirmed deposit to one invoice only | The system shall apply a confirmed deposit to one invoice only. Acceptance: AC-096 (Section 22). Trace: Rules: BR-PAY-01; Tables: payments; API: API-PAY-005; UI: UI-PAY-01, UI-BIL-05 |
| FR-097 | M | Require confirmed settlement for each split payment | The system shall require confirmed settlement for each split payment. Acceptance: AC-097 (Section 22). Trace: Rules: BR-PAY-01; Tables: payments; API: API-PAY-006; UI: UI-PAY-01, UI-BIL-05 |
| FR-098 | M | Limit payouts to approved refundable funds | The system shall limit payouts to approved refundable funds. Acceptance: AC-098 (Section 22). Trace: Rules: BR-PAY-02; Tables: refunds; API: API-PAY-013; UI: UI-PAY-02 |
| FR-099 | M | Investigate unknown provider outcomes before retry | The system shall investigate unknown provider outcomes before retry. Acceptance: AC-099 (Section 22). Trace: Rules: BR-PAY-02; Tables: refunds; API: API-PAY-014; UI: UI-PAY-02 |
| FR-100 | M | Calculate expected drawer cash independently of QR funds | The system shall calculate expected drawer cash independently of QR funds. Acceptance: AC-100 (Section 22). Trace: Rules: BR-PAY-03; Tables: shifts; API: API-PAY-020; UI: UI-PAY-03, UI-GOV-05 |
| FR-101 | M | Require explanation for cash discrepancies | The system shall require explanation for cash discrepancies. Acceptance: AC-101 (Section 22). Trace: Rules: BR-PAY-03; Tables: shifts; API: API-PAY-019; UI: UI-PAY-03, UI-GOV-05 |
| FR-102 | M | Balance each accounting export by currency and event | The system shall balance each accounting export by currency and event. Acceptance: AC-102 (Section 22). Trace: Tables: journals; API: API-PAY-025; UI: UI-PAY-04 |
| FR-103 | M | Use compensating entries for corrections | The system shall use compensating entries for corrections. Acceptance: AC-103 (Section 22). Trace: Tables: journals; API: API-PAY-024; UI: UI-PAY-04 |
| FR-104 | M | Preserve original currency and the accepted conversion rate on mixed tender | The system shall preserve original currency and the accepted conversion rate on mixed tender. Acceptance: AC-104 (Section 22). Trace: Tables: payments; API: API-PAY-007; UI: UI-PAY-01, UI-BIL-05 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-PAY-01 | Payments | Apply a confirmed deposit to one invoice only. USD 5 prepaid reduces USD 27 to USD 22 due. | Require confirmed settlement for each split payment. USD 10 cash and USD 12 confirmed QR clear USD 22. |
| BR-PAY-02 | Refunds | Limit payouts to approved refundable funds. A USD 6 request on a USD 5 credit fails. | Investigate unknown provider outcomes before retry. A timeout leaves one pending refund. |
| BR-PAY-03 | Shifts | Calculate expected drawer cash independently of QR funds. USD 50 float plus USD 10 cash gives USD 60. | Require explanation for cash discrepancies. USD 59 counted against USD 60 records a USD 1 shortage. |

## Database tables

### `payments`
_Payments for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| invoice_id | UUID | FK→invoices; IDX | Y | - | Reference to invoices in this network. |
| booking_id | UUID | FK→bookings; IDX | Y | - | Reference to bookings in this network. |
| method | TEXT | - | N | - | Method. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| fx | NUMERIC(18,8) | - | N | - | Fx. Store exact rate at event time. |
| applied | NUMERIC(18,4) | - | N | - | Applied. In document currency. |
| reference | TEXT | - | Y | - | Reference. |
| shift_id | UUID | FK→shifts; IDX | Y | - | Reference to shifts in this network. |
| confirmed_at | TIMESTAMPTZ | IDX | Y | - | Confirmed at. UTC instant. |
| operation_key | TEXT | - | N | - | Operation key. |
| rate_version | TEXT | - | Y | - | Rate version. |

### `refunds`
_Refunds for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| payment_id | UUID | FK→payments; IDX | N | - | Reference to payments in this network. |
| credit_id | UUID | FK→credits; IDX | Y | - | Reference to credits in this network. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| reason | TEXT | - | N | - | Reason. |
| provider_ref | TEXT | IDX | Y | - | Provider ref. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |

### `shifts`
_Shifts for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| terminal_id | UUID | FK→terminals; IDX | N | - | Reference to terminals in this network. |
| cashier_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| opening | NUMERIC(18,4) | - | N | - | Opening. In document currency. |
| counted | NUMERIC(18,4) | - | Y | - | Counted. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| closed_at | TIMESTAMPTZ | IDX | Y | - | Closed at. UTC instant. |
| variance_reason | TEXT | - | Y | - | Variance reason. |

### `journals`
_Journals for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: ledger._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| batch_ref | TEXT | IDX | N | - | Batch ref. |
| account | TEXT | - | N | - | Account. |
| side | TEXT | - | N | - | Side. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| posted_at | TIMESTAMPTZ | IDX | N | - | Posted at. UTC instant. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| payments | M12 Payments and reconciliation | draft → submitted → verified → applied; submitted → uncertain → verified; submitted → failed; uncertain → failed |
| refunds | M12 Payments and reconciliation | draft → approved → submitted → paid; submitted → uncertain → paid; uncertain → failed |
| shifts | M12 Payments and reconciliation | open → closed |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-PAY-001 | GET | /api/v1/payments | List payments (paged, filtered, sorted, scoped). | pay.payments:V | Query: page, page_size, sort, filter, q → 200 Page[PaymentListItem]; 401/403/422. |
| API-PAY-002 | POST | /api/v1/payments | Create payments (draft for documents). | pay.payments:C | PaymentCreate → 201 PaymentRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-PAY-003 | GET | /api/v1/payments/{id} | Get one payments with lines and links. | pay.payments:V | → 200 PaymentRead; 404. |
| API-PAY-004 | PATCH | /api/v1/payments/{id} | Update payments (draft/editable fields only). | pay.payments:U | PaymentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-005 | POST | /api/v1/payments/{id}/submit | Submit action on payments. | pay.payments:M | SubmitRequest (source ID, version where applicable, parameters) → 200 PaymentRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-PAY-006 | POST | /api/v1/payments/{id}/verify | Verify action on payments. | pay.payments:M | VerifyRequest (source ID, version where applicable, parameters) → 200 PaymentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-007 | POST | /api/v1/payments/{id}/apply | Apply action on payments. | pay.payments:M | ApplyRequest (source ID, version where applicable, parameters) → 200 PaymentRead; 409 INVALID_STATE, 422. |
| API-PAY-008 | GET | /api/v1/payments/{id}/history | Read-only view "history" of payments. | pay.payments:V | Query parameters → 200 HistoryResponse. |
| API-PAY-009 | GET | /api/v1/refunds | List refunds (paged, filtered, sorted, scoped). | pay.refunds:V | Query: page, page_size, sort, filter, q → 200 Page[RefundListItem]; 401/403/422. |
| API-PAY-010 | POST | /api/v1/refunds | Create refunds (draft for documents). | pay.refunds:C | RefundCreate → 201 RefundRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-PAY-011 | GET | /api/v1/refunds/{id} | Get one refunds with lines and links. | pay.refunds:V | → 200 RefundRead; 404. |
| API-PAY-012 | PATCH | /api/v1/refunds/{id} | Update refunds (draft/editable fields only). | pay.refunds:U | RefundUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-013 | POST | /api/v1/refunds/{id}/approve | Check approval limit and separation of duties before recording the decision. | pay.refunds:M | ApproveRequest (source ID, version where applicable, parameters) → 200 RefundRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-014 | POST | /api/v1/refunds/{id}/submit | Submit action on refunds. | pay.refunds:M | SubmitRequest (source ID, version where applicable, parameters) → 200 RefundRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-PAY-015 | POST | /api/v1/refunds/{id}/reconcile | Compare source and committed events before applying a correction. | pay.refunds:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 RefundRead; 409 INVALID_STATE, 422. |
| API-PAY-016 | GET | /api/v1/refunds/{id}/history | Read-only view "history" of refunds. | pay.refunds:V | Query parameters → 200 HistoryResponse. |
| API-PAY-017 | GET | /api/v1/shifts | List shifts (paged, filtered, sorted, scoped). | pay.shifts:V | Query: page, page_size, sort, filter, q → 200 Page[ShiftListItem]; 401/403/422. |
| API-PAY-018 | GET | /api/v1/shifts/{id} | Get one shifts with lines and links. | pay.shifts:V | → 200 ShiftRead; 404. |
| API-PAY-019 | POST | /api/v1/shifts/{id}/close | Close action on shifts. | pay.shifts:M | CloseRequest (source ID, version where applicable, parameters) → 200 ShiftRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-020 | POST | /api/v1/shifts/open | Open action on shifts. | pay.shifts:M | OpenRequest (source ID, version where applicable, parameters) → 200 ShiftRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-021 | GET | /api/v1/shifts/{id}/history | Read-only view "history" of shifts. | pay.shifts:V | Query parameters → 200 HistoryResponse. |
| API-PAY-022 | GET | /api/v1/journals | List journals (paged, filtered, sorted, scoped). | pay.journals:V | Query: page, page_size, sort, filter, q → 200 Page[JournalListItem]; 401/403/422. |
| API-PAY-023 | GET | /api/v1/journals/{id} | Get one journals with lines and links. | pay.journals:V | → 200 JournalRead; 404. |
| API-PAY-024 | POST | /api/v1/journals/{id}/reverse | Append a compensating event with the original reference and reason. | pay.journals:M | ReverseRequest (source ID, version where applicable, reason) → 200 JournalRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-025 | POST | /api/v1/journals/generate | Generate action on journals. | pay.journals:M | GenerateRequest (source ID, version where applicable, parameters) → 200 JournalRead / 202 job; 409 INVALID_STATE, 422. Idempotency-Key. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-PAY-01 | Payments and reconciliation > Payments | /pay/payments | Apply a confirmed deposit to one invoice only. | List and record detail. Show invoice id, booking id, method, amount, currency, fx. | Filter, Inspect, submit, verify, apply | pay.payments: API-PAY-001–008 |
| UI-PAY-02 | Payments and reconciliation > Refunds | /pay/refunds | Limit payouts to approved refundable funds. | List and record detail. Show payment id, credit id, amount, reason, provider ref, approved by. | Filter, Inspect, approve, submit, reconcile | pay.refunds: API-PAY-009–016 |
| UI-PAY-03 | Payments and reconciliation > Shifts | /pay/shifts | Calculate expected drawer cash independently of QR funds. | List and record detail. Show branch id, terminal id, cashier id, opening, counted, currency. | Filter, Inspect, open, close | pay.shifts: API-PAY-017–021 |
| UI-PAY-04 | Payments and reconciliation > Journals | /pay/journals | Balance each accounting export by currency and event. | List and record detail. Show event ref, batch ref, account, side, amount, currency. | Filter, Inspect, generate, reverse | pay.journals: API-PAY-022–025 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-096 | Apply a confirmed deposit to one invoice only | FR-096; BR-PAY-01 | USD 5 prepaid reduces USD 27 to USD 22 due. |
| AC-097 | Require confirmed settlement for each split payment | FR-097; BR-PAY-01 | USD 10 cash and USD 12 confirmed QR clear USD 22. |
| AC-098 | Limit payouts to approved refundable funds | FR-098; BR-PAY-02 | A USD 6 request on a USD 5 credit fails. |
| AC-099 | Investigate unknown provider outcomes before retry | FR-099; BR-PAY-02 | A timeout leaves one pending refund. |
| AC-100 | Calculate expected drawer cash independently of QR funds | FR-100; BR-PAY-03 | USD 50 float plus USD 10 cash gives USD 60. |
| AC-101 | Require explanation for cash discrepancies | FR-101; BR-PAY-03 | USD 59 counted against USD 60 records a USD 1 shortage. |
| AC-102 | Balance each accounting export by currency and event | FR-102 | USD 27 debits require USD 27 credits. |
| AC-103 | Use compensating entries for corrections | FR-103 | A reversed batch retains its source. |
| AC-104 | Preserve original currency and the accepted conversion rate on mixed tender | FR-104 | At KHR 4,000 per USD, KHR 88,000 clears USD 22. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-096 | Apply a confirmed deposit to one invoice only | 1 | BR-PAY-01 | payments | API-PAY-005 | UI-PAY-01, UI-BIL-05 | AC-096 | AT-096 ; TS-045, TS-065, TS-077, TS-078, TS-079 |
| FR-097 | Require confirmed settlement for each split payment | 1 | BR-PAY-01 | payments | API-PAY-006 | UI-PAY-01, UI-BIL-05 | AC-097 | AT-097 |
| FR-098 | Limit payouts to approved refundable funds | 1 | BR-PAY-02 | refunds | API-PAY-013 | UI-PAY-02 | AC-098 | AT-098 ; TS-046, TS-080 |
| FR-099 | Investigate unknown provider outcomes before retry | 1 | BR-PAY-02 | refunds | API-PAY-014 | UI-PAY-02 | AC-099 | AT-099 |
| FR-100 | Calculate expected drawer cash independently of QR funds | 1 | BR-PAY-03 | shifts | API-PAY-020 | UI-PAY-03, UI-GOV-05 | AC-100 | AT-100 ; TS-047 |
| FR-101 | Require explanation for cash discrepancies | 1 | BR-PAY-03 | shifts | API-PAY-019 | UI-PAY-03, UI-GOV-05 | AC-101 | AT-101 |
| FR-102 | Balance each accounting export by currency and event | 1 | — | journals | API-PAY-025 | UI-PAY-04 | AC-102 | AT-102 ; TS-048 |
| FR-103 | Use compensating entries for corrections | 1 | — | journals | API-PAY-024 | UI-PAY-04 | AC-103 | AT-103 |
| FR-104 | Preserve original currency and the accepted conversion rate on mixed tender | 1 | — | payments | API-PAY-007 | UI-PAY-01, UI-BIL-05 | AC-104 | AT-104 |
