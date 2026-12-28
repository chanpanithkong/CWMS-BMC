# M05 Bookings and walk-in queue — build brief

- **Required Capabilities:** bookings, tickets, waitlist, reminders
- **Depends on:** IAM and branch scope
- **Phase:** 1
- **Type:** Core
- **FRs:** 9

## Functional requirements

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-034 | M | Confirm an appointment only after all required intervals are secured | The system shall confirm an appointment only after all required intervals are secured. Acceptance: AC-034 (Section 22). Trace: Rules: BR-BKG-01; Tables: bookings; API: API-BKG-005; UI: UI-BKG-01, UI-BKG-05 |
| FR-035 | M | Use the quoted schedule when confirming a live hold | The system shall use the quoted schedule when confirming a live hold. Acceptance: AC-035 (Section 22). Trace: Rules: BR-BKG-01; Tables: bookings; API: API-BKG-006; UI: UI-BKG-01, UI-BKG-05 |
| FR-036 | M | Create one active queue ticket per arrival | The system shall create one active queue ticket per arrival. Acceptance: AC-036 (Section 22). Trace: Rules: BR-BKG-02; Tables: tickets; API: API-BKG-013; UI: UI-BKG-02, UI-BKG-05 |
| FR-037 | M | Show an anonymous public queue token | The system shall show an anonymous public queue token. Acceptance: AC-037 (Section 22). Trace: Rules: BR-BKG-02; Tables: tickets; API: API-BKG-012; UI: UI-BKG-02, UI-BKG-05 |
| FR-038 | M | Offer a released interval to compatible waiting requests | The system shall offer a released interval to compatible waiting requests. Acceptance: AC-038 (Section 22). Trace: Tables: waitlist; API: API-BKG-019; UI: UI-BKG-03 |
| FR-039 | M | Revalidate capacity before accepting an offer | The system shall revalidate capacity before accepting an offer. Acceptance: AC-039 (Section 22). Trace: Tables: waitlist; API: API-BKG-020; UI: UI-BKG-03 |
| FR-040 | M | Send a reminder only for the latest confirmed schedule | The system shall send a reminder only for the latest confirmed schedule. Acceptance: AC-040 (Section 22). Trace: Tables: reminders; API: API-BKG-026; UI: UI-BKG-04 |
| FR-041 | M | Suppress cancelled appointment reminders | The system shall suppress cancelled appointment reminders. Acceptance: AC-041 (Section 22). Trace: Tables: reminders; API: API-BKG-027; UI: UI-BKG-04 |
| FR-042 | M | Apply the stored cancellation policy to missed visits and route unclear deposits for review | The system shall apply the stored cancellation policy to missed visits and route unclear deposits for review. Acceptance: AC-042 (Section 22). Trace: Tables: bookings; API: API-BKG-007; UI: UI-BKG-01, UI-BKG-05 |

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-BKG-01 | Bookings | Confirm an appointment only after all required intervals are secured. A failed second stage leaves no confirmed partial appointment. | Use the quoted schedule when confirming a live hold. An expired hold returns a fresh availability request. |
| BR-BKG-02 | Tickets | Create one active queue ticket per arrival. Scanning the same arrival twice returns Q17 once. | Show an anonymous public queue token. The waiting display shows Q17 without plate or phone. |

## Database tables

### `bookings`
_Bookings for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| requested_at | TIMESTAMPTZ | IDX | N | - | Requested at. UTC instant. |
| channel | TEXT | - | N | - | Channel. |
| scope | JSONB | - | N | - | Scope. |
| promised_at | TIMESTAMPTZ | IDX | Y | - | Promised at. UTC instant. |
| hold_until | TIMESTAMPTZ | - | Y | - | Hold until. UTC instant. |
| cancellation_policy | JSONB | - | N | - | Cancellation policy. |

### `tickets`
_Tickets for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: doc. Status transitions: Appendix H._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| booking_id | UUID | FK→bookings; IDX | Y | - | Reference to bookings in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| token | TEXT | - | N | - | Token. |
| arrival_at | TIMESTAMPTZ | IDX | N | - | Arrival at. UTC instant. |
| priority_reason | TEXT | - | Y | - | Priority reason. |
| called_at | TIMESTAMPTZ | IDX | Y | - | Called at. UTC instant. |

### `waitlist`
_Waitlist for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| earliest | TIMESTAMPTZ | - | N | - | Earliest. UTC instant. |
| latest | TIMESTAMPTZ | - | N | - | Latest. UTC instant. |
| requirements | JSONB | - | N | - | Requirements. |
| offer_until | TIMESTAMPTZ | - | Y | - | Offer until. UTC instant. |

### `reminders`
_Reminders for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| booking_id | UUID | FK→bookings; IDX | N | - | Reference to bookings in this network. |
| channel | TEXT | - | N | - | Channel. |
| scheduled_at | TIMESTAMPTZ | IDX | N | - | Scheduled at. UTC instant. |
| revision | INTEGER | - | N | - | Revision. |
| delivery_ref | TEXT | IDX | Y | - | Delivery ref. |

## Status transitions

