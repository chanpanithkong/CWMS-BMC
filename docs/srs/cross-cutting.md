# Cross-cutting requirements — ICT_BMC_Car_Wash_and_Detailing_Management_System_SRS_v1.0

## Roles

| Code | Role | Description |
|---|---|---|
| ADM | System administrator | Assigned duties in branch administration, reporting and integrations. |
| DESK | Service adviser | Assigned duties in customers and vehicles, bookings and walk-in queue, intake and key custody, memberships and rewards, services and pricing, bays and equipment, wash and detailing operations, quality and collection, payments and reconciliation, fleet accounts. |
| MGR | Branch manager | Assigned duties in services and pricing, bays and equipment, branch administration, customers and vehicles, intake and key custody, bookings and walk-in queue, wash and detailing operations, quality and collection, consumables and purchasing, memberships and rewards, billing and checkout, payments and reconciliation, fleet accounts, staff scheduling and incentives, reporting and integrations. |
| LEAD | Production lead | Assigned duties in wash and detailing operations, staff scheduling and incentives, bays and equipment, intake and key custody, services and pricing, consumables and purchasing, quality and collection, bookings and walk-in queue. |
| QC | Quality inspector | Assigned duties in quality and collection, wash and detailing operations, intake and key custody, customers and vehicles. |
| STK | Inventory controller | Assigned duties in consumables and purchasing, wash and detailing operations. |
| CASH | Cashier | Assigned duties in billing and checkout, payments and reconciliation, wash and detailing operations, quality and collection, bookings and walk-in queue, memberships and rewards, fleet accounts, customers and vehicles. |
| FIN | Finance officer | Assigned duties in fleet accounts, reporting and integrations, billing and checkout, payments and reconciliation, memberships and rewards, staff scheduling and incentives. |
| SYS | Service worker | Assigned duties in reporting and integrations, payments and reconciliation, bookings and walk-in queue. |
| TECH | Wash and detailing technician | Assigned duties in wash and detailing operations, intake and key custody, staff scheduling and incentives, consumables and purchasing, quality and collection. |

## Role-by-module permission matrix

| Role | IAM | CRM | CAT | BAY | BKG | INT | JOB | QAC | INV | MEM | BIL | PAY | FLT | HR | GOV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| System administrator | VCUM | — | — | — | — | — | — | — | — | — | — | — | — | — | V |
| Service adviser | — | VCUM | V | VM | VCUM | VCUM | VCM | VM | — | VCUM | — | VCM | V | — | — |
| Branch manager | V | VM | VCUM | VCUM | VM | VM | VM | VM | VM | VM | VM | VM | VM | VM | VM |
| Production lead | — | — | V | VM | V | VM | VCUM | VCM | VM | — | — | — | — | VCUM | — |
| Quality inspector | — | V | — | — | — | VM | VM | VCUM | — | — | — | — | — | — | — |
| Inventory controller | — | — | — | — | — | — | V | — | VCUM | — | — | — | — | — | — |
| Cashier | — | V | — | — | V | — | V | V | — | VM | VCUM | VCUM | V | — | — |
| Finance officer | — | — | — | — | — | — | — | — | — | V | VM | VM | VCUM | VM | VCUM |
| Service worker | — | — | — | — | VM | — | — | — | — | — | — | VM | — | — | VM |
| Wash and detailing technician | — | — | — | — | — | V | VM | VCM | VM | — | — | — | — | VM | — |

## Non-functional requirements

| NFR ID | Category | Attribute | Measurable Requirement Specification |
|---|---|---|---|
| NFR-01 | Performance | Concurrent users | Proposed pilot with 60 staff sessions at five branches for 30 minutes and under 0.5% server errors. |
| NFR-02 | Performance | Large dataset handling | With 100,000 vehicles and 500,000 jobs, retrieve exact branch-scoped plate matches within 1 second at p95. |
| NFR-03 | Performance | Availability | Return a seven-day schedule for 12 bays in under 2 seconds at p95. |
| NFR-04 | Performance | Queue | Show new arrival tokens within 3 seconds at p95 on the branch display. |
| NFR-05 | Performance | Checkout | Post a ten-line cash invoice within 2 seconds at p95 excluding printing. |
| NFR-06 | Performance | Dispatch | Display new stage assignments within 5 seconds at p95. |
| NFR-07 | Performance | Report | Calculate totals for 50,000 invoice lines within 30 seconds. |
| NFR-08 | Availability | Branch service | Proposed 99.9% availability during published business hours measured monthly by one-minute probes. |
| NFR-09 | Availability | Provider outage | Allow all 20 scripted cash checkouts during a 15-minute electronic provider outage. |
| NFR-10 | Reliability | Slot contention | Run 100 competing reservations for one bay interval and permit exactly one winner. |
| NFR-11 | Reliability | Issue replay | Replaying 200 consumption events twice produces exactly 200 movements. |
| NFR-12 | Reliability | Key history | Retain one current holder through 50 duplicate transfer submissions. |
| NFR-13 | Reliability | Receipt failure | Preserve all committed invoices in ten forced printer disconnects. |
| NFR-14 | Reliability | Race at release | Reject all release attempts when a newly committed incident hold precedes the release lock. |
| NFR-15 | Reliability | Mobile reconnect | Resolve 20 uncertain stage saves by operation key without duplicate completions. |
| NFR-16 | Scalability | Weekend demand | At double the pilot load maintain p95 queue response below 4 seconds for ten minutes. |
| NFR-17 | Usability | Arrival desk | A trained adviser checks in a known booked vehicle within 60 seconds in nine of ten trials excluding inspection. |
| NFR-18 | Usability | Production board | Display 12 bay states at 1366 by 768 without horizontal scrolling. |
| NFR-19 | Usability | Shared tablet | Use at least 44 by 44 CSS pixel touch targets for stage controls. |
| NFR-20 | Accessibility | Keyboard | Complete lookup, booking and checkout without a pointer. |
| NFR-21 | Accessibility | Status | Every hold, delay and failed inspection includes a text label independent of color. |
| NFR-22 | Accessibility | Contrast | Target at least 4.5 to 1 contrast for normal text on core screens. |
| NFR-23 | Compatibility | Printing | Print 50 test receipts on each approved 80 mm device with zero clipped totals. |
| NFR-24 | Compatibility | Camera | Pass intake capture and retry on each approved tablet and browser combination. |
| NFR-25 | Localization | Khmer | Render all 50 test service names correctly on screen, estimate and receipt in native review. |
| NFR-26 | Localization | Time | Pass all ten local midnight and end-of-month booking fixtures. |
| NFR-27 | Localization | Currency | Reconcile all approved USD and KHR examples to configured precision. |
| NFR-28 | Data | Key integrity | Prevent duplicate active key tags within the same branch on every import and write. |
| NFR-29 | Data | Balance | Reconcile each product balance to six decimal places after every stock test. |
| NFR-30 | Data | Provenance | Retain the original scope revision on every sampled issued invoice. |
| NFR-31 | Operability | Delayed messages | Alert branch leads within two minutes when the oldest ready event exceeds the approved retry window. |
| NFR-32 | Operability | Overruns | Refresh overdue stage indicators at least every minute during work hours. |
| NFR-33 | Backup | Recovery point | Proposed maximum database loss of five minutes in a simulated site failure. |
| NFR-34 | Backup | Recovery time | Proposed restoration of essential branch operations within 60 minutes in quarterly drills. |
| NFR-35 | Backup | Evidence | Restore and verify checksums for 30 randomly sampled images every month. |
| NFR-36 | Maintainability | Upgrade | Rehearse migration and rollback on a masked production-sized copy before each release. |
| NFR-37 | Maintainability | Contracts | Require passing replay and amount mismatch tests for every provider adapter. |
| NFR-38 | Deployment | Profiles | Install cloud and on-premises pilots from pinned images without embedded credentials. |
| NFR-39 | Supportability | Trace | Trace any sampled callback to its settlement decision within five minutes using a correlation reference. |

## Security requirements

| SEC ID | Category | Attribute | Measurable Requirement Specification |
|---|---|---|---|
| SEC-01 | Authorization | Operator isolation | Deny every cross-tenant request in the automated access suite. |
| SEC-02 | Authorization | Branch access | Reject a removed assignment on the next protected request. |
| SEC-03 | Authorization | Detailer scope | Show assigned work and relevant condition evidence only. Exclude customer phone and payment details. |
| SEC-04 | Authorization | Independent approval | Reject self-approval of refunds, credits and material corrections. |
| SEC-05 | Authorization | Collection | Verify the active collector and release decision on the server for every handover. |
| SEC-06 | Authorization | Report access | Deny downloads outside the currently allowed branch set. |
| SEC-07 | Authentication | Privileged users | Require a second factor on each privileged sign-in. |
| SEC-08 | Authentication | Idle session | Proposed tablet lock after five minutes of inactivity with fresh authentication. |
| SEC-09 | Authentication | Disabled devices | Deny protected actions from revoked devices immediately after server revocation. |
| SEC-10 | Authentication | Service identities | Reject interactive sign-in by integration accounts. |
| SEC-11 | Integrity | Estimate | Reject any amount inconsistent with the accepted server revision. |
| SEC-12 | Integrity | Replay | Return conflict for a changed body under a previously used operation key. |
| SEC-13 | Integrity | Attachment | Validate allowed type, size and ownership before exposing uploaded files. |
| SEC-14 | Payment | Authenticity | Require a trusted confirmation for every electronic receipt. |
| SEC-15 | Payment | Card data | Exclude raw payment credentials from storage, logs and exports. |
| SEC-16 | Payment | Refund | Validate refundable balance again under lock before payout. |
| SEC-17 | Payment | Mismatch | Route every amount or currency mismatch to review without reducing the balance. |
| SEC-18 | Privacy | Lobby | Show no names, phone numbers or plates on public displays. |
| SEC-19 | Privacy | Photo access | Require short-lived scoped retrieval and invalidate access after permission withdrawal. |
| SEC-20 | Privacy | Marketing | Recheck the exact promotion channel and purpose before every dispatch. |
| SEC-21 | Privacy | Retention | Exclude all held incident evidence from routine deletion tests. |
| SEC-22 | Storage | Transport | Reject unencrypted external access to staff and evidence endpoints. |
| SEC-23 | Storage | Secrets | Verify replacement of provider credentials without exposing values to clients. |
| SEC-24 | Storage | Backup | Encrypt backup objects and test access denial for ordinary staff. |
| SEC-25 | Auditability | History | Retain actor, branch, time, target, reason and outcome for all controlled exceptions. |
| SEC-26 | Auditability | Immutability | Deny modification or deletion of posted audit events by operational accounts. |
| SEC-27 | Auditability | Logging | Require zero synthetic customer contacts or access tokens in application log scans. |

## Status transitions (all)

| Document table | Module | Allowed transitions |
|---|---|---|
| allocations | M04 Bays and equipment | held → confirmed → released; held → expired; held → released |
| bookings | M05 Bookings and walk-in queue | held → confirmed → arrived; confirmed → cancelled; held → expired; confirmed → missed |
| tickets | M05 Bookings and walk-in queue | waiting → called → admitted; waiting → withdrawn |
| estimates | M06 Intake and key custody | draft → submitted → accepted; submitted → declined; submitted → expired |
| jobs | M07 Wash and detailing operations | open → active → checking → ready → collected; checking → rework → checking; open → cancelled; active → cancelled |
| stages | M07 Wash and detailing operations | planned → active → completed; active → paused → active; planned → cancelled |
| changes | M07 Wash and detailing operations | draft → submitted → approved; submitted → declined |
| reworks | M08 Quality and collection | open → closed |
| handovers | M08 Quality and collection | draft → verified → released |
| incidents | M08 Quality and collection | open → resolved |
| receipts | M09 Consumables and purchasing | draft → posted → reversed |
| memberships | M10 Memberships and rewards | pending → active → suspended; suspended → active; active → expired |
| redemptions | M10 Memberships and rewards | reserved → committed; reserved → released |
| invoices | M11 Billing and checkout | draft → issued → settled; issued → voided |
| credits | M11 Billing and checkout | draft → approved → posted |
| payments | M12 Payments and reconciliation | draft → submitted → verified → applied; submitted → uncertain → verified; submitted → failed; uncertain → failed |
| refunds | M12 Payments and reconciliation | draft → approved → submitted → paid; submitted → uncertain → paid; uncertain → failed |
| shifts | M12 Payments and reconciliation | open → closed |
| statements | M13 Fleet accounts | draft → issued → partial → settled; issued → settled |
| incentives | M14 Staff scheduling and incentives | draft → approved → reversed |

## Report logic

| Report ID | Formulas and logic | Source tables | Permission | Grouping and totals | Currency treatment |
|---|---|---|---|---|---|
| RPT-01 | Sum issued nonvoid net lines less posted credits by local issue and credit dates. Exclude unused deposits. | invoices, credits | bil.invoices:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-02 | Count one package header per sold bundle. Keep separately approved extras distinct. | lines, invoices | bil.lines:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-03 | Divide actual occupied minutes by staffed minutes less merged closures. Show cleanup separately and flag overlap with closures. | allocations, bays, outages, stage_events | bay.allocations:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-04 | Measure arrival to first call for called tickets. List uncalled separately. | tickets | bkg.tickets:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-05 | Count distinct bookings by latest state at cutoff and scheduled service date. | bookings | bkg.bookings:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-06 | Compare final ready time with last accepted promise and show original promise separately. | jobs, handovers | job.jobs:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-07 | List active and paused stages with current bay and elapsed time. | stages, jobs, allocations | job.stages:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-08 | Divide jobs passing their first final inspection by jobs with a first final inspection in period. | checks, reworks | qac.checks:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-09 | Sum corrective material costs and approved corrective minutes by original job without repricing the invoice. | reworks, movements, time_entries | qac.reworks:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-10 | Select last accepted event per active tag and visit excluding returned tags. | key_events, inspections | int.key_events:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-11 | Count unresolved incidents by zone and owner. Restrict evidence links to case reviewers. | incidents, jobs | qac.incidents:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-12 | Opening plus signed movements equals closing. Compare actual consumption with revision-specific standard. | movements, products, receipts | inv.movements:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-13 | Deduct earned allocations for committed uses from confirmed plan proceeds. Show expired unresolved balances separately. | memberships, redemptions, plans | mem.memberships:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-14 | Count distinct identified customers with at least two collected jobs in the interval. Exclude unidentified guests. | customers, jobs, handovers | crm.customers:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-15 | Group confirmed receipts less paid refunds by settlement method. Exclude application of earlier deposits from new receipts. | payments, refunds, shifts | pay.payments:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-16 | Subtract allocated payments from issued statement totals and bucket by days past contractual due date. | statements, accounts | flt.statements:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-17 | Sum approved accruals and reversing entries by worker, settlement and policy revision. | incentives, assignments | hr.incentives:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-18 | Deduct actual materials, approved direct labor and incentives from net service revenue excluding tax and overhead. | jobs, movements, time_entries, invoices, credits, incentives | job.jobs:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-19 | Count unresolved events and retries older than the configured threshold. | events, messages | gov.events:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |

## Navigation groups

| Navigation group | Screens |
|---|---|
| Branch administration > Branches | Branch administration > Branches (UI-IAM-01) |
| Branch administration > Users | Branch administration > Users (UI-IAM-02) |
| Branch administration > Grants | Branch administration > Grants (UI-IAM-03) |
| Branch administration > Terminals | Branch administration > Terminals (UI-IAM-04) |
| Customers and vehicles > Customers | Customers and vehicles > Customers (UI-CRM-01) |
| Customers and vehicles > Vehicles | Customers and vehicles > Vehicles (UI-CRM-02) |
| Customers and vehicles > Custodians | Customers and vehicles > Custodians (UI-CRM-03) |
| Customers and vehicles > Consents | Customers and vehicles > Consents (UI-CRM-04) |
| Services and pricing > Services | Services and pricing > Services (UI-CAT-01) |
| Services and pricing > Packages | Services and pricing > Packages (UI-CAT-02) |
| Services and pricing > Rates | Services and pricing > Rates (UI-CAT-03) |
| Services and pricing > Promotions | Services and pricing > Promotions (UI-CAT-04) |
| Bays and equipment > Bays | Bays and equipment > Bays (UI-BAY-01) |
| Bays and equipment > Allocations | Bays and equipment > Allocations (UI-BAY-02) |
| Bays and equipment > Equipment | Bays and equipment > Equipment (UI-BAY-03) |
| Bays and equipment > Outages | Bays and equipment > Outages (UI-BAY-04) |
| Bookings and walk-in queue > Bookings | Bookings and walk-in queue > Bookings (UI-BKG-01) |
| Bookings and walk-in queue > Tickets | Bookings and walk-in queue > Tickets (UI-BKG-02) |
| Bookings and walk-in queue > Waitlist | Bookings and walk-in queue > Waitlist (UI-BKG-03) |
| Bookings and walk-in queue > Reminders | Bookings and walk-in queue > Reminders (UI-BKG-04) |
| Intake and key custody > Inspections | Intake and key custody > Inspections (UI-INT-01) |
| Intake and key custody > Photos | Intake and key custody > Photos (UI-INT-02) |
| Intake and key custody > Key events | Intake and key custody > Key events (UI-INT-03) |
| Intake and key custody > Estimates | Intake and key custody > Estimates (UI-INT-04) |
| Wash and detailing operations > Jobs | Wash and detailing operations > Jobs (UI-JOB-01) |
| Wash and detailing operations > Stages | Wash and detailing operations > Stages (UI-JOB-02) |
| Wash and detailing operations > Changes | Wash and detailing operations > Changes (UI-JOB-03) |
| Wash and detailing operations > Stage events | Wash and detailing operations > Stage events (UI-JOB-04) |
| Quality and collection > Checks | Quality and collection > Checks (UI-QAC-01) |
| Quality and collection > Reworks | Quality and collection > Reworks (UI-QAC-02) |
| Quality and collection > Handovers | Quality and collection > Handovers (UI-QAC-03) |
| Quality and collection > Incidents | Quality and collection > Incidents (UI-QAC-04) |
| Consumables and purchasing > Products | Consumables and purchasing > Products (UI-INV-01) |
| Consumables and purchasing > Receipts | Consumables and purchasing > Receipts (UI-INV-02) |
| Consumables and purchasing > Standards | Consumables and purchasing > Standards (UI-INV-03) |
| Consumables and purchasing > Movements | Consumables and purchasing > Movements (UI-INV-04) |
| Memberships and rewards > Plans | Memberships and rewards > Plans (UI-MEM-01) |
| Memberships and rewards > Memberships | Memberships and rewards > Memberships (UI-MEM-02) |
| Memberships and rewards > Redemptions | Memberships and rewards > Redemptions (UI-MEM-03) |
| Memberships and rewards > Points | Memberships and rewards > Points (UI-MEM-04) |
| Billing and checkout > Invoices | Billing and checkout > Invoices (UI-BIL-01) |
| Billing and checkout > Lines | Billing and checkout > Lines (UI-BIL-02) |
| Billing and checkout > Credits | Billing and checkout > Credits (UI-BIL-03) |
| Billing and checkout > Documents | Billing and checkout > Documents (UI-BIL-04) |
| Payments and reconciliation > Payments | Payments and reconciliation > Payments (UI-PAY-01) |
| Payments and reconciliation > Refunds | Payments and reconciliation > Refunds (UI-PAY-02) |
| Payments and reconciliation > Shifts | Payments and reconciliation > Shifts (UI-PAY-03) |
| Payments and reconciliation > Journals | Payments and reconciliation > Journals (UI-PAY-04) |
| Fleet accounts > Accounts | Fleet accounts > Accounts (UI-FLT-01) |
| Fleet accounts > Fleet units | Fleet accounts > Fleet units (UI-FLT-02) |
| Fleet accounts > Authorizations | Fleet accounts > Authorizations (UI-FLT-03) |
| Fleet accounts > Statements | Fleet accounts > Statements (UI-FLT-04) |
| Staff scheduling and incentives > Rosters | Staff scheduling and incentives > Rosters (UI-HR-01) |
| Staff scheduling and incentives > Assignments | Staff scheduling and incentives > Assignments (UI-HR-02) |
| Staff scheduling and incentives > Time entries | Staff scheduling and incentives > Time entries (UI-HR-03) |
| Staff scheduling and incentives > Incentives | Staff scheduling and incentives > Incentives (UI-HR-04) |
| Reporting and integrations > Reports | Reporting and integrations > Reports (UI-GOV-01) |
| Reporting and integrations > Messages | Reporting and integrations > Messages (UI-GOV-02) |
| Reporting and integrations > Events | Reporting and integrations > Events (UI-GOV-03) |
| Reporting and integrations > Audits | Reporting and integrations > Audits (UI-GOV-04) |
| Login | Login (UI-AUT-01) |
| Bookings and walk-in queue > Arrival desk | Bookings and walk-in queue > Arrival desk (UI-BKG-05) |
| Intake and key custody > Condition review | Intake and key custody > Condition review (UI-INT-05) |
| Wash and detailing operations > Live production board | Wash and detailing operations > Live production board (UI-JOB-05) |
| Quality and collection > Collection desk | Quality and collection > Collection desk (UI-QAC-05) |
| Billing and checkout > Checkout | Billing and checkout > Checkout (UI-BIL-05) |
| Reporting and integrations > Branch performance | Reporting and integrations > Branch performance (UI-GOV-05) |