| Document table | Module | Allowed transitions |
|---|---|---|
| bookings | M05 Bookings and walk-in queue | held → confirmed → arrived; confirmed → cancelled; held → expired; confirmed → missed |
| tickets | M05 Bookings and walk-in queue | waiting → called → admitted; waiting → withdrawn |

## API endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-BKG-001 | GET | /api/v1/bookings | List bookings (paged, filtered, sorted, scoped). | bkg.bookings:V | Query: page, page_size, sort, filter, q → 200 Page[BookingListItem]; 401/403/422. |
| API-BKG-002 | POST | /api/v1/bookings | Create bookings (draft for documents). | bkg.bookings:C | BookingCreate → 201 BookingRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BKG-003 | GET | /api/v1/bookings/{id} | Get one bookings with lines and links. | bkg.bookings:V | → 200 BookingRead; 404. |
| API-BKG-004 | PATCH | /api/v1/bookings/{id} | Update bookings (draft/editable fields only). | bkg.bookings:U | BookingUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-005 | POST | /api/v1/bookings/{id}/reserve | Lock availability and return a dated claim or a conflict. | bkg.bookings:M | ReserveRequest (source ID, version where applicable, parameters) → 200 BookingRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-006 | POST | /api/v1/bookings/{id}/confirm | Confirm action on bookings. | bkg.bookings:M | ConfirmRequest (source ID, version where applicable, parameters) → 200 BookingRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-007 | POST | /api/v1/bookings/{id}/cancel | Cancel action on bookings. | bkg.bookings:M | CancelRequest (source ID, version where applicable, reason) → 200 BookingRead; 409 INVALID_STATE, 422. |
| API-BKG-008 | POST | /api/v1/bookings/{id}/reschedule | Reschedule action on bookings. | bkg.bookings:M | RescheduleRequest (source ID, version where applicable, parameters) → 200 BookingRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-009 | GET | /api/v1/bookings/{id}/history | Read-only view "history" of bookings. | bkg.bookings:V | Query parameters → 200 HistoryResponse. |
| API-BKG-010 | GET | /api/v1/tickets | List tickets (paged, filtered, sorted, scoped). | bkg.tickets:V | Query: page, page_size, sort, filter, q → 200 Page[TicketListItem]; 401/403/422. |
| API-BKG-011 | GET | /api/v1/tickets/{id} | Get one tickets with lines and links. | bkg.tickets:V | → 200 TicketRead; 404. |
| API-BKG-012 | POST | /api/v1/tickets/{id}/call | Call action on tickets. | bkg.tickets:M | CallRequest (source ID, version where applicable, parameters) → 200 TicketRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-013 | POST | /api/v1/tickets/register | Register action on tickets. | bkg.tickets:M | RegisterRequest (source ID, version where applicable, parameters) → 200 TicketRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-014 | GET | /api/v1/tickets/{id}/history | Read-only view "history" of tickets. | bkg.tickets:V | Query parameters → 200 HistoryResponse. |
| API-BKG-015 | GET | /api/v1/waitlist | List waitlist (paged, filtered, sorted, scoped). | bkg.waitlist:V | Query: page, page_size, sort, filter, q → 200 Page[WaitlistListItem]; 401/403/422. |
| API-BKG-016 | POST | /api/v1/waitlist | Create waitlist (draft for documents). | bkg.waitlist:C | WaitlistCreate → 201 WaitlistRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BKG-017 | GET | /api/v1/waitlist/{id} | Get one waitlist with lines and links. | bkg.waitlist:V | → 200 WaitlistRead; 404. |
| API-BKG-018 | PATCH | /api/v1/waitlist/{id} | Update waitlist (draft/editable fields only). | bkg.waitlist:U | WaitlistUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-019 | POST | /api/v1/waitlist/{id}/offer | Offer action on waitlist. | bkg.waitlist:M | OfferRequest (source ID, version where applicable, parameters) → 200 WaitlistRead; 409 INVALID_STATE, 422. |
| API-BKG-020 | POST | /api/v1/waitlist/{id}/accept | Accept action on waitlist. | bkg.waitlist:M | AcceptRequest (source ID, version where applicable, parameters) → 200 WaitlistRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-021 | GET | /api/v1/waitlist/{id}/history | Read-only view "history" of waitlist. | bkg.waitlist:V | Query parameters → 200 HistoryResponse. |
| API-BKG-022 | GET | /api/v1/reminders | List reminders (paged, filtered, sorted, scoped). | bkg.reminders:V | Query: page, page_size, sort, filter, q → 200 Page[ReminderListItem]; 401/403/422. |
| API-BKG-023 | POST | /api/v1/reminders | Create reminders (draft for documents). | bkg.reminders:C | ReminderCreate → 201 ReminderRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-BKG-024 | GET | /api/v1/reminders/{id} | Get one reminders with lines and links. | bkg.reminders:V | → 200 ReminderRead; 404. |
| API-BKG-025 | PATCH | /api/v1/reminders/{id} | Update reminders (draft/editable fields only). | bkg.reminders:U | ReminderUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-026 | POST | /api/v1/reminders/{id}/dispatch | Dispatch action on reminders. | bkg.reminders:M | DispatchRequest (source ID, version where applicable, parameters) → 200 ReminderRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-BKG-027 | POST | /api/v1/reminders/{id}/suppress | Suppress action on reminders. | bkg.reminders:M | SuppressRequest (source ID, version where applicable, parameters) → 200 ReminderRead; 409 INVALID_STATE, 422. |
| API-BKG-028 | GET | /api/v1/reminders/{id}/history | Read-only view "history" of reminders. | bkg.reminders:V | Query parameters → 200 HistoryResponse. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-BKG-01 | Bookings and walk-in queue > Bookings | /bkg/bookings | Confirm an appointment only after all required intervals are secured. | List and record detail. Show customer id, vehicle id, branch id, requested at, channel, scope. | Filter, Inspect, reserve, confirm, cancel, reschedule | bkg.bookings: API-BKG-001–009 |
| UI-BKG-02 | Bookings and walk-in queue > Tickets | /bkg/tickets | Create one active queue ticket per arrival. | List and record detail. Show booking id, vehicle id, branch id, token, arrival at, priority reason. | Filter, Inspect, register, call | bkg.tickets: API-BKG-010–014 |
| UI-BKG-03 | Bookings and walk-in queue > Waitlist | /bkg/waitlist | Offer a released interval to compatible waiting requests. | List and record detail. Show customer id, vehicle id, earliest, latest, requirements, offer until. | Filter, Inspect, offer, accept | bkg.waitlist: API-BKG-015–021 |
| UI-BKG-04 | Bookings and walk-in queue > Reminders | /bkg/reminders | Send a reminder only for the latest confirmed schedule. | List and record detail. Show booking id, channel, scheduled at, revision, delivery ref. | Filter, Inspect, dispatch, suppress | bkg.reminders: API-BKG-022–028 |
| UI-BKG-05 | Bookings and walk-in queue > Arrival desk | /bkg/workspace | Arrival desk across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | bkg.bookings: API-BKG-001–009; bkg.tickets: API-BKG-010–014; bay.allocations: API-BAY-008–014 |