## Screen inventory / sitemap

| Screen ID | Module | Sidebar path | Route |
|---|---|---|---|
| UI-IAM-01 | M01 Branch administration | Branch administration > Branches | /iam/branches |
| UI-IAM-02 | M01 Branch administration | Branch administration > Users | /iam/users |
| UI-IAM-03 | M01 Branch administration | Branch administration > Grants | /iam/grants |
| UI-IAM-04 | M01 Branch administration | Branch administration > Terminals | /iam/terminals |
| UI-CRM-01 | M02 Customers and vehicles | Customers and vehicles > Customers | /crm/customers |
| UI-CRM-02 | M02 Customers and vehicles | Customers and vehicles > Vehicles | /crm/vehicles |
| UI-CRM-03 | M02 Customers and vehicles | Customers and vehicles > Custodians | /crm/custodians |
| UI-CRM-04 | M02 Customers and vehicles | Customers and vehicles > Consents | /crm/consents |
| UI-CAT-01 | M03 Services and pricing | Services and pricing > Services | /cat/services |
| UI-CAT-02 | M03 Services and pricing | Services and pricing > Packages | /cat/packages |
| UI-CAT-03 | M03 Services and pricing | Services and pricing > Rates | /cat/rates |
| UI-CAT-04 | M03 Services and pricing | Services and pricing > Promotions | /cat/promotions |
| UI-BAY-01 | M04 Bays and equipment | Bays and equipment > Bays | /bay/bays |
| UI-BAY-02 | M04 Bays and equipment | Bays and equipment > Allocations | /bay/allocations |
| UI-BAY-03 | M04 Bays and equipment | Bays and equipment > Equipment | /bay/equipment |
| UI-BAY-04 | M04 Bays and equipment | Bays and equipment > Outages | /bay/outages |
| UI-BKG-01 | M05 Bookings and walk-in queue | Bookings and walk-in queue > Bookings | /bkg/bookings |
| UI-BKG-02 | M05 Bookings and walk-in queue | Bookings and walk-in queue > Tickets | /bkg/tickets |
| UI-BKG-03 | M05 Bookings and walk-in queue | Bookings and walk-in queue > Waitlist | /bkg/waitlist |
| UI-BKG-04 | M05 Bookings and walk-in queue | Bookings and walk-in queue > Reminders | /bkg/reminders |
| UI-INT-01 | M06 Intake and key custody | Intake and key custody > Inspections | /int/inspections |
| UI-INT-02 | M06 Intake and key custody | Intake and key custody > Photos | /int/photos |
| UI-INT-03 | M06 Intake and key custody | Intake and key custody > Key events | /int/key-events |
| UI-INT-04 | M06 Intake and key custody | Intake and key custody > Estimates | /int/estimates |
| UI-JOB-01 | M07 Wash and detailing operations | Wash and detailing operations > Jobs | /job/jobs |
| UI-JOB-02 | M07 Wash and detailing operations | Wash and detailing operations > Stages | /job/stages |
| UI-JOB-03 | M07 Wash and detailing operations | Wash and detailing operations > Changes | /job/changes |
| UI-JOB-04 | M07 Wash and detailing operations | Wash and detailing operations > Stage events | /job/stage-events |
| UI-QAC-01 | M08 Quality and collection | Quality and collection > Checks | /qac/checks |
| UI-QAC-02 | M08 Quality and collection | Quality and collection > Reworks | /qac/reworks |
| UI-QAC-03 | M08 Quality and collection | Quality and collection > Handovers | /qac/handovers |
| UI-QAC-04 | M08 Quality and collection | Quality and collection > Incidents | /qac/incidents |
| UI-INV-01 | M09 Consumables and purchasing | Consumables and purchasing > Products | /inv/products |
| UI-INV-02 | M09 Consumables and purchasing | Consumables and purchasing > Receipts | /inv/receipts |
| UI-INV-03 | M09 Consumables and purchasing | Consumables and purchasing > Standards | /inv/standards |
| UI-INV-04 | M09 Consumables and purchasing | Consumables and purchasing > Movements | /inv/movements |
| UI-MEM-01 | M10 Memberships and rewards | Memberships and rewards > Plans | /mem/plans |
| UI-MEM-02 | M10 Memberships and rewards | Memberships and rewards > Memberships | /mem/memberships |
| UI-MEM-03 | M10 Memberships and rewards | Memberships and rewards > Redemptions | /mem/redemptions |
| UI-MEM-04 | M10 Memberships and rewards | Memberships and rewards > Points | /mem/points |
| UI-BIL-01 | M11 Billing and checkout | Billing and checkout > Invoices | /bil/invoices |
| UI-BIL-02 | M11 Billing and checkout | Billing and checkout > Lines | /bil/lines |
| UI-BIL-03 | M11 Billing and checkout | Billing and checkout > Credits | /bil/credits |
| UI-BIL-04 | M11 Billing and checkout | Billing and checkout > Documents | /bil/documents |
| UI-PAY-01 | M12 Payments and reconciliation | Payments and reconciliation > Payments | /pay/payments |
| UI-PAY-02 | M12 Payments and reconciliation | Payments and reconciliation > Refunds | /pay/refunds |
| UI-PAY-03 | M12 Payments and reconciliation | Payments and reconciliation > Shifts | /pay/shifts |
| UI-PAY-04 | M12 Payments and reconciliation | Payments and reconciliation > Journals | /pay/journals |
| UI-FLT-01 | M13 Fleet accounts | Fleet accounts > Accounts | /flt/accounts |
| UI-FLT-02 | M13 Fleet accounts | Fleet accounts > Fleet units | /flt/fleet-units |
| UI-FLT-03 | M13 Fleet accounts | Fleet accounts > Authorizations | /flt/authorizations |
| UI-FLT-04 | M13 Fleet accounts | Fleet accounts > Statements | /flt/statements |
| UI-HR-01 | M14 Staff scheduling and incentives | Staff scheduling and incentives > Rosters | /hr/rosters |
| UI-HR-02 | M14 Staff scheduling and incentives | Staff scheduling and incentives > Assignments | /hr/assignments |
| UI-HR-03 | M14 Staff scheduling and incentives | Staff scheduling and incentives > Time entries | /hr/time-entries |
| UI-HR-04 | M14 Staff scheduling and incentives | Staff scheduling and incentives > Incentives | /hr/incentives |
| UI-GOV-01 | M15 Reporting and integrations | Reporting and integrations > Reports | /gov/reports |
| UI-GOV-02 | M15 Reporting and integrations | Reporting and integrations > Messages | /gov/messages |
| UI-GOV-03 | M15 Reporting and integrations | Reporting and integrations > Events | /gov/events |
| UI-GOV-04 | M15 Reporting and integrations | Reporting and integrations > Audits | /gov/audits |
| UI-AUT-01 | M01 Branch administration | Login | /login |
| UI-BKG-05 | M05 Bookings and walk-in queue | Bookings and walk-in queue > Arrival desk | /bkg/workspace |
| UI-INT-05 | M06 Intake and key custody | Intake and key custody > Condition review | /int/workspace |
| UI-JOB-05 | M07 Wash and detailing operations | Wash and detailing operations > Live production board | /job/workspace |
| UI-QAC-05 | M08 Quality and collection | Quality and collection > Collection desk | /qac/workspace |
| UI-BIL-05 | M11 Billing and checkout | Billing and checkout > Checkout | /bil/workspace |
| UI-GOV-05 | M15 Reporting and integrations | Reporting and integrations > Branch performance | /gov/workspace |

## Workflows

### 13.1 WF-01 Book, wash and return a vehicle
| Element | Specification |
|---|---|
| Actors | Adviser, lead, detailer, inspector, cashier |
| Preconditions | PP01 rates and bays published |
| Trigger | Chan Lina requests an SUV wash and interior detail |
| Main flow | (1) Hold W1 and D1 (2) Confirm B17 and USD 5 deposit (3) Admit Q17 and inspect V17 (4) Log key K17 and accept USD 27 (5) Complete wash and interior stages (6) Pass final review (7) Apply deposit and collect USD 22 (8) Verify collector and return key |
| Alternative flows | (A1) A walk-in starts with an available queue ticket |
| Exceptions | (E1) A failed inspection prevents ready status and release |
| Document statuses | bookings: held → confirmed → arrived; confirmed → cancelled; held → expired; confirmed → missed; tickets: waiting → called → admitted; waiting → withdrawn; estimates: draft → submitted → accepted; submitted → declined; submitted → expired; jobs: open → active → checking → ready → collected; checking → rework → checking; open → cancelled; active → cancelled; stages: planned → active → completed; active → paused → active; planned → cancelled; invoices: draft → issued → settled; issued → voided; payments: draft → submitted → verified → applied; submitted → uncertain → verified; submitted → failed; uncertain → failed; handovers: draft → verified → released |
| Approval gates | A failed inspection prevents ready status and release |
| Database changes | bookings, tickets, inspections, key_events, estimates, jobs, stages, checks, invoices, payments, handovers |
| Operational and financial effect | One completed job and one settled USD 27 invoice |
| Related functional requirements | FR-034, FR-036, FR-043, FR-047, FR-049, FR-052, FR-054, FR-061, FR-065, FR-069, FR-088, FR-096 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | One completed job and one settled USD 27 invoice. A failed inspection prevents ready status and release. |

### 13.2 WF-02 Fit a walk-in
| Element | Specification |
|---|---|
| Actors | Adviser and lead |
| Preconditions | Confirmed schedule available |
| Trigger | Unbooked vehicle arrives |
| Main flow | (1) Identify vehicle (2) Estimate required intervals (3) Compare gaps with cleanup buffers (4) Offer a feasible start (5) Issue queue token |
| Alternative flows | (A1) Offer the waitlist when no gap fits |
| Exceptions | (E1) Never displace an existing confirmation without rescheduling |
| Document statuses | allocations: held → confirmed → released; held → expired; held → released; tickets: waiting → called → admitted; waiting → withdrawn |
| Approval gates | Never displace an existing confirmation without rescheduling |
| Database changes | vehicles, allocations, waitlist, tickets |
| Operational and financial effect | The customer receives a feasible time or a waiting request |
| Related functional requirements | FR-011, FR-027, FR-033, FR-036, FR-038 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | The customer receives a feasible time or a waiting request. Never displace an existing confirmation without rescheduling. |

### 13.3 WF-03 Move an appointment
| Element | Specification |
|---|---|
| Actors | Adviser |
| Preconditions | B17 confirmed |
| Trigger | Customer requests a later slot |
| Main flow | (1) Find all required intervals (2) Lock original and proposed allocations (3) Replace schedule atomically (4) Update promise (5) Regenerate reminder |
| Alternative flows | (A1) Keep the same booking and deposit reference |
| Exceptions | (E1) A failed target lock preserves the old schedule |
| Document statuses | bookings: held → confirmed → arrived; confirmed → cancelled; held → expired; confirmed → missed; allocations: held → confirmed → released; held → expired; held → released; payments: draft → submitted → verified → applied; submitted → uncertain → verified; submitted → failed; uncertain → failed |
| Approval gates | A failed target lock preserves the old schedule |
| Database changes | bookings, allocations, reminders, payments |
| Operational and financial effect | Only the newest reminder is active |
| Related functional requirements | FR-027, FR-033, FR-034, FR-040, FR-096 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Only the newest reminder is active. A failed target lock preserves the old schedule. |

### 13.4 WF-04 Handle a no-show
| Element | Specification |
|---|---|
| Actors | Adviser and manager |
| Preconditions | Arrival window expired |
| Trigger | Customer did not arrive |
| Main flow | (1) Check grace rule (2) Record missed status (3) Release unused bays (4) Review deposit terms (5) Offer capacity to waitlist |
| Alternative flows | (A1) An approved reschedule carries funds forward |
| Exceptions | (E1) An unclear deposit rule requires manager review |
| Document statuses | bookings: held → confirmed → arrived; confirmed → cancelled; held → expired; confirmed → missed; allocations: held → confirmed → released; held → expired; held → released; payments: draft → submitted → verified → applied; submitted → uncertain → verified; submitted → failed; uncertain → failed |
| Approval gates | An unclear deposit rule requires manager review |
| Database changes | bookings, allocations, payments, waitlist |
| Operational and financial effect | Capacity returns without automatic forfeiture |
| Related functional requirements | FR-027, FR-033, FR-034, FR-038, FR-096 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Capacity returns without automatic forfeiture. An unclear deposit rule requires manager review. |

### 13.5 WF-05 Inspect and accept custody
| Element | Specification |
|---|---|
| Actors | Adviser and customer |
| Preconditions | Vehicle present |
| Trigger | Customer hands over key |
| Main flow | (1) Confirm vehicle and collector (2) Map existing marks (3) Record photo permission (4) Log belongings (5) Capture acknowledgment (6) Assign custody tag |
| Alternative flows | (A1) Use a written condition map when photos are declined |
| Exceptions | (E1) An active tag collision stops key assignment |
| Document statuses | Append a dated event and reconcile the source balance. |
| Approval gates | An active tag collision stops key assignment |
| Database changes | vehicles, consents, inspections, photos, key_events |
| Operational and financial effect | Intake evidence links to the same visit |
| Related functional requirements | FR-011, FR-015, FR-043, FR-045, FR-047 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Intake evidence links to the same visit. An active tag collision stops key assignment. |

### 13.6 WF-06 Approve revised scope
| Element | Specification |
|---|---|
| Actors | Adviser and lead |
| Preconditions | J17 active |
| Trigger | Customer requests additional work |
| Main flow | (1) Draft a new revision (2) Price only the delta (3) Check bay availability (4) Present USD 35 and new promise (5) Capture acceptance (6) Add stage |
| Alternative flows | (A1) Keep original scope when declined |
| Exceptions | (E1) An expired decision cannot authorize the extra |
| Document statuses | jobs: open → active → checking → ready → collected; checking → rework → checking; open → cancelled; active → cancelled; changes: draft → submitted → approved; submitted → declined; estimates: draft → submitted → accepted; submitted → declined; submitted → expired; allocations: held → confirmed → released; held → expired; held → released; stages: planned → active → completed; active → paused → active; planned → cancelled |
| Approval gates | An expired decision cannot authorize the extra |
| Database changes | jobs, changes, estimates, allocations, stages |
| Operational and financial effect | Only the accepted revision becomes billable |
| Related functional requirements | FR-027, FR-033, FR-049, FR-052, FR-054, FR-056 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Only the accepted revision becomes billable. An expired decision cannot authorize the extra. |

### 13.7 WF-07 Coordinate occupied bays
| Element | Specification |
|---|---|
| Actors | Lead and detailer |
| Preconditions | Stages assigned |
| Trigger | W1 stage finishes |
| Main flow | (1) Record completion (2) Move vehicle to D1 (3) Block W1 for cleanup (4) Confirm D1 assignment (5) Start interior work (6) Update estimated finish |
| Alternative flows | (A1) Pause stage while vehicle remains inside |
| Exceptions | (E1) An unavailable destination must not appear occupied by this job |
| Document statuses | stages: planned → active → completed; active → paused → active; planned → cancelled; allocations: held → confirmed → released; held → expired; held → released |
| Approval gates | An unavailable destination must not appear occupied by this job |
| Database changes | stages, allocations, assignments, stage_events |
| Operational and financial effect | W1 remains unavailable until 09:40 |
| Related functional requirements | FR-027, FR-033, FR-054, FR-058, FR-115 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | W1 remains unavailable until 09:40. An unavailable destination must not appear occupied by this job. |