## Acceptance criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-034 | Confirm an appointment only after all required intervals are secured | FR-034; BR-BKG-01 | A failed second stage leaves no confirmed partial appointment. |
| AC-035 | Use the quoted schedule when confirming a live hold | FR-035; BR-BKG-01 | An expired hold returns a fresh availability request. |
| AC-036 | Create one active queue ticket per arrival | FR-036; BR-BKG-02 | Scanning the same arrival twice returns Q17 once. |
| AC-037 | Show an anonymous public queue token | FR-037; BR-BKG-02 | The waiting display shows Q17 without plate or phone. |
| AC-038 | Offer a released interval to compatible waiting requests | FR-038 | A wash-only gap excludes a two-stage detailing request. |
| AC-039 | Revalidate capacity before accepting an offer | FR-039 | An expired offer never displaces a confirmed booking. |
| AC-040 | Send a reminder only for the latest confirmed schedule | FR-040 | A move to 10:00 suppresses the 09:00 reminder. |
| AC-041 | Suppress cancelled appointment reminders | FR-041 | A cancelled booking produces no new dispatch. |
| AC-042 | Apply the stored cancellation policy to missed visits and route unclear deposits for review | FR-042 | A missed B17 with no approved forfeiture rule retains USD 5 pending review. |

## Traceability

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-034 | Confirm an appointment only after all required intervals are secured | 1 | BR-BKG-01 | bookings | API-BKG-005 | UI-BKG-01, UI-BKG-05 | AC-034 | AT-034 ; TS-017, TS-061, TS-063, TS-064, TS-065 |
| FR-035 | Use the quoted schedule when confirming a live hold | 1 | BR-BKG-01 | bookings | API-BKG-006 | UI-BKG-01, UI-BKG-05 | AC-035 | AT-035 |
| FR-036 | Create one active queue ticket per arrival | 1 | BR-BKG-02 | tickets | API-BKG-013 | UI-BKG-02, UI-BKG-05 | AC-036 | AT-036 ; TS-018, TS-064 |
| FR-037 | Show an anonymous public queue token | 1 | BR-BKG-02 | tickets | API-BKG-012 | UI-BKG-02, UI-BKG-05 | AC-037 | AT-037 |
| FR-038 | Offer a released interval to compatible waiting requests | 1 | — | waitlist | API-BKG-019 | UI-BKG-03 | AC-038 | AT-038 ; TS-019 |
| FR-039 | Revalidate capacity before accepting an offer | 1 | — | waitlist | API-BKG-020 | UI-BKG-03 | AC-039 | AT-039 |
| FR-040 | Send a reminder only for the latest confirmed schedule | 1 | — | reminders | API-BKG-026 | UI-BKG-04 | AC-040 | AT-040 ; TS-020 |
| FR-041 | Suppress cancelled appointment reminders | 1 | — | reminders | API-BKG-027 | UI-BKG-04 | AC-041 | AT-041 |
| FR-042 | Apply the stored cancellation policy to missed visits and route unclear deposits for review | 1 | — | bookings | API-BKG-007 | UI-BKG-01, UI-BKG-05 | AC-042 | AT-042 |