### 13.8 WF-08 Recover from equipment outage
| Element | Specification |
|---|---|
| Actors | Manager and lead |
| Preconditions | Extractor allocated |
| Trigger | Extractor withdrawn |
| Main flow | (1) Record outage (2) Find affected stages (3) Pause active work (4) Seek compatible replacement (5) Update promise and notify |
| Alternative flows | (A1) Reschedule with recorded customer acknowledgment |
| Exceptions | (E1) A closed interval alone cannot restore an uncleared asset |
| Document statuses | allocations: held → confirmed → released; held → expired; held → released |
| Approval gates | A closed interval alone cannot restore an uncleared asset |
| Database changes | equipment, outages, allocations, stage_events, messages |
| Operational and financial effect | Affected reservations remain traceable |
| Related functional requirements | FR-027, FR-029, FR-031, FR-033, FR-058, FR-123 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Affected reservations remain traceable. A closed interval alone cannot restore an uncleared asset. |

### 13.9 WF-09 Record consumables
| Element | Specification |
|---|---|
| Actors | Inventory controller and detailer |
| Preconditions | Receipt D17 posted |
| Trigger | Stage uses stock |
| Main flow | (1) Check batch (2) Record 120 mL (3) Link stage and cost (4) Compare standard (5) Record 20 mL correction use separately |
| Alternative flows | (A1) Return unused quantities with an approved reference |
| Exceptions | (E1) Insufficient stock rejects routine issue |
| Document statuses | receipts: draft → posted → reversed; stages: planned → active → completed; active → paused → active; planned → cancelled |
| Approval gates | Insufficient stock rejects routine issue |
| Database changes | receipts, standards, movements, stages |
| Operational and financial effect | Actual usage totals 140 mL |
| Related functional requirements | FR-054, FR-072, FR-074, FR-076, FR-078 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Actual usage totals 140 mL. Insufficient stock rejects routine issue. |

### 13.10 WF-10 Inspect and rework
| Element | Specification |
|---|---|
| Actors | Inspector and production lead |
| Preconditions | All original stages completed |
| Trigger | Interior check fails |
| Main flow | (1) Record failed area (2) Open correction (3) Assign detailer (4) Record time and materials (5) Recheck (6) Approve readiness |
| Alternative flows | (A1) Repeat the correction if another check fails |
| Exceptions | (E1) Open mandatory corrections block collection |
| Document statuses | reworks: open → closed; stages: planned → active → completed; active → paused → active; planned → cancelled; jobs: open → active → checking → ready → collected; checking → rework → checking; open → cancelled; active → cancelled |
| Approval gates | Open mandatory corrections block collection |
| Database changes | checks, reworks, stages, movements, jobs |
| Operational and financial effect | Corrective work adds cost but no customer charge |
| Related functional requirements | FR-052, FR-054, FR-061, FR-063, FR-076, FR-078 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Corrective work adds cost but no customer charge. Open mandatory corrections block collection. |

### 13.11 WF-11 Settle a split invoice
| Element | Specification |
|---|---|
| Actors | Cashier |
| Preconditions | Accepted work and issued I17 |
| Trigger | Customer pays balance |
| Main flow | (1) Validate deposit (2) Apply USD 5 (3) Record USD 10 cash (4) Confirm USD 12 QR (5) Commit receipt (6) Reconcile shift |
| Alternative flows | (A1) Accept equivalent KHR at locked rate |
| Exceptions | (E1) An unverified screenshot cannot settle an invoice |
| Document statuses | invoices: draft → issued → settled; issued → voided; payments: draft → submitted → verified → applied; submitted → uncertain → verified; submitted → failed; uncertain → failed; shifts: open → closed |
| Approval gates | An unverified screenshot cannot settle an invoice |
| Database changes | invoices, lines, payments, events, documents, shifts |
| Operational and financial effect | USD 27 is fully allocated |
| Related functional requirements | FR-088, FR-090, FR-094, FR-096, FR-100, FR-125 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | USD 27 is fully allocated. An unverified screenshot cannot settle an invoice. |

### 13.12 WF-12 Return the vehicle
| Element | Specification |
|---|---|
| Actors | Inspector and adviser |
| Preconditions | Final check passed |
| Trigger | Collector presents ticket |
| Main flow | (1) Verify authority and vehicle (2) Compare condition (3) Confirm account clearance (4) Confirm key holder (5) Release vehicle and log return together |
| Alternative flows | (A1) Manager documents a permitted collection exception |
| Exceptions | (E1) A revoked collector or an unresolved release hold prevents release |
| Document statuses | handovers: draft → verified → released; incidents: open → resolved |
| Approval gates | A revoked collector or an unresolved release hold prevents release |
| Database changes | custodians, checks, handovers, key_events, incidents |
| Operational and financial effect | One collection event ends custody |
| Related functional requirements | FR-013, FR-047, FR-061, FR-065, FR-067, FR-069 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | One collection event ends custody. A revoked collector or an unresolved release hold prevents release. |

### 13.13 WF-13 Investigate reported damage
| Element | Specification |
|---|---|
| Actors | Manager and inspector |
| Preconditions | Intake evidence available |
| Trigger | Customer disputes a mark |
| Main flow | (1) Log affected zone (2) Preserve evidence (3) Compare intake and completion records (4) Record review decision (5) Authorize resolution (6) Close case |
| Alternative flows | (A1) Obtain written observations when images are absent |
| Exceptions | (E1) A disputed image cannot be erased by scheduled retention |
| Document statuses | incidents: open → resolved |
| Approval gates | A disputed image cannot be erased by scheduled retention |
| Database changes | incidents, inspections, photos, audits |
| Operational and financial effect | Evidence and decisions remain linked |
| Related functional requirements | FR-043, FR-045, FR-067, FR-127 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Evidence and decisions remain linked. A disputed image cannot be erased by scheduled retention. |

### 13.14 WF-14 Redeem a prepaid wash
| Element | Specification |
|---|---|
| Actors | Adviser and cashier |
| Preconditions | Paid plan active |
| Trigger | Member requests a wash |
| Main flow | (1) Verify vehicle restriction (2) Lock remaining uses (3) Reserve one benefit (4) Complete eligible stage (5) Commit redemption (6) Release deferred income |
| Alternative flows | (A1) Bill uncovered extras separately |
| Exceptions | (E1) Abandoned reservations release once without earning revenue |
| Document statuses | memberships: pending → active → suspended; suspended → active; active → expired; redemptions: reserved → committed; reserved → released; stages: planned → active → completed; active → paused → active; planned → cancelled |
| Approval gates | Abandoned reservations release once without earning revenue |
| Database changes | plans, memberships, redemptions, stages, journals |
| Operational and financial effect | Five uses become four and USD 8 is recognized |
| Related functional requirements | FR-054, FR-079, FR-081, FR-083, FR-102 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Five uses become four and USD 8 is recognized. Abandoned reservations release once without earning revenue. |

### 13.15 WF-15 Bill fleet work
| Element | Specification |
|---|---|
| Actors | Finance officer and adviser |
| Preconditions | Approved business account |
| Trigger | Enrolled vehicle arrives |
| Main flow | (1) Verify enrollment (2) Check remaining limit (3) Record scope authority (4) Complete and invoice service (5) Issue monthly statement (6) Allocate payment |
| Alternative flows | (A1) Collect excluded extras from the driver separately |
| Exceptions | (E1) Over-limit work requires fresh authorization or immediate payment |
| Document statuses | invoices: draft → issued → settled; issued → voided; statements: draft → issued → partial → settled; issued → settled |
| Approval gates | Over-limit work requires fresh authorization or immediate payment |
| Database changes | accounts, fleet_units, authorizations, invoices, statements |
| Operational and financial effect | A USD 60 receipt against USD 81 leaves USD 21 |
| Related functional requirements | FR-088, FR-105, FR-107, FR-109, FR-111 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | A USD 60 receipt against USD 81 leaves USD 21. Over-limit work requires fresh authorization or immediate payment. |

### 13.16 WF-16 Correct a settled invoice
| Element | Specification |
|---|---|
| Actors | Cashier, manager and finance officer |
| Preconditions | I17 settled |
| Trigger | USD 5 adjustment requested |
| Main flow | (1) Validate original net line (2) Obtain independent approval (3) Post credit (4) Submit refund (5) Confirm outcome (6) Adjust points and incentives |
| Alternative flows | (A1) Queue uncertain provider response for investigation |
| Exceptions | (E1) A replay cannot pay twice |
| Document statuses | credits: draft → approved → posted; refunds: draft → approved → submitted → paid; submitted → uncertain → paid; uncertain → failed; incentives: draft → approved → reversed |
| Approval gates | A replay cannot pay twice |
| Database changes | credits, refunds, points, incentives, journals |
| Operational and financial effect | Net retained revenue becomes USD 22 |
| Related functional requirements | FR-085, FR-092, FR-098, FR-102, FR-119 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Net retained revenue becomes USD 22. A replay cannot pay twice. |

### 13.17 WF-17 Close the branch
| Element | Specification |
|---|---|
| Actors | Cashier and manager |
| Preconditions | Shift trading ends |
| Trigger | Cashier submits count |
| Main flow | (1) Freeze drawer activity (2) Compare tender totals (3) Record shortage (4) Review outstanding keys and paused jobs (5) Approve variance (6) Export balanced batch |
| Alternative flows | (A1) Assign remaining jobs to the next shift |
| Exceptions | (E1) Unexplained cash variance prevents final close |
| Document statuses | shifts: open → closed; payments: draft → submitted → verified → applied; submitted → uncertain → verified; submitted → failed; uncertain → failed; jobs: open → active → checking → ready → collected; checking → rework → checking; open → cancelled; active → cancelled |
| Approval gates | Unexplained cash variance prevents final close |
| Database changes | shifts, payments, key_events, jobs, journals |
| Operational and financial effect | A USD 1 shortage is visible to finance |
| Related functional requirements | FR-047, FR-052, FR-096, FR-100, FR-102 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | A USD 1 shortage is visible to finance. Unexplained cash variance prevents final close. |

## Acceptance criteria not tied to one module

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-NFR-01 | Performance: Concurrent users | NFR-01 | Proposed pilot with 60 staff sessions at five branches for 30 minutes and under 0.5% server errors. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-02 | Performance: Large dataset handling | NFR-02 | With 100,000 vehicles and 500,000 jobs, retrieve exact branch-scoped plate matches within 1 second at p95. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-03 | Performance: Availability | NFR-03 | Return a seven-day schedule for 12 bays in under 2 seconds at p95. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-04 | Performance: Queue | NFR-04 | Show new arrival tokens within 3 seconds at p95 on the branch display. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-05 | Performance: Checkout | NFR-05 | Post a ten-line cash invoice within 2 seconds at p95 excluding printing. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-06 | Performance: Dispatch | NFR-06 | Display new stage assignments within 5 seconds at p95. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-07 | Performance: Report | NFR-07 | Calculate totals for 50,000 invoice lines within 30 seconds. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-08 | Availability: Branch service | NFR-08 | Proposed 99.9% availability during published business hours measured monthly by one-minute probes. Verified by: Monitoring report over a 30-day pilot. |
| AC-NFR-09 | Availability: Provider outage | NFR-09 | Allow all 20 scripted cash checkouts during a 15-minute electronic provider outage. Verified by: Monitoring report over a 30-day pilot. |
| AC-NFR-10 | Reliability: Slot contention | NFR-10 | Run 100 competing reservations for one bay interval and permit exactly one winner. Verified by: Fault-injection and restore tests. |
| AC-NFR-11 | Reliability: Issue replay | NFR-11 | Replaying 200 consumption events twice produces exactly 200 movements. Verified by: Fault-injection and restore tests. |
| AC-NFR-12 | Reliability: Key history | NFR-12 | Retain one current holder through 50 duplicate transfer submissions. Verified by: Fault-injection and restore tests. |
| AC-NFR-13 | Reliability: Receipt failure | NFR-13 | Preserve all committed invoices in ten forced printer disconnects. Verified by: Fault-injection and restore tests. |
| AC-NFR-14 | Reliability: Race at release | NFR-14 | Reject all release attempts when a newly committed incident hold precedes the release lock. Verified by: Fault-injection and restore tests. |
| AC-NFR-15 | Reliability: Mobile reconnect | NFR-15 | Resolve 20 uncertain stage saves by operation key without duplicate completions. Verified by: Fault-injection and restore tests. |
| AC-NFR-16 | Scalability: Weekend demand | NFR-16 | At double the pilot load maintain p95 queue response below 4 seconds for ten minutes. Verified by: Scale-out test adding API replicas. |
| AC-NFR-17 | Usability: Arrival desk | NFR-17 | A trained adviser checks in a known booked vehicle within 60 seconds in nine of ten trials excluding inspection. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-18 | Usability: Production board | NFR-18 | Display 12 bay states at 1366 by 768 without horizontal scrolling. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-19 | Usability: Shared tablet | NFR-19 | Use at least 44 by 44 CSS pixel touch targets for stage controls. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-20 | Accessibility: Keyboard | NFR-20 | Complete lookup, booking and checkout without a pointer. Verified by: axe automated scan and manual keyboard review. |
| AC-NFR-21 | Accessibility: Status | NFR-21 | Every hold, delay and failed inspection includes a text label independent of color. Verified by: axe automated scan and manual keyboard review. |
| AC-NFR-22 | Accessibility: Contrast | NFR-22 | Target at least 4.5 to 1 contrast for normal text on core screens. Verified by: axe automated scan and manual keyboard review. |
| AC-NFR-23 | Compatibility: Printing | NFR-23 | Print 50 test receipts on each approved 80 mm device with zero clipped totals. Verified by: Cross-browser and device test matrix. |
| AC-NFR-24 | Compatibility: Camera | NFR-24 | Pass intake capture and retry on each approved tablet and browser combination. Verified by: Cross-browser and device test matrix. |
| AC-NFR-25 | Localization: Khmer | NFR-25 | Render all 50 test service names correctly on screen, estimate and receipt in native review. Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-26 | Localization: Time | NFR-26 | Pass all ten local midnight and end-of-month booking fixtures. Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-27 | Localization: Currency | NFR-27 | Reconcile all approved USD and KHR examples to configured precision. Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-28 | Data: Key integrity | NFR-28 | Prevent duplicate active key tags within the same branch on every import and write. Verified by: Schema CI check and unit tests. |
| AC-NFR-29 | Data: Balance | NFR-29 | Reconcile each product balance to six decimal places after every stock test. Verified by: Schema CI check and unit tests. |
| AC-NFR-30 | Data: Provenance | NFR-30 | Retain the original scope revision on every sampled issued invoice. Verified by: Schema CI check and unit tests. |
| AC-NFR-31 | Operability: Delayed messages | NFR-31 | Alert branch leads within two minutes when the oldest ready event exceeds the approved retry window. Verified by: Dashboard and alert test. |
| AC-NFR-32 | Operability: Overruns | NFR-32 | Refresh overdue stage indicators at least every minute during work hours. Verified by: Dashboard and alert test. |
| AC-NFR-33 | Backup: Recovery point | NFR-33 | Proposed maximum database loss of five minutes in a simulated site failure. Verified by: Monthly restore test record. |
| AC-NFR-34 | Backup: Recovery time | NFR-34 | Proposed restoration of essential branch operations within 60 minutes in quarterly drills. Verified by: Monthly restore test record. |
| AC-NFR-35 | Backup: Evidence | NFR-35 | Restore and verify checksums for 30 randomly sampled images every month. Verified by: Monthly restore test record. |
| AC-NFR-36 | Maintainability: Upgrade | NFR-36 | Rehearse migration and rollback on a masked production-sized copy before each release. Verified by: CI quality gates and code review checklist. |
| AC-NFR-37 | Maintainability: Contracts | NFR-37 | Require passing replay and amount mismatch tests for every provider adapter. Verified by: CI quality gates and code review checklist. |
| AC-NFR-38 | Deployment: Profiles | NFR-38 | Install cloud and on-premises pilots from pinned images without embedded credentials. Verified by: Image scan and deployment rehearsal. |
| AC-NFR-39 | Supportability: Trace | NFR-39 | Trace any sampled callback to its settlement decision within five minutes using a correlation reference. Verified by: Error trace exercise. |
| AC-SEC-01 | Authorization: Operator isolation | SEC-01 | Deny every cross-tenant request in the automated access suite. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-02 | Authorization: Branch access | SEC-02 | Reject a removed assignment on the next protected request. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-03 | Authorization: Detailer scope | SEC-03 | Show assigned work and relevant condition evidence only. Exclude customer phone and payment details. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-04 | Authorization: Independent approval | SEC-04 | Reject self-approval of refunds, credits and material corrections. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-05 | Authorization: Collection | SEC-05 | Verify the active collector and release decision on the server for every handover. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-06 | Authorization: Report access | SEC-06 | Deny downloads outside the currently allowed branch set. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-07 | Authentication: Privileged users | SEC-07 | Require a second factor on each privileged sign-in. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-08 | Authentication: Idle session | SEC-08 | Proposed tablet lock after five minutes of inactivity with fresh authentication. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-09 | Authentication: Disabled devices | SEC-09 | Deny protected actions from revoked devices immediately after server revocation. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-10 | Authentication: Service identities | SEC-10 | Reject interactive sign-in by integration accounts. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-11 | Integrity: Estimate | SEC-11 | Reject any amount inconsistent with the accepted server revision. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-12 | Integrity: Replay | SEC-12 | Return conflict for a changed body under a previously used operation key. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-13 | Integrity: Attachment | SEC-13 | Validate allowed type, size and ownership before exposing uploaded files. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-14 | Payment: Authenticity | SEC-14 | Require a trusted confirmation for every electronic receipt. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-15 | Payment: Card data | SEC-15 | Exclude raw payment credentials from storage, logs and exports. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-16 | Payment: Refund | SEC-16 | Validate refundable balance again under lock before payout. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-17 | Payment: Mismatch | SEC-17 | Route every amount or currency mismatch to review without reducing the balance. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-18 | Privacy: Lobby | SEC-18 | Show no names, phone numbers or plates on public displays. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-19 | Privacy: Photo access | SEC-19 | Require short-lived scoped retrieval and invalidate access after permission withdrawal. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-20 | Privacy: Marketing | SEC-20 | Recheck the exact promotion channel and purpose before every dispatch. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-21 | Privacy: Retention | SEC-21 | Exclude all held incident evidence from routine deletion tests. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-22 | Storage: Transport | SEC-22 | Reject unencrypted external access to staff and evidence endpoints. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-23 | Storage: Secrets | SEC-23 | Verify replacement of provider credentials without exposing values to clients. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-24 | Storage: Backup | SEC-24 | Encrypt backup objects and test access denial for ordinary staff. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-25 | Auditability: History | SEC-25 | Retain actor, branch, time, target, reason and outcome for all controlled exceptions. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-26 | Auditability: Immutability | SEC-26 | Deny modification or deletion of posted audit events by operational accounts. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-27 | Auditability: Logging | SEC-27 | Require zero synthetic customer contacts or access tokens in application log scans. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |

## Glossary

| Term | Operational meaning |
|---|---|
| Bay | Physical space with defined capability and vehicle size limits |
| Hold | Expiring claim on time or a prepaid benefit |
| Estimate | A versioned customer offer containing scope, price and promised time |
| Stage | One planned unit of work assigned to people and resources |
| Active time | Time spent working, excluding recorded pauses |
| Occupied time | Time a bay remains unavailable because the vehicle is present |
| Rework | Correction of a failed requirement within accepted scope |
| Ready | Required work passed inspection and no production hold remains |
| Collected | Vehicle and key custody have been transferred to the verified recipient |

## Other tables (conventions, decisions, appendices)

### 2.2 Approval record
| Owner | Review area | Status |
|---|---|---|
| Business owner | Service channels, branch structure and delivery phases | Pending |
| Production lead | Capacity, service stages, time limits and quality criteria | Pending |
| Operations manager | Vehicle custody, exceptions, collection and disputes | Pending |
| Finance lead and local advisers | Prices, tax, refunds, fleet credit and incentive rules | Pending |
| Technology and privacy leads | Access, images, retention, recovery and integrations | Pending |

### 6.3 User classes
| Role code | User class (role) | Characteristics and typical use | Main modules |
|---|---|---|---|
| ADM | System administrator | Assigned duties in branch administration, reporting and integrations. | IAM, GOV |
| DESK | Service adviser | Assigned duties in customers and vehicles, bookings and walk-in queue, intake and key custody, memberships and rewards, services and pricing, bays and equipment, wash and detailing operations, quality and collection, payments and reconciliation, fleet accounts. | CRM, CAT, BAY, BKG, INT, JOB, QAC, MEM, PAY, FLT |
| MGR | Branch manager | Assigned duties in services and pricing, bays and equipment, branch administration, customers and vehicles, intake and key custody, bookings and walk-in queue, wash and detailing operations, quality and collection, consumables and purchasing, memberships and rewards, billing and checkout, payments and reconciliation, fleet accounts, staff scheduling and incentives, reporting and integrations. | IAM, CRM, CAT, BAY, BKG, INT, JOB, QAC, INV, MEM, BIL, PAY, FLT, HR, GOV |
| LEAD | Production lead | Assigned duties in wash and detailing operations, staff scheduling and incentives, bays and equipment, intake and key custody, services and pricing, consumables and purchasing, quality and collection, bookings and walk-in queue. | CAT, BAY, BKG, INT, JOB, QAC, INV, HR |
| QC | Quality inspector | Assigned duties in quality and collection, wash and detailing operations, intake and key custody, customers and vehicles. | CRM, INT, JOB, QAC |
| STK | Inventory controller | Assigned duties in consumables and purchasing, wash and detailing operations. | JOB, INV |
| CASH | Cashier | Assigned duties in billing and checkout, payments and reconciliation, wash and detailing operations, quality and collection, bookings and walk-in queue, memberships and rewards, fleet accounts, customers and vehicles. | CRM, BKG, JOB, QAC, MEM, BIL, PAY, FLT |
| FIN | Finance officer | Assigned duties in fleet accounts, reporting and integrations, billing and checkout, payments and reconciliation, memberships and rewards, staff scheduling and incentives. | MEM, BIL, PAY, FLT, HR, GOV |
| SYS | Service worker | Assigned duties in reporting and integrations, payments and reconciliation, bookings and walk-in queue. | BKG, PAY, GOV |
| TECH | Wash and detailing technician | Assigned duties in wash and detailing operations, intake and key custody, staff scheduling and incentives, consumables and purchasing, quality and collection. | INT, JOB, QAC, INV, HR |

### 7.0 Requirement Summary by Module
| Module | Mandatory (M) | Optional (O) | Total | FR range |
|---|---|---|---|---|
| M01 Branch administration | 8 | 0 | 8 | FR-001 – FR-008 |
| M02 Customers and vehicles | 8 | 0 | 8 | FR-009 – FR-016 |
| M03 Services and pricing | 8 | 0 | 8 | FR-017 – FR-024 |
| M04 Bays and equipment | 9 | 0 | 9 | FR-025 – FR-033 |
| M05 Bookings and walk-in queue | 9 | 0 | 9 | FR-034 – FR-042 |
| M06 Intake and key custody | 9 | 0 | 9 | FR-043 – FR-051 |
| M07 Wash and detailing operations | 9 | 0 | 9 | FR-052 – FR-060 |
| M08 Quality and collection | 9 | 0 | 9 | FR-061 – FR-069 |
| M09 Consumables and purchasing | 9 | 0 | 9 | FR-070 – FR-078 |
| M10 Memberships and rewards | 9 | 0 | 9 | FR-079 – FR-087 |
| M11 Billing and checkout | 8 | 0 | 8 | FR-088 – FR-095 |
| M12 Payments and reconciliation | 9 | 0 | 9 | FR-096 – FR-104 |
| M13 Fleet accounts | 8 | 0 | 8 | FR-105 – FR-112 |
| M14 Staff scheduling and incentives | 8 | 0 | 8 | FR-113 – FR-120 |
| M15 Reporting and integrations | 8 | 0 | 8 | FR-121 – FR-128 |
| Total | 128 | 0 | 128 |  |

### 8.2 Worked operating and financial rules
| Decision | Method | Expected result |
|---|---|---|
| Discount | USD 30 eligible at 10% gives USD 3. Allocate by relative selling price. | USD 18 less 1.80 and USD 12 less 1.20 give USD 16.20 and 10.80. |
| Illustrative tax | In a separate example only, tax USD 27 at 10% exclusive. | USD 2.70 tax and USD 29.70 gross. |
| Closing | Apply USD 5 deposit first, then USD 10 cash and USD 12 confirmed QR. | USD 0 remaining. A USD 50 opening drawer should hold USD 60. |
| Bay use | 480 staffed minutes less 60 downtime minutes gives 420 available. | 315 occupied minutes gives 75% utilization. Exclude cleanup from occupied time. |
| Material variance | Actual 140 mL less 100 mL standard. The batch costs USD 20 per 2,000 mL. | 40% over standard. Actual cost USD 1.40. |
| Team earnings | Eligible USD 27 at 10%, split 60% and 40%. | USD 1.62 and USD 1.08. A USD 5 eligible credit reduces the total pool to USD 2.20. |
| Contribution | USD 27 net less USD 1.40 materials, USD 6 approved direct labor and USD 2.70 incentives. | USD 16.90 before overhead. |
| Fleet | Three USD 27 invoices less USD 60 paid, oldest first. | Two invoices settled, USD 6 applied to the third and USD 21 outstanding. |
| Plan | Five equal washes sold for USD 40, one committed redemption. | USD 8 earned and USD 32 deferred. No second revenue on reservation. |

### 9.2 Regional settings
| ID | Requirement |
|---|---|
| LOC-01 | Provide English and Khmer interface labels, service names, estimates, receipts, work cards and collection notices. Preserve original spelling. |
| LOC-02 | Store instants in UTC and default the business calendar to Asia/Phnom_Penh. Show branch-local promise and actual times. |
| LOC-03 | Support USD and KHR. Store original tender, conversion direction, rate version, applied value and rounding difference. |
| LOC-04 | Keep raw registration, region and normalized lookup values separately. Preserve leading zeroes and non-Latin text. |
| LOC-05 | Confirm tax treatment by service and effective date. Zero tax is used for I17 and 10% only in an independent illustration. |

### 15.17 Example booking to release
| Command | Validated input | Expected outcome |
|---|---|---|
| POST /api/v1/bookings/{id}/confirm | Live B17 hold, W1 and D1 | Confirm both intervals |
| POST /api/v1/tickets/register | B17, V17, branch PP01 | Return Q17 |
| POST /api/v1/estimates/{id}/accept | Signed revision 1 for IN17 | Freeze USD 27 and 10:30 promise |
| POST /api/v1/jobs/open | IN17 and accepted estimate | Return J17 once |
| POST /api/v1/stages/{id}/complete | Assigned staff and checklist | End that stage and expose next eligible work |
| POST /api/v1/invoices/{id}/issue | Completed approved scope | Issue I17 for USD 27 |
| POST /api/v1/payments/{id}/apply | Verified final USD 12 after USD 15 applied | Clear remaining USD 12 |
| POST /api/v1/handovers/{id}/release | Passing checks, cleared account, verified collector and K17 | One custody return and collected status |

### 18. Error Handling
| Response | Staff action | Guaranteed outcome |
|---|---|---|
| 403 SCOPE_DENIED | Switch to an assigned branch | No protected details returned |
| 409 RESOURCE_BUSY | Choose a new interval | Original confirmation remains |
| 409 KEY_CONFLICT | Reconcile physical custody | No second holder created |
| 409 STALE_SCOPE | Reopen latest estimate | Unapproved work remains blocked |
| 422 QC_REQUIRED | Complete reinspection | No collection event |
| 409 PAYMENT_PENDING | Check provider status | No duplicate transfer |
| 503 SERVICE_UNAVAILABLE | Follow numbered fallback procedure | No false confirmation |

### 21. Integration Requirements
| Boundary | Proposed contract | Acceptance evidence |
|---|---|---|
| Electronic payments | Approved bank or QR adapter, operation reference and verified transaction status | Mismatched amount and replay tests settle no extra money |
| Messaging | Approved SMS or chat adapter with permitted purpose, locale and schedule revision | Cancelled and superseded reminders are suppressed |
| Printing | Branch print agent with immutable document reference | Reconnect prints a marked copy |
| Evidence | Private object store with checksum and restricted retrieval | Withdrawn access blocks retrieval |
| Finance | Balanced event export with account and reversal references | Duplicate batches rejected by receiving system |
| Fleet | Customer-approved statement PDF or controlled CSV | Invoice references and allocated receipts reconcile |

### 23.16 Cross-module acceptance
| Scenario type | Count |
|---|---|
| Negative | 17 |
| Positive | 33 |
| Calculation | 22 |
| Concurrency | 3 |
| Edge | 2 |
| Recovery | 5 |
| Privacy | 1 |
| Security | 3 |
| Total | 86 |

### 24. Project Scope and Implementation Phases
| Stage | Scope | Exit condition |
|---|---|---|
| Discovery | Branch survey, service durations, rate cards, intake forms, custody and provider contracts | Owners sign the working rules and test fixtures |
| Phase 1 | Registration, booking, bays, estimates, production, quality, supplies, billing, staffing and reports | One branch reconciles a complete day including a failed check and interrupted payment |
| Phase 2 | Memberships, points and fleet credit | Deferred balances, expiry exceptions and statements reconcile |
| Rollout | Extend branch by branch | Opening balances, staff grants and recovery rehearsal accepted |

### 25. Risks and Mitigation
| Risk | Signal | Owner and response |
|---|---|---|
| Unrealistic promises | Frequent late handovers | Lead compares actual stage times and revises future buffers |
| Wrong vehicle release | Duplicate tags or ambiguous plate | Manager verifies authority and reconciles custody before release |
| Disputed scope | Missing decision evidence | Adviser stops extra work and requests explicit approval |
| Understated costs | Rework without stock movement | Lead reconciles corrective stages with labor and supplies |
| Double payment | Provider response delayed | Cashier retrieves original outcome before retry |
| Photo disclosure | Unexpected export request | Privacy lead restricts access and reviews audit evidence |

### Appendix F. Accounting Export and Control Accounts
| Code | Account | Type | Normal balance | Group | Example | Transaction | Trigger and transaction boundary | Debit | Credit | Balanced | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 101 | Drawer | Asset | DR | No |  |  |  |  |  |  |  |
| 102 | Provider clearing | Asset | DR | No |  |  |  |  |  |  |  |
| 110 | Receivables | Asset | DR | No |  |  |  |  |  |  |  |
| 130 | Materials | Asset | DR | No |  |  |  |  |  |  |  |
| 201 | Supplier payable | Liability | CR | No |  |  |  |  |  |  |  |
| 210 | Deposits | Liability | CR | No |  |  |  |  |  |  |  |
| 220 | Prepaid plans | Liability | CR | No |  |  |  |  |  |  |  |
| 400 | Service income | Income | CR | No |  |  |  |  |  |  |  |
| 501 | Materials consumed | Expense | DR | No |  |  |  |  |  |  |  |
|  |  |  |  |  | EX-01 | Booking deposit | Confirmed electronic deposit | 102 Provider clearing 5.00 | 210 Deposits 5.00 | Yes | Hold until applied or refunded. |
|  |  |  |  |  | EX-02 | Invoice I17 | Approved services | 110 Receivables 27.00 | 400 Service income 27.00 | Yes | USD 30 less USD 3. |
|  |  |  |  |  | EX-03 | Settlement | Deposit plus split tender | 210 Deposits 5.00; 101 Drawer 10.00; 102 Provider clearing 12.00 | 110 Receivables 27.00 | Yes | No outstanding amount. |
|  |  |  |  |  | EX-04 | Credit | Separate correction | 400 Service income 5.00 | 110 Receivables 5.00 | Yes | Customer now has a USD 5 credit. |
|  |  |  |  |  | EX-05 | Refund | Confirmed electronic payout | 110 Receivables 5.00 | 102 Provider clearing 5.00 | Yes | Clears credit. |
|  |  |  |  |  | EX-06 | Plan sale | Five prepaid washes | 101 Drawer 40.00 | 220 Prepaid plans 40.00 | Yes | Independent example. |
|  |  |  |  |  | EX-07 | Plan use | Complete one prepaid wash | 220 Prepaid plans 8.00 | 400 Service income 8.00 | Yes | USD 32 remains deferred. |
|  |  |  |  |  | EX-08 | Stock receipt | Two packs | 130 Materials 20.00 | 201 Supplier payable 20.00 | Yes | USD 10 each. |

### Appendix I. Sample Business Data and Transaction Scenarios
| Case | Inputs | Expected outcome |
|---|---|---|
| I17 | USD 18 package and USD 12 interior supplement, 10% promotion | USD 27 total at zero example tax |
| Payment | USD 5 previously paid, USD 10 cash and USD 12 QR | USD 22 new receipts and zero balance |
| Alternative tender | KHR 88,000 at 4,000 per USD | Same USD 22 balance cleared |
| Extra work | USD 8 non-discounted addition | USD 35 only when accepted |
| Refund | Approved USD 5 correction after payment | USD 22 net retained |
| Prepaid plan | USD 40 for five equal benefits | USD 8 per completed use |
| Fleet statement | Three distinct USD 27 invoices | USD 81 total before allocation |
| Rework | Batch L17 with 2,000 mL, 120 mL original and 20 mL correction | 1,860 mL remaining |

### Appendix J. Environment Variable and Configuration Specifications
| Setting | Proposed source | Control |
|---|---|---|
| DEFAULT_TIMEZONE | Asia/Phnom_Penh | Verify branch-day cutoffs |
| HOLD_MINUTES | Branch scheduling policy | Expire by server clock |
| CLEANUP_MINUTES | Per resource and service | Include in conflict check |
| PAYMENT_PROFILE | Approved provider alias | Require matched event and amount |
| RATE_PROFILE | Finance-controlled revision | Preserve original exchange rate |
| MEDIA_BUCKET | Private operator namespace | Recheck authorization and case holds |
| DATABASE_URL / REDIS_URL | Protected secret references | Separate runtime and maintenance permissions |
| PRINT_PROFILE | Paired terminal | Verify Khmer and total alignment |

### Appendix K. Business Document Templates
| Document | Essential details | Control |
|---|---|---|
| Booking slip | Branch, vehicle summary, time, scope, deposit, cancellation terms | Latest confirmed revision |
| Intake form | Vehicle, condition map, belongings, photo decision, key tag and acknowledgment | Never preselect consent |
| Estimate | Scope, prices, discounts, tax, timing and acceptance evidence | Preserve accepted copy |
| Work card | Job, bay, stage, assigned team, approved tasks and exceptions | Exclude unnecessary customer data |
| Inspection | Required checks, reviewer, failed areas and recheck result | No release with pending mandatory checks |
| Receipt | Invoice, currencies, prior deposit, new receipts and balance | Mark reprints |
| Collection record | Vehicle, condition review, authority, key return and timestamp | Bind to the final custody event |
| Statement | Fleet account, invoice references, allocations, due date and balance | Reconcile individual invoices |

### Appendix M. Outstanding Stakeholder Decisions and Assumptions
| Decision | Proposed baseline and confirmation needed | Owner and status |
|---|---|---|
| Scope | ICT BMC Cambodia, staffed wash and detailing sites. Confirm branches, public channels, opening hours and service mix. | Owner, pending |
| Capacity | Confirm vehicle classes, durations, cleanup, wait periods, capacity, staff skills and equipment constraints. | Production lead, pending |
| Customer terms | Approve deposits, missed visits, cancellations, quote expiry, customer approvals, release exceptions and rework. | Operations, pending |
| Custody and privacy | Confirm collection authority, tag controls, photography, retention, incident evidence and contact permissions. | Manager and local adviser, pending |
| Pricing | English and Khmer, USD and KHR, Asia/Phnom_Penh, configurable VAT. Zero and 10% are test examples. Confirm taxes, conversion and rounding. | Finance and tax adviser, pending |
| Commercial programs | Validate membership expiry, rewards, fleet limits, incentives and journal recognition before enabling. | Owner and finance, pending |
| Technology | Next.js, TypeScript, Tailwind, shadcn/ui, FastAPI, Pydantic, SQLAlchemy 2, PostgreSQL with row-level security, Redis, MinIO/S3, JWT and RBAC. | IT lead, pending |
| Deployment | Docker Compose pilot, cloud multi-tenant or on-premises. Confirm devices, providers, support, load and recovery targets. | IT and branch leads, pending |
