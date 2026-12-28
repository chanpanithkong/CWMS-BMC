ICT BMC   /   ENTERPRISE SOFTWARE ENGINEERING DIVISION

Car Wash & Detailing

Management System

Software Requirements Specification

Document identifier     ICTBMC-CWDS-SRS-2026-001

Version     1.0 / Draft for stakeholder review

Issue date     13 December 2026

Prepared for     Owners, branch managers, service teams and developers

Organization     ICT BMC, Cambodia

Deployment     Cloud multi-tenant or on-premises

Languages and currencies     English / Khmer     •     USD / KHR

Reference structure     ISO/IEC/IEEE 29148:2018

Approvals     Pending

Illustrative amounts and policies support acceptance testing. Appendix M lists the decisions required from the business, finance and technology leads.


# 2. Document Control


### 2.1 Ownership and audience

ICT BMC Enterprise Software Engineering Division, Cambodia, maintains this proposed baseline for independent wash sites and multi-branch detailing operators. Owners review scope and financial controls. Advisers, production leads, detailers, inspectors and cashiers validate daily work. Developers and testers use the linked requirements and examples.


### 2.2 Approval record


| Owner | Review area | Status |
|---|---|---|
| Business owner | Service channels, branch structure and delivery phases | Pending |
| Production lead | Capacity, service stages, time limits and quality criteria | Pending |
| Operations manager | Vehicle custody, exceptions, collection and disputes | Pending |
| Finance lead and local advisers | Prices, tax, refunds, fleet credit and incentive rules | Pending |
| Technology and privacy leads | Access, images, retention, recovery and integrations | Pending |


### 2.3 Change control

Record the reason, owner, effective date, affected requirement IDs, acceptance cases and migration impact for each proposed revision. Preserve the original terms of sold plans and accepted work. Test changes against open jobs before activation.


### 2.4 Document identity

ICTBMC-CWDS-SRS-2026-001. Version 1.0 dated 13 December 2026. Draft for stakeholder review. No customer approval or site trial is claimed.


# 3. Revision History


| Version | Date | Scope | Approval |
|---|---|---|---|
| 1.0 | 13 December 2026 | Initial car wash and detailing specification | Pending |

4. Table of Contents

2. Document Control

3. Revision History

5. Introduction

6. Overall Description

7. Functional Requirements

8. Business Rules

9. Non-Functional Requirements

10. Database Design

11. Entity Relationship Diagram (ERD)

12. System Architecture

13. System Workflows

14. User Interface Requirements

15. API Specifications

16. Role and Permission Matrix

17. Data Validation Rules

18. Error Handling

19. Security Requirements

20. Reporting Requirements

21. Integration Requirements

22. Acceptance Criteria

23. Test Scenarios (Given-When-Then)

24. Project Scope and Implementation Phases

25. Risks and Mitigation

26. Appendices

Contents  /  Appendices

Appendix A. Docker Compose Deployment Blueprint

Appendix B. Requirements Traceability Matrix

Appendix C. Database Data Dictionary Catalogue

Appendix D. API Endpoint Inventory

Appendix E. UI Screen Inventory and Navigation Map

Appendix F. Accounting Export and Control Accounts

Appendix G. Document Numbering Conventions

Appendix H. Business Document Status Transitions

Appendix I. Sample Business Data and Transaction Scenarios

Appendix J. Environment Variable and Configuration Specifications

Appendix K. Business Document Templates

Appendix L. Data Migration and Reconciliation Plan

Appendix M. Outstanding Stakeholder Decisions and Assumptions

Appendix N. Requirements Coverage Summary and Quality Control Report

Appendix O. Mermaid Diagram Source


# 5. Introduction


### 5.1 Purpose

Give the front desk a credible collection time, the production team a clear sequence of authorized work and the customer a documented condition record and bill. Allow managers to reconcile every vehicle, key, payment and material issue at shift change.


### 5.2 Scope

Include appointments, walk-ins, external booking requests entered by staff, wash packages, detailing, extras, vehicle custody, job dispatch, inspection, rework, payment and collection. Support prepaid plans, rewards and fleet accounts in a second phase. A public booking app, mobile wash routing, automatic wash equipment control, plate recognition, mechanical repairs, statutory payroll and full general accounting are outside this baseline.


### 5.3 Working definitions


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


### 5.4 Reference basis

The ICT BMC structure is informed by ISO/IEC/IEEE 29148:2018. Site-approved service procedures, local financial guidance, provider contracts and customer terms must be confirmed before rollout. The fixtures describe software behavior.


# 6. Overall Description


### 6.1 Product perspective

A network operates branches with different hours, prices and resources. A booking reserves time. A ticket records actual arrival. A job records authorized work. A handover ends custody. A job may be ready while payment remains pending, and a fleet customer may receive a vehicle while an authorized receivable remains outstanding.

System context of the Car Wash & Detailing Management System


### 6.2 Product Functions Summary

The CWDS consists of 15 modules. The dependency column lists modules whose services or data the module requires; the phase column refers to Section 24.


| Module ID | Module Name | Required Capabilities | Depends on | Phase | Type | FRs |
|---|---|---|---|---|---|---|
| M01 | Branch administration | branches, users, grants, terminals | Network setup | 1 | Core | 8 |
| M02 | Customers and vehicles | customers, vehicles, custodians, consents | IAM and branch scope | 1 | Core | 8 |
| M03 | Services and pricing | services, packages, rates, promotions | IAM and branch scope | 1 | Core | 8 |
| M04 | Bays and equipment | bays, allocations, equipment, outages | IAM and branch scope | 1 | Core | 9 |
| M05 | Bookings and walk-in queue | bookings, tickets, waitlist, reminders | IAM and branch scope | 1 | Core | 9 |
| M06 | Intake and key custody | inspections, photos, key events, estimates | IAM and branch scope | 1 | Core | 9 |
| M07 | Wash and detailing operations | jobs, stages, changes, stage events | IAM and branch scope | 1 | Core | 9 |
| M08 | Quality and collection | checks, reworks, handovers, incidents | IAM and branch scope | 1 | Core | 9 |
| M09 | Consumables and purchasing | products, receipts, standards, movements | IAM and branch scope | 1 | Core | 9 |
| M10 | Memberships and rewards | plans, memberships, redemptions, points | IAM and branch scope | 2 | Core | 9 |
| M11 | Billing and checkout | invoices, lines, credits, documents | IAM and branch scope | 1 | Core | 8 |
| M12 | Payments and reconciliation | payments, refunds, shifts, journals | IAM and branch scope | 1 | Core | 9 |
| M13 | Fleet accounts | accounts, fleet units, authorizations, statements | IAM and branch scope | 2 | Core | 8 |
| M14 | Staff scheduling and incentives | rosters, assignments, time entries, incentives | IAM and branch scope | 1 | Core | 8 |
| M15 | Reporting and integrations | reports, messages, events, audits | IAM and branch scope | 1 | Core | 8 |

Module dependency map


### 6.3 User classes


| Role code | User class (role) | Characteristics and typical use | Main modules |
|---|---|---|---|
| ADM | System administrator | Assigned duties in branch administration, reporting and integrations. | IAM, GOV |
| DESK | Service adviser | Assigned duties in customers and vehicles, bookings and walk-in queue, intake and key custody, memberships and rewards, services and pricing, bays and equipment, wash and detailing operations, quality and collection, payments and reconciliation, fleet accounts. | CRM, CAT, BAY, BKG, INT, JOB, QAC, MEM, PAY, FLT |
| MGR | Branch manager | Assigned duties in services and pricing, bays and equipment, branch administration, customers and vehicles, intake and key custody, bookings and walk-in queue, wash and detailing operations, quality and collection, consumables and purchasing, memberships and rewards, billing and checkout, payments and reconciliation, fleet accounts, staff scheduling and incentives, reporting and integrations. | IAM, CRM, CAT, BAY, BKG, INT, JOB, QAC, INV, MEM, BIL, PAY, FLT, HR, GOV |

6.3 User classes


| Role code | User class (role) | Characteristics and typical use | Main modules |
|---|---|---|---|
| LEAD | Production lead | Assigned duties in wash and detailing operations, staff scheduling and incentives, bays and equipment, intake and key custody, services and pricing, consumables and purchasing, quality and collection, bookings and walk-in queue. | CAT, BAY, BKG, INT, JOB, QAC, INV, HR |
| QC | Quality inspector | Assigned duties in quality and collection, wash and detailing operations, intake and key custody, customers and vehicles. | CRM, INT, JOB, QAC |
| STK | Inventory controller | Assigned duties in consumables and purchasing, wash and detailing operations. | JOB, INV |
| CASH | Cashier | Assigned duties in billing and checkout, payments and reconciliation, wash and detailing operations, quality and collection, bookings and walk-in queue, memberships and rewards, fleet accounts, customers and vehicles. | CRM, BKG, JOB, QAC, MEM, BIL, PAY, FLT |
| FIN | Finance officer | Assigned duties in fleet accounts, reporting and integrations, billing and checkout, payments and reconciliation, memberships and rewards, staff scheduling and incentives. | MEM, BIL, PAY, FLT, HR, GOV |
| SYS | Service worker | Assigned duties in reporting and integrations, payments and reconciliation, bookings and walk-in queue. | BKG, PAY, GOV |
| TECH | Wash and detailing technician | Assigned duties in wash and detailing operations, intake and key custody, staff scheduling and incentives, consumables and purchasing, quality and collection. | INT, JOB, QAC, INV, HR |


### 6.4 Operating environment

The reception desk uses a browser workstation and receipt printer. Intake staff use managed camera tablets. The production board shows bay, stage and delay. The lobby display is isolated from staff views. The finance console supports assigned branches only.


### 6.5 Constraints

A resource calendar, payment confirmation and signed scope require an authoritative server response. During an interruption, use numbered paper records and reconcile them after service returns. Avoid promising slots or issuing electronic confirmations against stale data.


### 6.6 Required pilot inputs

Collect branch hours, bay sizes, capability lists, cleanup buffers, service cards, vehicle classes, prices, approved checklists, inspection forms, key tags, opening inventory, printer samples, deposit policies, staff permissions and provider test accounts.


# 7. Functional Requirements

Mandatory requirements apply when the corresponding module is enabled. Each row maps to the detailed acceptance criterion and the responsible record or action. Validate both the success case and the failure behavior where an exception affects custody, money or capacity.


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


### 7.1 M01 Branch administration

Capabilities — branches, users, grants, terminals. Dependencies — Network setup.


| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-001 | M | Keep branch codes unique per operator | The system shall keep branch codes unique per operator. Acceptance: AC-001 (Section 22). Trace: Rules: BR-IAM-01; Tables: branches; API: API-IAM-005; UI: UI-IAM-01 |
| FR-002 | M | Preserve historical receipt details after closure | The system shall preserve historical receipt details after closure. Acceptance: AC-002 (Section 22). Trace: Rules: BR-IAM-01; Tables: branches; API: API-IAM-006; UI: UI-IAM-01 |
| FR-003 | M | End active access when a staff account is disabled | The system shall end active access when a staff account is disabled. Acceptance: AC-003 (Section 22). Trace: Rules: BR-IAM-02; Tables: users; API: API-IAM-012; UI: UI-IAM-02 |
| FR-004 | M | Require a second factor for privileged staff | The system shall require a second factor for privileged staff. Acceptance: AC-004 (Section 22). Trace: Rules: BR-IAM-02; Tables: users; API: API-IAM-013; UI: UI-IAM-02 |
| FR-005 | M | Restrict assignments by branch and effective date | The system shall restrict assignments by branch and effective date. Acceptance: AC-005 (Section 22). Trace: Tables: grants; API: API-IAM-019; UI: UI-IAM-03 |
| FR-006 | M | Expire relief access at its recorded end | The system shall expire relief access at its recorded end. Acceptance: AC-006 (Section 22). Trace: Tables: grants; API: API-IAM-020; UI: UI-IAM-03 |
| FR-007 | M | Bind a reception terminal to one branch | The system shall bind a reception terminal to one branch. Acceptance: AC-007 (Section 22). Trace: Tables: terminals; API: API-IAM-026; UI: UI-IAM-04 |
| FR-008 | M | Revoke retired devices before accepting another job | The system shall revoke retired devices before accepting another job. Acceptance: AC-008 (Section 22). Trace: Tables: terminals; API: API-IAM-027; UI: UI-IAM-04 |


### 7.2 M02 Customers and vehicles

Capabilities — customers, vehicles, custodians, consents. Dependencies — IAM and branch scope.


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


### 7.3 M03 Services and pricing

Capabilities — services, packages, rates, promotions. Dependencies — IAM and branch scope.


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


### 7.4 M04 Bays and equipment

Capabilities — bays, allocations, equipment, outages. Dependencies — IAM and branch scope.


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


### 7.5 M05 Bookings and walk-in queue

Capabilities — bookings, tickets, waitlist, reminders. Dependencies — IAM and branch scope.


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


### 7.6 M06 Intake and key custody

Capabilities — inspections, photos, key events, estimates. Dependencies — IAM and branch scope.


| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-043 | M | Record visible condition by vehicle zone before work | The system shall record visible condition by vehicle zone before work. Acceptance: AC-043 (Section 22). Trace: Rules: BR-INT-01; Tables: inspections; API: API-INT-004; UI: UI-INT-01, UI-INT-05 |
| FR-044 | M | Capture acknowledgment or a documented exception | The system shall capture acknowledgment or a documented exception. Acceptance: AC-044 (Section 22). Trace: Rules: BR-INT-01; Tables: inspections; API: API-INT-003; UI: UI-INT-01, UI-INT-05 |
| FR-045 | M | Bind every image to its visit and permitted purpose | The system shall bind every image to its visit and permitted purpose. Acceptance: AC-045 (Section 22). Trace: Rules: BR-INT-02; Tables: photos; API: API-INT-009; UI: UI-INT-02, UI-INT-05 |
| FR-046 | M | Remove restricted evidence from ordinary staff view | The system shall remove restricted evidence from ordinary staff view. Acceptance: AC-046 (Section 22). Trace: Rules: BR-INT-02; Tables: photos; API: API-INT-008; UI: UI-INT-02, UI-INT-05 |
| FR-047 | M | Assign a unique active key tag at check-in | The system shall assign a unique active key tag at check-in. Acceptance: AC-047 (Section 22). Trace: Rules: BR-INT-03; Tables: key_events; API: API-INT-014; UI: UI-INT-03, UI-INT-05, UI-QAC-05 |
| FR-048 | M | Record each transfer of custody in sequence | The system shall record each transfer of custody in sequence. Acceptance: AC-048 (Section 22). Trace: Rules: BR-INT-03; Tables: key_events; API: API-INT-013; UI: UI-INT-03, UI-INT-05, UI-QAC-05 |
| FR-049 | M | Show itemized scope and total before work begins | The system shall show itemized scope and total before work begins. Acceptance: AC-049 (Section 22). Trace: Rules: BR-INT-04; Tables: estimates; API: API-INT-019; UI: UI-INT-04, UI-INT-05 |
| FR-050 | M | Freeze the accepted revision and customer evidence | The system shall freeze the accepted revision and customer evidence. Acceptance: AC-050 (Section 22). Trace: Rules: BR-INT-04; Tables: estimates; API: API-INT-020; UI: UI-INT-04, UI-INT-05 |
| FR-051 | M | Require customer evidence tied to the precise offer version and collection promise | The system shall require customer evidence tied to the precise offer version and collection promise. Acceptance: AC-051 (Section 22). Trace: Tables: estimates; API: API-INT-020; UI: UI-INT-04, UI-INT-05 |


### 7.7 M07 Wash and detailing operations

Capabilities — jobs, stages, changes, stage events. Dependencies — IAM and branch scope.


| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-052 | M | Open one active work order per authorized intake | The system shall open one active work order per authorized intake. Acceptance: AC-052 (Section 22). Trace: Rules: BR-JOB-01; Tables: jobs; API: API-JOB-006; UI: UI-JOB-01, UI-JOB-05 |
| FR-053 | M | Start only with accepted scope and custody evidence | The system shall start only with accepted scope and custody evidence. Acceptance: AC-053 (Section 22). Trace: Rules: BR-JOB-01; Tables: jobs; API: API-JOB-003; UI: UI-JOB-01, UI-JOB-05 |
| FR-054 | M | Enforce stage dependencies and recorded waiting periods | The system shall enforce stage dependencies and recorded waiting periods. Acceptance: AC-054 (Section 22). Trace: Rules: BR-JOB-02; Tables: stages; API: API-JOB-012; UI: UI-JOB-02, UI-JOB-05 |
| FR-055 | M | Require completed checklist evidence before stage completion | The system shall require completed checklist evidence before stage completion. Acceptance: AC-055 (Section 22). Trace: Rules: BR-JOB-02; Tables: stages; API: API-JOB-013; UI: UI-JOB-02, UI-JOB-05 |
| FR-056 | M | Obtain authorization for additional work and revised collection time | The system shall obtain authorization for additional work and revised collection time. Acceptance: AC-056 (Section 22). Trace: Rules: BR-JOB-03; Tables: changes; API: API-JOB-021; UI: UI-JOB-03 |
| FR-057 | M | Retain the original scope after refusal | The system shall retain the original scope after refusal. Acceptance: AC-057 (Section 22). Trace: Rules: BR-JOB-03; Tables: changes; API: API-JOB-022; UI: UI-JOB-03 |
| FR-058 | M | Record pauses and resumptions without deleting prior events | The system shall record pauses and resumptions without deleting prior events. Acceptance: AC-058 (Section 22). Trace: Tables: stage_events; API: API-JOB-028; UI: UI-JOB-04 |
| FR-059 | M | Retain the occupied bay during a pause unless explicitly released | The system shall retain the occupied bay during a pause unless explicitly released. Acceptance: AC-059 (Section 22). Trace: Tables: stage_events; API: API-JOB-027; UI: UI-JOB-04 |
| FR-060 | M | Retain completed tasks and material evidence on early cancellation | The system shall retain completed tasks and material evidence on early cancellation. Acceptance: AC-060 (Section 22). Trace: Tables: jobs; API: API-JOB-005; UI: UI-JOB-01, UI-JOB-05 |


### 7.8 M08 Quality and collection

Capabilities — checks, reworks, handovers, incidents. Dependencies — IAM and branch scope.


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


### 7.9 M09 Consumables and purchasing

Capabilities — products, receipts, standards, movements. Dependencies — IAM and branch scope.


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


### 7.10 M10 Memberships and rewards

Capabilities — plans, memberships, redemptions, points. Dependencies — IAM and branch scope.


| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-079 | M | Bind prepaid plans to a versioned benefit and validity period | The system shall bind prepaid plans to a versioned benefit and validity period. Acceptance: AC-079 (Section 22). Trace: Rules: BR-MEM-01; Tables: plans; API: API-MEM-005; UI: UI-MEM-01 |
| FR-080 | M | Keep existing contracts on their sold terms | The system shall keep existing contracts on their sold terms. Acceptance: AC-080 (Section 22). Trace: Rules: BR-MEM-01; Tables: plans; API: API-MEM-006; UI: UI-MEM-01 |
| FR-081 | M | Verify settled purchase before activating prepaid benefits | The system shall verify settled purchase before activating prepaid benefits. Acceptance: AC-081 (Section 22). Trace: Rules: BR-MEM-02; Tables: memberships; API: API-MEM-012; UI: UI-MEM-02 |
| FR-082 | M | Check vehicle restrictions at redemption | The system shall check vehicle restrictions at redemption. Acceptance: AC-082 (Section 22). Trace: Rules: BR-MEM-02; Tables: memberships; API: API-MEM-013; UI: UI-MEM-02 |
| FR-083 | M | Lock the remaining balance when reserving a wash | The system shall lock the remaining balance when reserving a wash. Acceptance: AC-083 (Section 22). Trace: Rules: BR-MEM-03; Tables: redemptions; API: API-MEM-019; UI: UI-MEM-03 |
| FR-084 | M | Commit only once at authorized completion | The system shall commit only once at authorized completion. Acceptance: AC-084 (Section 22). Trace: Rules: BR-MEM-03; Tables: redemptions; API: API-MEM-020; UI: UI-MEM-03 |
| FR-085 | M | Award points only on eligible settled spend | The system shall award points only on eligible settled spend. Acceptance: AC-085 (Section 22). Trace: Tables: points; API: API-MEM-026; UI: UI-MEM-04 |
| FR-086 | M | Reverse only points affected by a credit | The system shall reverse only points affected by a credit. Acceptance: AC-086 (Section 22). Trace: Tables: points; API: API-MEM-025; UI: UI-MEM-04 |
| FR-087 | M | Restore a reserved benefit when an unused appointment is cancelled | The system shall restore a reserved benefit when an unused appointment is cancelled. Acceptance: AC-087 (Section 22). Trace: Tables: redemptions; API: API-MEM-021; UI: UI-MEM-03 |


### 7.11 M11 Billing and checkout

Capabilities — invoices, lines, credits, documents. Dependencies — IAM and branch scope.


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


### 7.12 M12 Payments and reconciliation

Capabilities — payments, refunds, shifts, journals. Dependencies — IAM and branch scope.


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


### 7.13 M13 Fleet accounts

Capabilities — accounts, fleet units, authorizations, statements. Dependencies — IAM and branch scope.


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


### 7.14 M14 Staff scheduling and incentives

Capabilities — rosters, assignments, time entries, incentives. Dependencies — IAM and branch scope.


| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-113 | M | Check assigned staff skills and duty intervals | The system shall check assigned staff skills and duty intervals. Acceptance: AC-113 (Section 22). Trace: Rules: BR-HR-01; Tables: rosters; API: API-HR-005; UI: UI-HR-01 |
| FR-114 | M | Prevent overlapping cross-branch duty | The system shall prevent overlapping cross-branch duty. Acceptance: AC-114 (Section 22). Trace: Rules: BR-HR-01; Tables: rosters; API: API-HR-006; UI: UI-HR-01 |
| FR-115 | M | Prevent overlapping exclusive assignments | The system shall prevent overlapping exclusive assignments. Acceptance: AC-115 (Section 22). Trace: Rules: BR-HR-02; Tables: assignments; API: API-HR-012; UI: UI-HR-02, UI-JOB-05 |
| FR-116 | M | Validate team contribution shares | The system shall validate team contribution shares. Acceptance: AC-116 (Section 22). Trace: Rules: BR-HR-02; Tables: assignments; API: API-HR-013; UI: UI-HR-02, UI-JOB-05 |
| FR-117 | M | Measure actual labor separately from elapsed bay time | The system shall measure actual labor separately from elapsed bay time. Acceptance: AC-117 (Section 22). Trace: Tables: time_entries; API: API-HR-019; UI: UI-HR-03 |
| FR-118 | M | Route manual time changes for approval | The system shall route manual time changes for approval. Acceptance: AC-118 (Section 22). Trace: Tables: time_entries; API: API-HR-020; UI: UI-HR-03 |
| FR-119 | M | Calculate incentives on eligible settled service revenue | The system shall calculate incentives on eligible settled service revenue. Acceptance: AC-119 (Section 22). Trace: Rules: BR-HR-04; Tables: incentives; API: API-HR-027; UI: UI-HR-04 |
| FR-120 | M | Adjust incentives after refunds | The system shall adjust incentives after refunds. Acceptance: AC-120 (Section 22). Trace: Rules: BR-HR-04; Tables: incentives; API: API-HR-028; UI: UI-HR-04 |


### 7.15 M15 Reporting and integrations

Capabilities — reports, messages, events, audits. Dependencies — IAM and branch scope.


| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-121 | M | Limit operational reports to assigned branches | The system shall limit operational reports to assigned branches. Acceptance: AC-121 (Section 22). Trace: Rules: BR-GOV-01; Tables: reports; API: API-GOV-004; UI: UI-GOV-01, UI-GOV-05 |
| FR-122 | M | Recheck export permission on download | The system shall recheck export permission on download. Acceptance: AC-122 (Section 22). Trace: Rules: BR-GOV-01; Tables: reports; API: API-GOV-003; UI: UI-GOV-01, UI-GOV-05 |
| FR-123 | M | Deduplicate status messages by job and revision | The system shall deduplicate status messages by job and revision. Acceptance: AC-123 (Section 22). Trace: Rules: BR-GOV-02; Tables: messages; API: API-GOV-010; UI: UI-GOV-02 |
| FR-124 | M | Retain failures for controlled retry | The system shall retain failures for controlled retry. Acceptance: AC-124 (Section 22). Trace: Rules: BR-GOV-02; Tables: messages; API: API-GOV-011; UI: UI-GOV-02 |
| FR-125 | M | Authenticate incoming provider events before updating tender | The system shall authenticate incoming provider events before updating tender. Acceptance: AC-125 (Section 22). Trace: Tables: events; API: API-GOV-016; UI: UI-GOV-03 |
| FR-126 | M | Reject conflicting duplicate callbacks | The system shall reject conflicting duplicate callbacks. Acceptance: AC-126 (Section 22). Trace: Tables: events; API: API-GOV-015; UI: UI-GOV-03 |
| FR-127 | M | Record sensitive staff actions with actor and branch | The system shall record sensitive staff actions with actor and branch. Acceptance: AC-127 (Section 22). Trace: Tables: audits; API: API-GOV-020; UI: UI-GOV-04 |
| FR-128 | M | Limit exported evidence to approved fields | The system shall limit exported evidence to approved fields. Acceptance: AC-128 (Section 22). Trace: Tables: audits; API: API-GOV-019; UI: UI-GOV-04 |


# 8. Business Rules

Apply these controls to every branch, including imported transactions. The examples use synthetic prices and fixture policies.


### 8.1 Business Rule Register


| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-IAM-01 | Branches | Keep branch codes unique per operator. A second PP01 under one operator fails. | Preserve historical receipt details after closure. Retiring PP01 leaves its prior receipts readable. |
| BR-IAM-02 | Users | End active access when a staff account is disabled. The next request after suspension fails. | Require a second factor for privileged staff. A password alone cannot change branch permissions. |
| BR-CRM-01 | Customers | Support a walk-in without a phone number. A guest can receive a printed collection ticket. | Require review before merging similar profiles. A shared household number keeps two customers distinct. |
| BR-CRM-02 | Vehicles | Match normalized plates within the issuing region. Two regions may have the same plate string. | Allow temporary identification with visible distinguishing details. An unplated vehicle gets a visit reference and requires manual verification. |
| BR-CAT-01 | Services | Version each service with duration and required bay type. A new duration leaves existing bookings unchanged. | Prevent new bookings of retired services. An existing signed order retains its original service. |
| BR-CAT-02 | Packages | Store ordered component stages for each package revision. A wash and interior package creates two distinct stages. | Prevent charging included components twice. Included vacuuming creates no additional invoice line. |
| BR-CAT-03 | Rates | Resolve exactly one effective rate for vehicle class and branch. PP01 selects USD 18 for the sample SUV package. | Reject overlapping rates for one price key. Two active prices for the same scope fail validation. |
| BR-CAT-04 | Promotions | Restrict discounts to eligible approved lines. Ten percent of USD 30 yields USD 3. | Block incompatible simultaneous offers. Two nonstackable offers cannot both reduce one line. |
| BR-BAY-01 | Bays | Match bay capability and size to the vehicle and stage. An interior-only bay is absent from wash choices. | Flag affected reservations before blocking a bay. Two future allocations create two review tasks. |
| BR-BAY-02 | Allocations | Reject competing active allocations over the same blocked interval. A stage ending 09:30 with ten minutes of cleanup blocks a 09:35 start. | Release expired holds before offering capacity. An expired hold cannot be converted into a confirmed slot. |
| BR-BKG-01 | Bookings | Confirm an appointment only after all required intervals are secured. A failed second stage leaves no confirmed partial appointment. | Use the quoted schedule when confirming a live hold. An expired hold returns a fresh availability request. |
| BR-BKG-02 | Tickets | Create one active queue ticket per arrival. Scanning the same arrival twice returns Q17 once. | Show an anonymous public queue token. The waiting display shows Q17 without plate or phone. |

8.1 Business Rule Register


| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-INT-01 | Inspections | Record visible condition by vehicle zone before work. A left-door mark is visible on the handover comparison. | Capture acknowledgment or a documented exception. An unsigned intake without an exception cannot start. |
| BR-INT-02 | Photos | Bind every image to its visit and permitted purpose. An unrelated customer's consent cannot authorize upload. | Remove restricted evidence from ordinary staff view. Redacted photos remain inaccessible through a previous link. |
| BR-INT-03 | Key events | Assign a unique active key tag at check-in. Tag K17 cannot be held for two vehicles at once. | Record each transfer of custody in sequence. A transfer from a former holder fails. |
| BR-INT-04 | Estimates | Show itemized scope and total before work begins. USD 18 package plus USD 12 add-on less USD 3 shows USD 27. | Freeze the accepted revision and customer evidence. A later price edit cannot change revision 1. |
| BR-JOB-01 | Jobs | Open one active work order per authorized intake. Repeated opening of intake IN17 returns J17. | Start only with accepted scope and custody evidence. A draft estimate cannot start paid work. |
| BR-JOB-02 | Stages | Enforce stage dependencies and recorded waiting periods. A finishing stage due at 11:00 cannot start at 10:59. | Require completed checklist evidence before stage completion. One unresolved mandatory item keeps the stage open. |
| BR-JOB-03 | Changes | Obtain authorization for additional work and revised collection time. A proposed USD 8 extra remains unbillable before acceptance. | Retain the original scope after refusal. A declined extra creates no task or charge. |
| BR-QAC-01 | Checks | Apply a service-specific checklist to completed work. A failed glass check blocks ready status. | Require independent final review for configured premium packages. The sole assigned detailer cannot approve that job. |
| BR-QAC-02 | Reworks | Link failed checks to corrective work without new customer charges. One missed interior area creates one no-charge correction. | Require a passing recheck before closure. A second failure leaves the correction open. |
| BR-QAC-03 | Handovers | Verify collection authority, quality and payment clearance together. An unpaid private job cannot be released without a recorded exception. | Complete collection and key return once. A duplicate confirmation emits no second key return. |
| BR-INV-01 | Products | Convert purchases to one inventory base unit. Two 1,000 mL packs yield 2,000 mL. | Flag availability at or below reorder level. An available 200 mL triggers a 200 mL threshold. |
| BR-INV-02 | Receipts | Reject duplicate supplier deliveries for the same product line. Reposting delivery D17 leaves quantity unchanged. | Reverse only supported unconsumed quantities. A full receipt reversal after partial use requires review. |
| BR-INV-04 | Movements | Post actual material use once against the stage. A 120 mL issue from 2,000 leaves 1,880 mL. | Include rework materials in actual costs. A further 20 mL leaves 1,860 mL. |
| BR-MEM-01 | Plans | Bind prepaid plans to a versioned benefit and validity period. A five-wash plan grants exactly five uses. | Keep existing contracts on their sold terms. Retiring a plan prevents new enrollments only. |

8.1 Business Rule Register


| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-MEM-02 | Memberships | Verify settled purchase before activating prepaid benefits. An unconfirmed payment grants zero available uses. | Check vehicle restrictions at redemption. A vehicle-specific plan rejects another vehicle. |
| BR-MEM-03 | Redemptions | Lock the remaining balance when reserving a wash. Two branches competing for the final use produce one hold. | Commit only once at authorized completion. One completed wash reduces five uses to four. |
| BR-BIL-01 | Invoices | Compute charges from approved billable lines on the server. USD 18 plus 12 less 3 yields USD 27 at zero illustrative tax. | Block silent edits after issue. A settled invoice requires a linked credit. |
| BR-BIL-02 | Lines | Allocate discounts proportionally with deterministic rounding. USD 3 splits into USD 1.80 and USD 1.20 on USD 18 and USD 12. | Ensure line totals match invoice totals. USD 16.20 plus USD 10.80 equals USD 27. |
| BR-PAY-01 | Payments | Apply a confirmed deposit to one invoice only. USD 5 prepaid reduces USD 27 to USD 22 due. | Require confirmed settlement for each split payment. USD 10 cash and USD 12 confirmed QR clear USD 22. |
| BR-PAY-02 | Refunds | Limit payouts to approved refundable funds. A USD 6 request on a USD 5 credit fails. | Investigate unknown provider outcomes before retry. A timeout leaves one pending refund. |
| BR-PAY-03 | Shifts | Calculate expected drawer cash independently of QR funds. USD 50 float plus USD 10 cash gives USD 60. | Require explanation for cash discrepancies. USD 59 counted against USD 60 records a USD 1 shortage. |
| BR-FLT-01 | Accounts | Check available account credit before accepting deferred payment. USD 90 open plus USD 15 exceeds a USD 100 limit. | Stop new credit on suspended accounts. Past receivables remain visible. |
| BR-FLT-02 | Fleet units | Check vehicle enrollment against service date. A removed vehicle cannot start a new fleet job. | Preserve historic cost centres. A transfer leaves last month's statement unchanged. |
| BR-HR-01 | Rosters | Check assigned staff skills and duty intervals. A wash-only worker is excluded from polishing assignments. | Prevent overlapping cross-branch duty. An existing PP01 shift blocks simultaneous SR01 scheduling. |
| BR-HR-02 | Assignments | Prevent overlapping exclusive assignments. A technician working until 10:00 cannot start another task at 09:45. | Validate team contribution shares. A 60 and 40 percent split passes while 60 and 50 fails. |
| BR-HR-04 | Incentives | Calculate incentives on eligible settled service revenue. Ten percent of USD 27 yields a USD 2.70 pool. | Adjust incentives after refunds. A USD 5 eligible credit reduces the pool by USD 0.50. |
| BR-GOV-01 | Reports | Limit operational reports to assigned branches. A PP01 report excludes SR01 transactions. | Recheck export permission on download. An expired export returns no file. |
| BR-GOV-02 | Messages | Deduplicate status messages by job and revision. Repeating ready status produces one notification. | Retain failures for controlled retry. A failed delivery does not reverse a passed inspection. |


### 8.2 Worked operating and financial rules

Calculate amounts on the backend with NUMERIC values. In the pilot round USD to cents and KHR to whole units using half-up rounding. Allocate remaining minor units to the largest fractional remainders, breaking ties by stable line ID. Finance must confirm this proposal.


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


# 9. Non-Functional Requirements

Non-functional requirements are measurable. Targets marked "Proposed" are ICT BMC proposals pending stakeholder confirmation (Appendix M). The reference workload for performance targets is defined in NFR rows "Concurrent users" and "Large dataset handling". Security requirements are specified separately in Section 19.


### 9.1 Quality Attribute Requirements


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

9.1 Quality Attribute Requirements


| NFR ID | Category | Attribute | Measurable Requirement Specification |
|---|---|---|---|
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


### 9.2 Regional settings


| ID | Requirement |
|---|---|
| LOC-01 | Provide English and Khmer interface labels, service names, estimates, receipts, work cards and collection notices. Preserve original spelling. |
| LOC-02 | Store instants in UTC and default the business calendar to Asia/Phnom_Penh. Show branch-local promise and actual times. |
| LOC-03 | Support USD and KHR. Store original tender, conversion direction, rate version, applied value and rounding difference. |
| LOC-04 | Keep raw registration, region and normalized lookup values separately. Preserve leading zeroes and non-Latin text. |
| LOC-05 | Confirm tax treatment by service and effective date. Zero tax is used for I17 and 10% only in an independent illustration. |


# 10. Database Design


### 10.1 Ownership and identity

Each tenant represents an operator. Use UUIDs and tenant-qualified foreign keys, with branch control on operational records. One customer may authorize several vehicles and one vehicle may have several collectors. Never identify a customer from a plate alone. Preserve the registration snapshot on each intake.

Separate immutable evidence and financial events from editable drafts. Persist original units, actor, recording time, effective time, operation key and related reversal where applicable. The dictionary describes business entities. Runtime sessions, schema migrations, deduplication and storage metadata are platform concerns.


### 10.2 Normalized PostgreSQL Table Specifications

The data dictionary defines 60 tables. Each table lists its standard columns followed by table-specific columns; audit and versioning columns follow the kind definitions in Section 10.1. Store original transaction evidence and use tenant-scoped foreign keys. Current balances can be rebuilt from posted movements.


#### 10.2.1 branches

Branches for branch administration. Module: M01 Branch administration. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| name_en | TEXT | - | N | - | Name en. |
| name_km | TEXT | - | N | - | Name km. |
| zone | TEXT | - | N | - | Zone. |
| currency | TEXT | - | N | - | Currency. |
| hours | JSONB | - | N | - | Hours. |


#### 10.2.2 users

Users for branch administration. Module: M01 Branch administration. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| login | TEXT | - | N | - | Login. |
| display_name | TEXT | - | N | - | Display name. |
| active | BOOLEAN | - | N | - | Active. |
| mfa | BOOLEAN | - | N | - | Mfa. |


#### 10.2.3 grants

Grants for branch administration. Module: M01 Branch administration. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| user_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| role_code | TEXT | IDX | N | - | Role code. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | Y | - | Ends at. UTC instant. |


#### 10.2.4 terminals

Terminals for branch administration. Module: M01 Branch administration. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| device_ref | TEXT | IDX | N | - | Device ref. |
| printer_profile | TEXT | - | N | - | Printer profile. |
| paired_at | TIMESTAMPTZ | IDX | N | - | Paired at. UTC instant. |


#### 10.2.5 customers

Customers for customers and vehicles. Module: M02 Customers and vehicles. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| name | TEXT | - | N | - | Name. |
| phone | TEXT | - | Y | - | Phone. |
| preferred_language | TEXT | - | N | - | Preferred language. |
| contact_token | TEXT | - | Y | - | Contact token. |


#### 10.2.6 vehicles

Vehicles for customers and vehicles. Module: M02 Customers and vehicles. Kind: master.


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


#### 10.2.7 custodians

Custodians for customers and vehicles. Module: M02 Customers and vehicles. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| authority | TEXT | - | N | - | Authority. |
| valid_until | TIMESTAMPTZ | - | Y | - | Valid until. UTC instant. |
| proof_ref | TEXT | IDX | Y | - | Proof ref. |


#### 10.2.8 consents

Consents for customers and vehicles. Module: M02 Customers and vehicles. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| purpose | TEXT | - | N | - | Purpose. |
| channel | TEXT | - | N | - | Channel. |
| decision | TEXT | - | N | - | Decision. |
| at_time | TIMESTAMPTZ | - | N | - | At time. UTC instant. |
| evidence_ref | TEXT | IDX | Y | - | Evidence ref. |


#### 10.2.9 services

Services for services and pricing. Module: M03 Services and pricing. Kind: master.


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


#### 10.2.10 packages

Packages for services and pricing. Module: M03 Services and pricing. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| title | TEXT | - | N | - | Title. |
| revision | INTEGER | - | N | - | Revision. |
| contents | JSONB | - | N | - | Contents. |
| valid_from | TIMESTAMPTZ | - | N | - | Valid from. UTC instant. |
| valid_to | TIMESTAMPTZ | - | Y | - | Valid to. UTC instant. |


#### 10.2.11 rates

Rates for services and pricing. Module: M03 Services and pricing. Kind: master.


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


#### 10.2.12 promotions

Promotions for services and pricing. Module: M03 Services and pricing. Kind: master.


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


#### 10.2.13 bays

Bays for bays and equipment. Module: M04 Bays and equipment. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| code | TEXT | - | N | - | Code. |
| capability | TEXT | - | N | - | Capability. |
| max_class | TEXT | - | N | - | Max class. |
| active | BOOLEAN | - | N | - | Active. |


#### 10.2.14 allocations

Allocations for bays and equipment. Module: M04 Bays and equipment. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.15 equipment

Equipment for bays and equipment. Module: M04 Bays and equipment. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| asset_tag | TEXT | - | N | - | Asset tag. |
| kind | TEXT | - | N | - | Kind. |
| service_due | DATE | - | N | - | Service due. |
| available | BOOLEAN | - | N | - | Available. |


#### 10.2.16 outages

Outages for bays and equipment. Module: M04 Bays and equipment. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| bay_id | UUID | FK→bays; IDX | Y | - | Reference to bays in this network. |
| equipment_id | UUID | FK→equipment; IDX | Y | - | Reference to equipment in this network. |
| start_at | TIMESTAMPTZ | IDX | N | - | Start at. UTC instant. |
| end_at | TIMESTAMPTZ | IDX | N | - | End at. UTC instant. |
| reason | TEXT | - | N | - | Reason. |
| cleared_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |


#### 10.2.17 bookings

Bookings for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.18 tickets

Tickets for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.19 waitlist

Waitlist for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| earliest | TIMESTAMPTZ | - | N | - | Earliest. UTC instant. |
| latest | TIMESTAMPTZ | - | N | - | Latest. UTC instant. |
| requirements | JSONB | - | N | - | Requirements. |
| offer_until | TIMESTAMPTZ | - | Y | - | Offer until. UTC instant. |


#### 10.2.20 reminders

Reminders for bookings and walk-in queue. Module: M05 Bookings and walk-in queue. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| booking_id | UUID | FK→bookings; IDX | N | - | Reference to bookings in this network. |
| channel | TEXT | - | N | - | Channel. |
| scheduled_at | TIMESTAMPTZ | IDX | N | - | Scheduled at. UTC instant. |
| revision | INTEGER | - | N | - | Revision. |
| delivery_ref | TEXT | IDX | Y | - | Delivery ref. |


#### 10.2.21 inspections

Inspections for intake and key custody. Module: M06 Intake and key custody. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| ticket_id | UUID | FK→tickets; IDX | N | - | Reference to tickets in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| inspector_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| condition_map | JSONB | - | N | - | Condition map. |
| belongings | JSONB | - | N | - | Belongings. |
| acknowledged_at | TIMESTAMPTZ | IDX | Y | - | Acknowledged at. UTC instant. |
| exception_reason | TEXT | - | Y | - | Exception reason. |


#### 10.2.22 photos

Photos for intake and key custody. Module: M06 Intake and key custody. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| stage_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| purpose | TEXT | - | N | - | Purpose. |
| zone | TEXT | - | N | - | Zone. |
| object_ref | TEXT | IDX | N | - | Object ref. |
| checksum | TEXT | - | N | - | Checksum. |
| consent_id | UUID | FK→consents; IDX | N | - | Reference to consents in this network. |
| captured_at | TIMESTAMPTZ | IDX | N | - | Captured at. UTC instant. |
| expires_at | TIMESTAMPTZ | IDX | Y | - | Expires at. UTC instant. |


#### 10.2.23 key_events

Key events for intake and key custody. Module: M06 Intake and key custody. Kind: ledger.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| tag | TEXT | - | N | - | Tag. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| recipient_ref | TEXT | IDX | N | - | Recipient ref. |
| action | TEXT | - | N | - | Action. |
| event_at | TIMESTAMPTZ | IDX | N | - | Event at. UTC instant. |
| previous_id | UUID | FK→key_events; IDX | Y | - | Reference to key events in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |


#### 10.2.24 estimates

Estimates for intake and key custody. Module: M06 Intake and key custody. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| revision | INTEGER | - | N | - | Revision. |
| lines | JSONB | - | N | - | Lines. |
| gross | NUMERIC(18,4) | - | N | - | Gross. In document currency. |
| discount | NUMERIC(18,4) | - | N | - | Discount. In document currency. |
| tax | NUMERIC(18,4) | - | N | - | Tax. In document currency. |
| total | NUMERIC(18,4) | - | N | - | Total. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| evidence_ref | TEXT | IDX | Y | - | Evidence ref. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |
| supersedes_id | UUID | FK→estimates; IDX | Y | - | Reference to estimates in this network. |
| promised_at | TIMESTAMPTZ | IDX | N | - | Promised at. UTC instant. |


#### 10.2.25 jobs

Jobs for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| inspection_id | UUID | FK→inspections; IDX | N | - | Reference to inspections in this network. |
| estimate_id | UUID | FK→estimates; IDX | N | - | Reference to estimates in this network. |
| opened_at | TIMESTAMPTZ | IDX | N | - | Opened at. UTC instant. |
| promised_at | TIMESTAMPTZ | IDX | N | - | Promised at. UTC instant. |
| finished_at | TIMESTAMPTZ | IDX | Y | - | Finished at. UTC instant. |
| lead_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |


#### 10.2.26 stages

Stages for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| service_id | UUID | FK→services; IDX | N | - | Reference to services in this network. |
| sequence_no | INTEGER | IDX | N | - | Sequence no. |
| predecessor_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| planned_min | INTEGER | - | N | - | Planned min. |
| started_at | TIMESTAMPTZ | IDX | Y | - | Started at. UTC instant. |
| ended_at | TIMESTAMPTZ | IDX | Y | - | Ended at. UTC instant. |
| ready_after | TIMESTAMPTZ | - | Y | - | Ready after. UTC instant. |
| checklist | JSONB | - | N | - | Checklist. |


#### 10.2.27 changes

Changes for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| estimate_id | UUID | FK→estimates; IDX | N | - | Reference to estimates in this network. |
| reason | TEXT | - | N | - | Reason. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| decision_at | TIMESTAMPTZ | IDX | Y | - | Decision at. UTC instant. |
| evidence_ref | TEXT | IDX | Y | - | Evidence ref. |
| approved_by_ref | TEXT | IDX | Y | - | Approved by ref. |


#### 10.2.28 stage_events

Stage events for wash and detailing operations. Module: M07 Wash and detailing operations. Kind: ledger.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| stage_id | UUID | FK→stages; IDX | N | - | Reference to stages in this network. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| kind | TEXT | - | N | - | Kind. |
| event_at | TIMESTAMPTZ | IDX | N | - | Event at. UTC instant. |
| reason | TEXT | - | Y | - | Reason. |
| evidence | JSONB | - | N | - | Evidence. |


#### 10.2.29 checks

Checks for quality and collection. Module: M08 Quality and collection. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| stage_id | UUID | FK→stages; IDX | Y | - | Reference to stages in this network. |
| template_revision | INTEGER | - | N | - | Template revision. |
| results | JSONB | - | N | - | Results. |
| reviewer_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| checked_at | TIMESTAMPTZ | IDX | N | - | Checked at. UTC instant. |


#### 10.2.30 reworks

Reworks for quality and collection. Module: M08 Quality and collection. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| check_id | UUID | FK→checks; IDX | N | - | Reference to checks in this network. |
| stage_id | UUID | FK→stages; IDX | N | - | Reference to stages in this network. |
| reason | TEXT | - | N | - | Reason. |
| owner_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| opened_at | TIMESTAMPTZ | IDX | N | - | Opened at. UTC instant. |
| closed_at | TIMESTAMPTZ | IDX | Y | - | Closed at. UTC instant. |


#### 10.2.31 handovers

Handovers for quality and collection. Module: M08 Quality and collection. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.32 incidents

Incidents for quality and collection. Module: M08 Quality and collection. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.33 products

Products for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: master.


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


#### 10.2.34 receipts

Receipts for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.35 standards

Standards for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| product_id | UUID | FK→products; IDX | N | - | Reference to products in this network. |
| service_id | UUID | FK→services; IDX | N | - | Reference to services in this network. |
| class_code | TEXT | IDX | N | - | Class code. |
| expected | NUMERIC(18,6) | - | N | - | Expected. Record source precision and unit. |
| revision | INTEGER | - | N | - | Revision. |


#### 10.2.36 movements

Movements for consumables and purchasing. Module: M09 Consumables and purchasing. Kind: ledger.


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


#### 10.2.37 plans

Plans for memberships and rewards. Module: M10 Memberships and rewards. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| revision | INTEGER | - | N | - | Revision. |
| benefit_service_id | UUID | FK→services; IDX | N | - | Reference to services in this network. |
| included_count | INTEGER | - | N | - | Included count. |
| valid_days | INTEGER | - | N | - | Valid days. |
| price | NUMERIC(18,4) | - | N | - | Price. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| terms | JSONB | - | N | - | Terms. |


#### 10.2.38 memberships

Memberships for memberships and rewards. Module: M10 Memberships and rewards. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| plan_id | UUID | FK→plans; IDX | N | - | Reference to plans in this network. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | Y | - | Reference to vehicles in this network. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| sale_ref | TEXT | IDX | N | - | Sale ref. |


#### 10.2.39 redemptions

Redemptions for memberships and rewards. Module: M10 Memberships and rewards. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| membership_id | UUID | FK→memberships; IDX | N | - | Reference to memberships in this network. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| units | INTEGER | - | N | - | Units. |
| held_until | TIMESTAMPTZ | - | Y | - | Held until. UTC instant. |
| committed_at | TIMESTAMPTZ | IDX | Y | - | Committed at. UTC instant. |
| reversal_ref | TEXT | IDX | Y | - | Reversal ref. |


#### 10.2.40 points

Points for memberships and rewards. Module: M10 Memberships and rewards. Kind: ledger.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this network. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| delta | INTEGER | - | N | - | Delta. |
| reason | TEXT | - | N | - | Reason. |
| prior_id | UUID | FK→points; IDX | Y | - | Reference to points in this network. |
| event_at | TIMESTAMPTZ | IDX | N | - | Event at. UTC instant. |


#### 10.2.41 invoices

Invoices for billing and checkout. Module: M11 Billing and checkout. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.42 lines

Lines for billing and checkout. Module: M11 Billing and checkout. Kind: master.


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


#### 10.2.43 credits

Credits for billing and checkout. Module: M11 Billing and checkout. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| line_id | UUID | FK→lines; IDX | N | - | Reference to lines in this network. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| reason | TEXT | - | N | - | Reason. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this network. |


#### 10.2.44 documents

Documents for billing and checkout. Module: M11 Billing and checkout. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| locale | TEXT | - | N | - | Locale. |
| artifact_ref | TEXT | IDX | N | - | Artifact ref. |
| template_version | INTEGER | - | N | - | Template version. |
| copy_no | INTEGER | IDX | N | - | Copy no. |


#### 10.2.45 payments

Payments for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.46 refunds

Refunds for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| payment_id | UUID | FK→payments; IDX | N | - | Reference to payments in this network. |
| credit_id | UUID | FK→credits; IDX | Y | - | Reference to credits in this network. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| reason | TEXT | - | N | - | Reason. |
| provider_ref | TEXT | IDX | Y | - | Provider ref. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |


#### 10.2.47 shifts

Shifts for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: doc. Status transitions: Appendix H.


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


#### 10.2.48 journals

Journals for payments and reconciliation. Module: M12 Payments and reconciliation. Kind: ledger.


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


#### 10.2.49 accounts

Accounts for fleet accounts. Module: M13 Fleet accounts. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| name | TEXT | - | N | - | Name. |
| credit_limit | NUMERIC(18,4) | - | N | - | Credit limit. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| terms_days | INTEGER | - | N | - | Terms days. |
| active | BOOLEAN | - | N | - | Active. |


#### 10.2.50 fleet_units

Fleet units for fleet accounts. Module: M13 Fleet accounts. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| account_id | UUID | FK→accounts; IDX | N | - | Reference to accounts in this network. |
| vehicle_id | UUID | FK→vehicles; IDX | N | - | Reference to vehicles in this network. |
| valid_from | DATE | - | N | - | Valid from. |
| valid_to | DATE | - | Y | - | Valid to. |
| cost_centre | TEXT | - | N | - | Cost centre. |


#### 10.2.51 authorizations

Authorizations for fleet accounts. Module: M13 Fleet accounts. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| fleet_unit_id | UUID | FK→fleet_units; IDX | N | - | Reference to fleet units in this network. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this network. |
| ceiling | NUMERIC(18,4) | - | N | - | Ceiling. In document currency. |
| approved_scope | JSONB | - | N | - | Approved scope. |
| reference | TEXT | - | N | - | Reference. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |


#### 10.2.52 statements

Statements for fleet accounts. Module: M13 Fleet accounts. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| account_id | UUID | FK→accounts; IDX | N | - | Reference to accounts in this network. |
| period_start | DATE | - | N | - | Period start. |
| period_end | DATE | - | N | - | Period end. |
| total | NUMERIC(18,4) | - | N | - | Total. In document currency. |
| allocations | JSONB | - | N | - | Allocations. |
| settled | NUMERIC(18,4) | - | N | - | Settled. In document currency. |


#### 10.2.53 rosters

Rosters for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| user_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| skills | JSONB | - | N | - | Skills. |


#### 10.2.54 assignments

Assignments for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| roster_id | UUID | FK→rosters; IDX | N | - | Reference to rosters in this network. |
| stage_id | UUID | FK→stages; IDX | N | - | Reference to stages in this network. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |
| share | NUMERIC(18,8) | - | N | - | Share. Store exact rate at event time. |
| exclusive | BOOLEAN | - | N | - | Exclusive. |


#### 10.2.55 time_entries

Time entries for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| assignment_id | UUID | FK→assignments; IDX | N | - | Reference to assignments in this network. |
| clock_in | TIMESTAMPTZ | - | N | - | Clock in. UTC instant. |
| clock_out | TIMESTAMPTZ | - | Y | - | Clock out. UTC instant. |
| paused_min | INTEGER | - | N | - | Paused min. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this network. |


#### 10.2.56 incentives

Incentives for staff scheduling and incentives. Module: M14 Staff scheduling and incentives. Kind: doc. Status transitions: Appendix H.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| invoice_id | UUID | FK→invoices; IDX | N | - | Reference to invoices in this network. |
| user_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| eligible | NUMERIC(18,4) | - | N | - | Eligible. In document currency. |
| rate | NUMERIC(18,8) | - | N | - | Rate. Store exact rate at event time. |
| share | NUMERIC(18,8) | - | N | - | Share. Store exact rate at event time. |
| accrued | NUMERIC(18,4) | - | N | - | Accrued. In document currency. |
| reversal_id | UUID | FK→incentives; IDX | Y | - | Reference to incentives in this network. |


#### 10.2.57 reports

Reports for reporting and integrations. Module: M15 Reporting and integrations. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| owner_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| filters | JSONB | - | N | - | Filters. |
| report_code | TEXT | IDX | N | - | Report code. |
| artifact_ref | TEXT | IDX | Y | - | Artifact ref. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |


#### 10.2.58 messages

Messages for reporting and integrations. Module: M15 Reporting and integrations. Kind: master.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| channel | TEXT | - | N | - | Channel. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| payload_ref | TEXT | IDX | N | - | Payload ref. |
| attempts | INTEGER | - | N | - | Attempts. |
| next_at | TIMESTAMPTZ | IDX | Y | - | Next at. UTC instant. |
| acknowledged_at | TIMESTAMPTZ | IDX | Y | - | Acknowledged at. UTC instant. |


#### 10.2.59 events

Events for reporting and integrations. Module: M15 Reporting and integrations. Kind: ledger.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| provider | TEXT | - | N | - | Provider. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| payload_hash | TEXT | - | N | - | Payload hash. |
| received_at | TIMESTAMPTZ | IDX | N | - | Received at. UTC instant. |
| outcome | TEXT | - | N | - | Outcome. |
| payment_id | UUID | FK→payments; IDX | Y | - | Reference to payments in this network. |


#### 10.2.60 audits

Audits for reporting and integrations. Module: M15 Reporting and integrations. Kind: ledger.


| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, branch scope as applicable; immutable event. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| action | TEXT | - | N | - | Action. |
| target_ref | TEXT | IDX | N | - | Target ref. |
| reason | TEXT | - | Y | - | Reason. |
| outcome | TEXT | - | N | - | Outcome. |
| at_time | TIMESTAMPTZ | - | N | - | At time. UTC instant. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |


### 10.3 Integrity and indexes

Index vehicle lookup by tenant, region and normalized plate. Index active stages by branch, bay and due time. Exclude overlapping active ranges per bay and per exclusive equipment item. A booking may have several allocations. A stage inherits a reserved allocation by reference, without booking the same interval twice. Require exactly one applicable service or package on each rate.


### 10.3.1 Reconciliation

For each active key tag follow the accepted custody chain from intake through transfer and return. Compare open tags with uncollected vehicles. For each product and branch compare opening stock plus signed movements with physical count. Compare invoice totals with applied funds, approved credits and unpaid fleet balances. Publish variances for review without overwriting history.


### 10.4 Transaction boundaries

Acquire bay, equipment and worker locks in consistent identifier order. Hold the old reservation until all proposed replacements succeed. Validate the accepted estimate under lock before opening work. Commit rework links and costs separately from billable lines. On collection lock the job, current custody, authority and financial clearance. Commit handover and return event together. Enqueue external messages in the same transaction and retry delivery independently.


# 11. Entity Relationship Diagram (ERD)

The ERDs are generated from the foreign keys of the data dictionary, so cardinalities always match Section 10.2: ||--o{ mandatory parent with zero or more children; |o--o{ optional parent; ||--|{ header with one or more lines. Standard ownership references (tenant, branch, created_by) are omitted from the drawings for legibility. The first diagram is a conceptual overview of core entities; the following diagrams cover each functional area.


### 11.1 Conceptual Overview

Conceptual ERD of core entities


### 11.2 Branch administration

ERD — Branch administration


### 11.3 Customers and vehicles

ERD — Customers and vehicles


### 11.4 Services and pricing

ERD — Services and pricing

Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): promotions.


### 11.5 Bays and equipment

ERD — Bays and equipment


### 11.6 Bookings and walk-in queue

ERD — Bookings and walk-in queue


### 11.7 Intake and key custody

ERD — Intake and key custody


### 11.8 Wash and detailing operations

ERD — Wash and detailing operations


### 11.9 Quality and collection

ERD — Quality and collection


### 11.10 Consumables and purchasing

ERD — Consumables and purchasing


### 11.11 Memberships and rewards

ERD — Memberships and rewards


### 11.12 Billing and checkout

ERD — Billing and checkout


### 11.13 Payments and reconciliation

ERD — Payments and reconciliation

Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): journals.


### 11.14 Fleet accounts

ERD — Fleet accounts


### 11.15 Staff scheduling and incentives

ERD — Staff scheduling and incentives


### 11.16 Reporting and integrations

ERD — Reporting and integrations

Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): messages.


# 12. System Architecture

Three-tier architecture with modular monolith backend


### 12.1 Presentation

Next.js with TypeScript, Tailwind CSS and shadcn/ui supports the arrival desk, tablet inspections, live production board and finance workspace. Display customer-supplied and verified details distinctly. Retain a persistent job identifier and vehicle summary across staff views.


### 12.2 Business services

FastAPI with Pydantic and SQLAlchemy 2 hosts a modular backend. Capacity owns reservations, production owns stage transitions, quality owns inspection outcomes and billing owns posted amounts. The handover service reads all four before accepting release. Commands must verify role and current resource state on the server.


### 12.3 Storage and delivery

PostgreSQL with row-level security holds authoritative data. Redis supports short-lived caching and board updates. Persist holds and commitments in PostgreSQL so cache loss cannot reopen sold capacity. Use private MinIO or S3 objects for inspection evidence and signed receipts. Background workers deliver committed outbox entries and record outcomes.


### 12.4 Interrupted operation

A timeout leaves the visible command pending. Query the prior operation key before retry. Keep paper custody and receipt references distinct until supervised reconciliation. Reconcile keys and provider outcomes before normal close. A failed printer does not undo a payment.


### 12.5 Deployment

Use Docker Compose for the pilot. Test tenant isolation for shared cloud operation. On-premises deployments require agreed power continuity, protected backups, upgrade ownership and an approved route to external payment and messaging partners.

Docker deployment architecture

Authentication flow. The sequence below shows login, MFA and token use; see the identity and access requirements in Section 7 and Section 19.

Authentication and token sequence

Lock resources in branch and identifier order. Resolve the accepted estimate, completed work, outstanding balance and authorized collector from committed evidence before recording release.

Posting


# 13. System Workflows

This section specifies 17 end-to-end business workflows. Each workflow lists actors, preconditions, trigger, main and alternative flows, exceptions, document statuses, approval gates, database changes, accounting impact, related functional requirements, audit requirements and acceptance criteria. Diagrams are provided for the critical workflows; document state machines are in Appendix H.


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


# 14. User Interface Requirements

The localized application uses Next.js, TypeScript, Tailwind CSS and shadcn/ui. Every screen in this section maps to authorized backend endpoints (Section 14.4); controls for actions the user is not permitted to perform are hidden, and the backend enforces the same permissions.


### 14.1 Desk and bay navigation

Search by booking, queue token, permitted contact or plate plus region. Display make, color and vehicle class for confirmation. Separate requests, confirmed work, in-progress jobs, jobs awaiting review and vehicles awaiting collection. The cashier sees deposit, covered services, approved extras, actual tender and amount remaining. Show blocks with a reason and an authorized next action.

- Branch administration > Branches: Branch administration > Branches (UI-IAM-01)

- Branch administration > Users: Branch administration > Users (UI-IAM-02)

- Branch administration > Grants: Branch administration > Grants (UI-IAM-03)

- Branch administration > Terminals: Branch administration > Terminals (UI-IAM-04)

- Customers and vehicles > Customers: Customers and vehicles > Customers (UI-CRM-01)

- Customers and vehicles > Vehicles: Customers and vehicles > Vehicles (UI-CRM-02)

- Customers and vehicles > Custodians: Customers and vehicles > Custodians (UI-CRM-03)

- Customers and vehicles > Consents: Customers and vehicles > Consents (UI-CRM-04)

- Services and pricing > Services: Services and pricing > Services (UI-CAT-01)

- Services and pricing > Packages: Services and pricing > Packages (UI-CAT-02)

- Services and pricing > Rates: Services and pricing > Rates (UI-CAT-03)

- Services and pricing > Promotions: Services and pricing > Promotions (UI-CAT-04)

- Bays and equipment > Bays: Bays and equipment > Bays (UI-BAY-01)

- Bays and equipment > Allocations: Bays and equipment > Allocations (UI-BAY-02)

- Bays and equipment > Equipment: Bays and equipment > Equipment (UI-BAY-03)

- Bays and equipment > Outages: Bays and equipment > Outages (UI-BAY-04)

- Bookings and walk-in queue > Bookings: Bookings and walk-in queue > Bookings (UI-BKG-01)

- Bookings and walk-in queue > Tickets: Bookings and walk-in queue > Tickets (UI-BKG-02)

- Bookings and walk-in queue > Waitlist: Bookings and walk-in queue > Waitlist (UI-BKG-03)

- Bookings and walk-in queue > Reminders: Bookings and walk-in queue > Reminders (UI-BKG-04)

- Intake and key custody > Inspections: Intake and key custody > Inspections (UI-INT-01)

- Intake and key custody > Photos: Intake and key custody > Photos (UI-INT-02)

- Intake and key custody > Key events: Intake and key custody > Key events (UI-INT-03)

- Intake and key custody > Estimates: Intake and key custody > Estimates (UI-INT-04)

- Wash and detailing operations > Jobs: Wash and detailing operations > Jobs (UI-JOB-01)

- Wash and detailing operations > Stages: Wash and detailing operations > Stages (UI-JOB-02)

- Wash and detailing operations > Changes: Wash and detailing operations > Changes (UI-JOB-03)

- Wash and detailing operations > Stage events: Wash and detailing operations > Stage events (UI-JOB-04)

- Quality and collection > Checks: Quality and collection > Checks (UI-QAC-01)

- Quality and collection > Reworks: Quality and collection > Reworks (UI-QAC-02)

- Quality and collection > Handovers: Quality and collection > Handovers (UI-QAC-03)

- Quality and collection > Incidents: Quality and collection > Incidents (UI-QAC-04)

- Consumables and purchasing > Products: Consumables and purchasing > Products (UI-INV-01)

- Consumables and purchasing > Receipts: Consumables and purchasing > Receipts (UI-INV-02)

- Consumables and purchasing > Standards: Consumables and purchasing > Standards (UI-INV-03)

- Consumables and purchasing > Movements: Consumables and purchasing > Movements (UI-INV-04)

- Memberships and rewards > Plans: Memberships and rewards > Plans (UI-MEM-01)

- Memberships and rewards > Memberships: Memberships and rewards > Memberships (UI-MEM-02)

- Memberships and rewards > Redemptions: Memberships and rewards > Redemptions (UI-MEM-03)

- Memberships and rewards > Points: Memberships and rewards > Points (UI-MEM-04)

- Billing and checkout > Invoices: Billing and checkout > Invoices (UI-BIL-01)

- Billing and checkout > Lines: Billing and checkout > Lines (UI-BIL-02)

- Billing and checkout > Credits: Billing and checkout > Credits (UI-BIL-03)

- Billing and checkout > Documents: Billing and checkout > Documents (UI-BIL-04)

- Payments and reconciliation > Payments: Payments and reconciliation > Payments (UI-PAY-01)

- Payments and reconciliation > Refunds: Payments and reconciliation > Refunds (UI-PAY-02)

- Payments and reconciliation > Shifts: Payments and reconciliation > Shifts (UI-PAY-03)

- Payments and reconciliation > Journals: Payments and reconciliation > Journals (UI-PAY-04)

- Fleet accounts > Accounts: Fleet accounts > Accounts (UI-FLT-01)

- Fleet accounts > Fleet units: Fleet accounts > Fleet units (UI-FLT-02)

- Fleet accounts > Authorizations: Fleet accounts > Authorizations (UI-FLT-03)

- Fleet accounts > Statements: Fleet accounts > Statements (UI-FLT-04)

- Staff scheduling and incentives > Rosters: Staff scheduling and incentives > Rosters (UI-HR-01)

- Staff scheduling and incentives > Assignments: Staff scheduling and incentives > Assignments (UI-HR-02)

- Staff scheduling and incentives > Time entries: Staff scheduling and incentives > Time entries (UI-HR-03)

- Staff scheduling and incentives > Incentives: Staff scheduling and incentives > Incentives (UI-HR-04)

- Reporting and integrations > Reports: Reporting and integrations > Reports (UI-GOV-01)

- Reporting and integrations > Messages: Reporting and integrations > Messages (UI-GOV-02)

- Reporting and integrations > Events: Reporting and integrations > Events (UI-GOV-03)

- Reporting and integrations > Audits: Reporting and integrations > Audits (UI-GOV-04)

- Bookings and walk-in queue > Arrival desk: Bookings and walk-in queue > Arrival desk (UI-BKG-05)

- Intake and key custody > Condition review: Intake and key custody > Condition review (UI-INT-05)

- Wash and detailing operations > Live production board: Wash and detailing operations > Live production board (UI-JOB-05)

- Quality and collection > Collection desk: Quality and collection > Collection desk (UI-QAC-05)

- Billing and checkout > Checkout: Billing and checkout > Checkout (UI-BIL-05)

- Reporting and integrations > Branch performance: Reporting and integrations > Branch performance (UI-GOV-05)

Application navigation map (top-level sidebar groups)

Representative wireframes. The wireframes below are low-fidelity layouts for key screens; final visual design follows the component library and ICT BMC branding.

Wireframe — Reserve a wash (UI-BKG-01)

Wireframe — Bay schedule (UI-BAY-02)

Wireframe — Arrival queue (UI-BKG-02)

Wireframe — Vehicle intake (UI-INT-01)

Wireframe — Customer estimate (UI-INT-04)

Wireframe — Production board (UI-JOB-01)

Wireframe — Extra work request (UI-JOB-03)

Wireframe — Final inspection (UI-QAC-01)

Wireframe — Material use (UI-INV-04)

Wireframe — Prepaid wash plan (UI-MEM-02)

Wireframe — Cashier checkout (UI-BIL-01)

Wireframe — Vehicle collection (UI-QAC-03)

Wireframe — Drawer close (UI-PAY-03)

Wireframe — Fleet statement (UI-FLT-04)


### 14.2 Module-by-Module UI Specifications


#### 14.2.1 M01 Branch administration


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-IAM-01 | Branch administration > Branches | /iam/branches | Keep branch codes unique per operator. | List and record detail. Show code, name en, name km, zone, currency, hours. | Filter, Inspect, activate, retire | iam.branches: API-IAM-001–007 |
| UI-IAM-02 | Branch administration > Users | /iam/users | End active access when a staff account is disabled. | List and record detail. Show login, display name, active, mfa. | Filter, Inspect, disable, verify | iam.users: API-IAM-008–014 |
| UI-IAM-03 | Branch administration > Grants | /iam/grants | Restrict assignments by branch and effective date. | List and record detail. Show user id, branch id, role code, starts at, ends at. | Filter, Inspect, assign, revoke | iam.grants: API-IAM-015–021 |
| UI-IAM-04 | Branch administration > Terminals | /iam/terminals | Bind a reception terminal to one branch. | List and record detail. Show branch id, device ref, printer profile, paired at. | Filter, Inspect, pair, revoke | iam.terminals: API-IAM-022–028 |


#### 14.2.2 M02 Customers and vehicles


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-CRM-01 | Customers and vehicles > Customers | /crm/customers | Support a walk-in without a phone number. | List and record detail. Show name, phone, preferred language, contact token. | Filter, Inspect, register, merge | crm.customers: API-CRM-001–005 |
| UI-CRM-02 | Customers and vehicles > Vehicles | /crm/vehicles | Match normalized plates within the issuing region. | List and record detail. Show registration region, plate, normalized plate, make, colour, class code. | Filter, Inspect, register, verify | crm.vehicles: API-CRM-006–010 |
| UI-CRM-03 | Customers and vehicles > Custodians | /crm/custodians | Separate registered contact from authorized collector. | List and record detail. Show vehicle id, customer id, authority, valid until, proof ref. | Filter, Inspect, assign, revoke | crm.custodians: API-CRM-011–017 |
| UI-CRM-04 | Customers and vehicles > Consents | /crm/consents | Separate service photography from promotional use. | List and record detail. Show customer id, purpose, channel, decision, at time, evidence ref. | Filter, Inspect, record, withdraw | crm.consents: API-CRM-018–022 |


#### 14.2.3 M03 Services and pricing


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-CAT-01 | Services and pricing > Services | /cat/services | Version each service with duration and required bay type. | List and record detail. Show code, name en, name km, category, duration min, bay type. | Filter, Inspect, publish, retire | cat.services: API-CAT-001–007 |
| UI-CAT-02 | Services and pricing > Packages | /cat/packages | Store ordered component stages for each package revision. | List and record detail. Show code, title, revision, contents, valid from, valid to. | Filter, Inspect, publish, retire | cat.packages: API-CAT-008–014 |
| UI-CAT-03 | Services and pricing > Rates | /cat/rates | Resolve exactly one effective rate for vehicle class and branch. | List and record detail. Show service id, package id, class code, branch id, price, currency. | Filter, Inspect, publish, expire | cat.rates: API-CAT-015–021 |
| UI-CAT-04 | Services and pricing > Promotions | /cat/promotions | Restrict discounts to eligible approved lines. | List and record detail. Show code, starts at, ends at, eligible, percent, maximum. | Filter, Inspect, activate, suspend | cat.promotions: API-CAT-022–028 |


#### 14.2.4 M04 Bays and equipment


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-BAY-01 | Bays and equipment > Bays | /bay/bays | Match bay capability and size to the vehicle and stage. | List and record detail. Show branch id, code, capability, max class, active. | Filter, Inspect, activate, block | bay.bays: API-BAY-001–007 |
| UI-BAY-02 | Bays and equipment > Allocations | /bay/allocations | Reject competing active allocations over the same blocked interval. | List and record detail. Show bay id, booking id, stage id, starts at, ends at, hold until. | Filter, Inspect, reserve, release | bay.allocations: API-BAY-008–014 |
| UI-BAY-03 | Bays and equipment > Equipment | /bay/equipment | Reserve scarce equipment for required stage intervals. | List and record detail. Show branch id, asset tag, kind, service due, available. | Filter, Inspect, assign, withdraw | bay.equipment: API-BAY-015–021 |
| UI-BAY-04 | Bays and equipment > Outages | /bay/outages | Record planned and unexpected downtime against one resource. | List and record detail. Show bay id, equipment id, start at, end at, reason, cleared by. | Filter, Inspect, open, close | bay.outages: API-BAY-022–026 |


#### 14.2.5 M05 Bookings and walk-in queue


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-BKG-01 | Bookings and walk-in queue > Bookings | /bkg/bookings | Confirm an appointment only after all required intervals are secured. | List and record detail. Show customer id, vehicle id, branch id, requested at, channel, scope. | Filter, Inspect, reserve, confirm, cancel, reschedule | bkg.bookings: API-BKG-001–009 |
| UI-BKG-02 | Bookings and walk-in queue > Tickets | /bkg/tickets | Create one active queue ticket per arrival. | List and record detail. Show booking id, vehicle id, branch id, token, arrival at, priority reason. | Filter, Inspect, register, call | bkg.tickets: API-BKG-010–014 |
| UI-BKG-03 | Bookings and walk-in queue > Waitlist | /bkg/waitlist | Offer a released interval to compatible waiting requests. | List and record detail. Show customer id, vehicle id, earliest, latest, requirements, offer until. | Filter, Inspect, offer, accept | bkg.waitlist: API-BKG-015–021 |
| UI-BKG-04 | Bookings and walk-in queue > Reminders | /bkg/reminders | Send a reminder only for the latest confirmed schedule. | List and record detail. Show booking id, channel, scheduled at, revision, delivery ref. | Filter, Inspect, dispatch, suppress | bkg.reminders: API-BKG-022–028 |
| UI-BKG-05 | Bookings and walk-in queue > Arrival desk | /bkg/workspace | Arrival desk across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | bkg.bookings: API-BKG-001–009; bkg.tickets: API-BKG-010–014; bay.allocations: API-BAY-008–014 |


#### 14.2.6 M06 Intake and key custody


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-INT-01 | Intake and key custody > Inspections | /int/inspections | Record visible condition by vehicle zone before work. | List and record detail. Show ticket id, vehicle id, inspector id, condition map, belongings, acknowledged at. | Filter, Inspect, record, acknowledge | int.inspections: API-INT-001–005 |
| UI-INT-02 | Intake and key custody > Photos | /int/photos | Bind every image to its visit and permitted purpose. | List and record detail. Show inspection id, stage id, purpose, zone, object ref, checksum. | Filter, Inspect, register, redact | int.photos: API-INT-006–010 |
| UI-INT-03 | Intake and key custody > Key events | /int/key-events | Assign a unique active key tag at check-in. | List and record detail. Show inspection id, tag, actor id, recipient ref, action, event at. | Filter, Inspect, record, reconcile | int.key_events: API-INT-011–014 |
| UI-INT-04 | Intake and key custody > Estimates | /int/estimates | Show itemized scope and total before work begins. | List and record detail. Show inspection id, revision, lines, gross, discount, tax. | Filter, Inspect, submit, accept, decline | int.estimates: API-INT-015–022 |
| UI-INT-05 | Intake and key custody > Condition review | /int/workspace | Condition review across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | int.inspections: API-INT-001–005; int.photos: API-INT-006–010; int.key_events: API-INT-011–014; int.estimates: API-INT-015–022 |


#### 14.2.7 M07 Wash and detailing operations


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-JOB-01 | Wash and detailing operations > Jobs | /job/jobs | Open one active work order per authorized intake. | List and record detail. Show inspection id, estimate id, opened at, promised at, finished at, lead id. | Filter, Inspect, open, start, complete, cancel | job.jobs: API-JOB-001–007 |
| UI-JOB-02 | Wash and detailing operations > Stages | /job/stages | Enforce stage dependencies and recorded waiting periods. | List and record detail. Show job id, service id, sequence no, predecessor id, planned min, started at. | Filter, Inspect, start, complete, pause, resume | job.stages: API-JOB-008–016 |
| UI-JOB-03 | Wash and detailing operations > Changes | /job/changes | Obtain authorization for additional work and revised collection time. | List and record detail. Show job id, estimate id, reason, requested by, decision at, evidence ref. | Filter, Inspect, submit, approve, decline | job.changes: API-JOB-017–024 |
| UI-JOB-04 | Wash and detailing operations > Stage events | /job/stage-events | Record pauses and resumptions without deleting prior events. | List and record detail. Show stage id, actor id, kind, event at, reason, evidence. | Filter, Inspect, record, correct | job.stage_events: API-JOB-025–028 |
| UI-JOB-05 | Wash and detailing operations > Live production board | /job/workspace | Live production board across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | job.jobs: API-JOB-001–007; job.stages: API-JOB-008–016; bay.allocations: API-BAY-008–014; hr.assignments: API-HR-008–014 |


#### 14.2.8 M08 Quality and collection


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-QAC-01 | Quality and collection > Checks | /qac/checks | Apply a service-specific checklist to completed work. | List and record detail. Show job id, stage id, template revision, results, reviewer id, checked at. | Filter, Inspect, record, approve | qac.checks: API-QAC-001–005 |
| UI-QAC-02 | Quality and collection > Reworks | /qac/reworks | Link failed checks to corrective work without new customer charges. | List and record detail. Show check id, stage id, reason, owner id, opened at, closed at. | Filter, Inspect, open, close | qac.reworks: API-QAC-006–010 |
| UI-QAC-03 | Quality and collection > Handovers | /qac/handovers | Verify collection authority, quality and payment clearance together. | List and record detail. Show job id, collector ref, verification ref, key event id, released at, approved by. | Filter, Inspect, verify, release | qac.handovers: API-QAC-011–017 |
| UI-QAC-04 | Quality and collection > Incidents | /qac/incidents | Compare disputed condition with time-stamped intake evidence. | List and record detail. Show job id, zone, description, evidence refs, owner id, decision. | Filter, Inspect, open, resolve | qac.incidents: API-QAC-018–022 |
| UI-QAC-05 | Quality and collection > Collection desk | /qac/workspace | Collection desk across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | qac.checks: API-QAC-001–005; qac.handovers: API-QAC-011–017; int.key_events: API-INT-011–014 |


#### 14.2.9 M09 Consumables and purchasing


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-INV-01 | Consumables and purchasing > Products | /inv/products | Convert purchases to one inventory base unit. | List and record detail. Show sku, label, base unit, pack qty, reorder at, standard cost. | Filter, Inspect, activate, retire | inv.products: API-INV-001–007 |
| UI-INV-02 | Consumables and purchasing > Receipts | /inv/receipts | Reject duplicate supplier deliveries for the same product line. | List and record detail. Show branch id, product id, supplier ref, delivery ref, pack count, batch. | Filter, Inspect, post, reverse | inv.receipts: API-INV-008–014 |
| UI-INV-03 | Consumables and purchasing > Standards | /inv/standards | Version expected material usage by service and class. | List and record detail. Show product id, service id, class code, expected, revision. | Filter, Inspect, publish, retire | inv.standards: API-INV-015–021 |
| UI-INV-04 | Consumables and purchasing > Movements | /inv/movements | Post actual material use once against the stage. | List and record detail. Show product id, branch id, receipt id, stage id, delta, cost. | Filter, Inspect, record, reverse | inv.movements: API-INV-022–025 |


#### 14.2.10 M10 Memberships and rewards


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-MEM-01 | Memberships and rewards > Plans | /mem/plans | Bind prepaid plans to a versioned benefit and validity period. | List and record detail. Show code, revision, benefit service id, included count, valid days, price. | Filter, Inspect, publish, retire | mem.plans: API-MEM-001–007 |
| UI-MEM-02 | Memberships and rewards > Memberships | /mem/memberships | Verify settled purchase before activating prepaid benefits. | List and record detail. Show plan id, customer id, vehicle id, starts at, ends at, sale ref. | Filter, Inspect, activate, suspend | mem.memberships: API-MEM-008–014 |
| UI-MEM-03 | Memberships and rewards > Redemptions | /mem/redemptions | Lock the remaining balance when reserving a wash. | List and record detail. Show membership id, job id, units, held until, committed at, reversal ref. | Filter, Inspect, reserve, commit, release | mem.redemptions: API-MEM-015–022 |
| UI-MEM-04 | Memberships and rewards > Points | /mem/points | Award points only on eligible settled spend. | List and record detail. Show customer id, invoice id, delta, reason, prior id, event at. | Filter, Inspect, award, reverse | mem.points: API-MEM-023–026 |


#### 14.2.11 M11 Billing and checkout


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-BIL-01 | Billing and checkout > Invoices | /bil/invoices | Compute charges from approved billable lines on the server. | List and record detail. Show job id, membership id, currency, subtotal, discount, tax. | Filter, Inspect, issue, void | bil.invoices: API-BIL-001–007 |
| UI-BIL-02 | Billing and checkout > Lines | /bil/lines | Allocate discounts proportionally with deterministic rounding. | List and record detail. Show invoice id, service id, package id, source ref, gross, discount. | Filter, Inspect, calculate, verify | bil.lines: API-BIL-008–014 |
| UI-BIL-03 | Billing and checkout > Credits | /bil/credits | Limit cumulative credits to the original net line. | List and record detail. Show invoice id, line id, amount, reason, approved by, requested by. | Filter, Inspect, approve, post | bil.credits: API-BIL-015–021 |
| UI-BIL-04 | Billing and checkout > Documents | /bil/documents | Archive the issued receipt with original values. | List and record detail. Show invoice id, locale, artifact ref, template version, copy no. | Filter, Inspect, generate, reprint | bil.documents: API-BIL-022–026 |
| UI-BIL-05 | Billing and checkout > Checkout | /bil/workspace | Checkout across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | bil.invoices: API-BIL-001–007; bil.lines: API-BIL-008–014; pay.payments: API-PAY-001–008 |


#### 14.2.12 M12 Payments and reconciliation


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-PAY-01 | Payments and reconciliation > Payments | /pay/payments | Apply a confirmed deposit to one invoice only. | List and record detail. Show invoice id, booking id, method, amount, currency, fx. | Filter, Inspect, submit, verify, apply | pay.payments: API-PAY-001–008 |
| UI-PAY-02 | Payments and reconciliation > Refunds | /pay/refunds | Limit payouts to approved refundable funds. | List and record detail. Show payment id, credit id, amount, reason, provider ref, approved by. | Filter, Inspect, approve, submit, reconcile | pay.refunds: API-PAY-009–016 |
| UI-PAY-03 | Payments and reconciliation > Shifts | /pay/shifts | Calculate expected drawer cash independently of QR funds. | List and record detail. Show branch id, terminal id, cashier id, opening, counted, currency. | Filter, Inspect, open, close | pay.shifts: API-PAY-017–021 |
| UI-PAY-04 | Payments and reconciliation > Journals | /pay/journals | Balance each accounting export by currency and event. | List and record detail. Show event ref, batch ref, account, side, amount, currency. | Filter, Inspect, generate, reverse | pay.journals: API-PAY-022–025 |


#### 14.2.13 M13 Fleet accounts


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-FLT-01 | Fleet accounts > Accounts | /flt/accounts | Check available account credit before accepting deferred payment. | List and record detail. Show name, credit limit, currency, terms days, active. | Filter, Inspect, approve, suspend | flt.accounts: API-FLT-001–007 |
| UI-FLT-02 | Fleet accounts > Fleet units | /flt/fleet-units | Check vehicle enrollment against service date. | List and record detail. Show account id, vehicle id, valid from, valid to, cost centre. | Filter, Inspect, enroll, remove | flt.fleet_units: API-FLT-008–014 |
| UI-FLT-03 | Fleet accounts > Authorizations | /flt/authorizations | Require valid fleet approval for the exact job scope. | List and record detail. Show fleet unit id, job id, ceiling, approved scope, reference, expires at. | Filter, Inspect, approve, revoke | flt.authorizations: API-FLT-015–021 |
| UI-FLT-04 | Fleet accounts > Statements | /flt/statements | Group eligible fleet invoices once per billing cycle. | List and record detail. Show account id, period start, period end, total, allocations, settled. | Filter, Inspect, issue, reconcile | flt.statements: API-FLT-022–028 |


#### 14.2.14 M14 Staff scheduling and incentives


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-HR-01 | Staff scheduling and incentives > Rosters | /hr/rosters | Check assigned staff skills and duty intervals. | List and record detail. Show user id, branch id, starts at, ends at, skills. | Filter, Inspect, publish, withdraw | hr.rosters: API-HR-001–007 |
| UI-HR-02 | Staff scheduling and incentives > Assignments | /hr/assignments | Prevent overlapping exclusive assignments. | List and record detail. Show roster id, stage id, starts at, ends at, share, exclusive. | Filter, Inspect, assign, release | hr.assignments: API-HR-008–014 |
| UI-HR-03 | Staff scheduling and incentives > Time entries | /hr/time-entries | Measure actual labor separately from elapsed bay time. | List and record detail. Show assignment id, clock in, clock out, paused min, approved by. | Filter, Inspect, start, stop, approve | hr.time_entries: API-HR-015–022 |
| UI-HR-04 | Staff scheduling and incentives > Incentives | /hr/incentives | Calculate incentives on eligible settled service revenue. | List and record detail. Show invoice id, user id, eligible, rate, share, accrued. | Filter, Inspect, calculate, approve, reverse | hr.incentives: API-HR-023–030 |


#### 14.2.15 M15 Reporting and integrations


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-GOV-01 | Reporting and integrations > Reports | /gov/reports | Limit operational reports to assigned branches. | List and record detail. Show owner id, filters, report code, artifact ref, expires at. | Filter, Inspect, run, export | gov.reports: API-GOV-001–005 |
| UI-GOV-02 | Reporting and integrations > Messages | /gov/messages | Deduplicate status messages by job and revision. | List and record detail. Show channel, event ref, payload ref, attempts, next at, acknowledged at. | Filter, Inspect, dispatch, retry | gov.messages: API-GOV-006–012 |
| UI-GOV-03 | Reporting and integrations > Events | /gov/events | Authenticate incoming provider events before updating tender. | List and record detail. Show provider, event ref, payload hash, received at, outcome, payment id. | Filter, Inspect, ingest, reconcile | gov.events: API-GOV-013–016 |
| UI-GOV-04 | Reporting and integrations > Audits | /gov/audits | Record sensitive staff actions with actor and branch. | List and record detail. Show actor id, action, target ref, reason, outcome, at time. | Filter, Inspect, record, export | gov.audits: API-GOV-017–020 |
| UI-GOV-05 | Reporting and integrations > Branch performance | /gov/workspace | Branch performance across linked records. | Branch, authorized staff, record reference, vehicle and service context, current state and authorized actions. | Review source, confirm action and reconcile result | gov.reports: API-GOV-001–005; pay.shifts: API-PAY-017–021; flt.statements: API-FLT-022–028 |


#### 14.2.16 Authentication


| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-AUT-01 | Login | /login | Authenticate staff and select an authorized branch. | Login, verification challenge, branch and terminal. | Sign in, verify, sign out | iam.auth: API-IAM-029–032 |


### 14.3 Screen Inventory and Application Sitemap

The application has 67 screens. Routes are prefixed by the locale (/en, /km). Detail routes follow /<list route>/[id] and creation routes /<list route>/new.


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

14.3 Screen Inventory and Application Sitemap


| Screen ID | Module | Sidebar path | Route |
|---|---|---|---|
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

14.3 Screen Inventory and Application Sitemap


| Screen ID | Module | Sidebar path | Route |
|---|---|---|---|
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

14.3 Screen Inventory and Application Sitemap


| Screen ID | Module | Sidebar path | Route |
|---|---|---|---|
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

14.3 Screen Inventory and Application Sitemap


| Screen ID | Module | Sidebar path | Route |
|---|---|---|---|
| UI-INT-05 | M06 Intake and key custody | Intake and key custody > Condition review | /int/workspace |
| UI-JOB-05 | M07 Wash and detailing operations | Wash and detailing operations > Live production board | /job/workspace |
| UI-QAC-05 | M08 Quality and collection | Quality and collection > Collection desk | /qac/workspace |
| UI-BIL-05 | M11 Billing and checkout | Billing and checkout > Checkout | /bil/workspace |
| UI-GOV-05 | M15 Reporting and integrations | Reporting and integrations > Branch performance | /gov/workspace |


### 14.4 UI and API Mapping

Every functional requirement that has a user interface is mapped to its screens; requirements without a screen are backend-only behaviours (listed in Appendix N). Each screen action invokes the endpoints listed for that screen in Section 14.2, and each endpoint carries the permission code shown in Section 15.


| Screen ID | Functional requirements implemented | Endpoints (count) |
|---|---|---|
| UI-IAM-01 | FR-001, FR-002 | 7 |
| UI-IAM-02 | FR-003, FR-004 | 7 |
| UI-IAM-03 | FR-005, FR-006 | 7 |
| UI-IAM-04 | FR-007, FR-008 | 7 |
| UI-CRM-01 | FR-009, FR-010 | 5 |
| UI-CRM-02 | FR-011, FR-012 | 5 |
| UI-CRM-03 | FR-013, FR-014 | 7 |
| UI-CRM-04 | FR-015, FR-016 | 5 |

14.4 UI and API Mapping


| Screen ID | Functional requirements implemented | Endpoints (count) |
|---|---|---|
| UI-CAT-01 | FR-017, FR-018 | 7 |
| UI-CAT-02 | FR-019, FR-020 | 7 |
| UI-CAT-03 | FR-021, FR-022 | 7 |
| UI-CAT-04 | FR-023, FR-024 | 7 |
| UI-BAY-01 | FR-025, FR-026 | 7 |
| UI-BAY-02 | FR-027, FR-028, FR-033 | 7 |
| UI-BAY-03 | FR-029, FR-030 | 7 |
| UI-BAY-04 | FR-031, FR-032 | 5 |
| UI-BKG-01 | FR-034, FR-035, FR-042 | 9 |
| UI-BKG-02 | FR-036, FR-037 | 5 |
| UI-BKG-03 | FR-038, FR-039 | 7 |
| UI-BKG-04 | FR-040, FR-041 | 7 |
| UI-INT-01 | FR-043, FR-044 | 5 |
| UI-INT-02 | FR-045, FR-046 | 5 |
| UI-INT-03 | FR-047, FR-048 | 4 |
| UI-INT-04 | FR-049, FR-050, FR-051 | 8 |
| UI-JOB-01 | FR-052, FR-053, FR-060 | 7 |

14.4 UI and API Mapping


| Screen ID | Functional requirements implemented | Endpoints (count) |
|---|---|---|
| UI-JOB-02 | FR-054, FR-055 | 9 |
| UI-JOB-03 | FR-056, FR-057 | 8 |
| UI-JOB-04 | FR-058, FR-059 | 4 |
| UI-QAC-01 | FR-061, FR-062 | 5 |
| UI-QAC-02 | FR-063, FR-064 | 5 |
| UI-QAC-03 | FR-065, FR-066, FR-069 | 7 |
| UI-QAC-04 | FR-067, FR-068 | 5 |
| UI-INV-01 | FR-070, FR-071 | 7 |
| UI-INV-02 | FR-072, FR-073 | 7 |
| UI-INV-03 | FR-074, FR-075 | 7 |
| UI-INV-04 | FR-076, FR-077, FR-078 | 4 |
| UI-MEM-01 | FR-079, FR-080 | 7 |
| UI-MEM-02 | FR-081, FR-082 | 7 |
| UI-MEM-03 | FR-083, FR-084, FR-087 | 8 |
| UI-MEM-04 | FR-085, FR-086 | 4 |
| UI-BIL-01 | FR-088, FR-089 | 7 |
| UI-BIL-02 | FR-090, FR-091 | 7 |

14.4 UI and API Mapping


| Screen ID | Functional requirements implemented | Endpoints (count) |
|---|---|---|
| UI-BIL-03 | FR-092, FR-093 | 7 |
| UI-BIL-04 | FR-094, FR-095 | 5 |
| UI-PAY-01 | FR-096, FR-097, FR-104 | 8 |
| UI-PAY-02 | FR-098, FR-099 | 8 |
| UI-PAY-03 | FR-100, FR-101 | 5 |
| UI-PAY-04 | FR-102, FR-103 | 4 |
| UI-FLT-01 | FR-105, FR-106 | 7 |
| UI-FLT-02 | FR-107, FR-108 | 7 |
| UI-FLT-03 | FR-109, FR-110 | 7 |
| UI-FLT-04 | FR-111, FR-112 | 7 |
| UI-HR-01 | FR-113, FR-114 | 7 |
| UI-HR-02 | FR-115, FR-116 | 7 |
| UI-HR-03 | FR-117, FR-118 | 8 |
| UI-HR-04 | FR-119, FR-120 | 8 |
| UI-GOV-01 | FR-121, FR-122 | 5 |
| UI-GOV-02 | FR-123, FR-124 | 7 |
| UI-GOV-03 | FR-125, FR-126 | 4 |

14.4 UI and API Mapping


| Screen ID | Functional requirements implemented | Endpoints (count) |
|---|---|---|
| UI-GOV-04 | FR-127, FR-128 | 4 |
| UI-AUT-01 | — | 4 |
| UI-BKG-05 | FR-027, FR-028, FR-033, FR-034, FR-035, FR-036, FR-037, FR-042 | 21 |
| UI-INT-05 | FR-043, FR-044, FR-045, FR-046, FR-047, FR-048, FR-049, FR-050, FR-051 | 22 |
| UI-JOB-05 | FR-027, FR-028, FR-033, FR-052, FR-053, FR-054, FR-055, FR-060, FR-115, FR-116 | 30 |
| UI-QAC-05 | FR-047, FR-048, FR-061, FR-062, FR-065, FR-066, FR-069 | 16 |
| UI-BIL-05 | FR-088, FR-089, FR-090, FR-091, FR-096, FR-097, FR-104 | 22 |
| UI-GOV-05 | FR-100, FR-101, FR-111, FR-112, FR-121, FR-122 | 17 |


# 15. API Specifications


### 15.1 Contract conventions

Use JSON under /api/v1. Derive operator, actor and permitted branch from verified credentials. Require an operation key for all workflow mutations and the current version when modifying an existing record. Return the committed outcome for the same key and payload after rechecking scope. A changed payload under a reused key returns a conflict. Restrict ordinary edits to drafts or permitted master fields.


### 15.1.1 Capacity example

Request the selected vehicle class, required services, branch, desired start and approved estimate revision. Resolve stage sequence, skills, equipment, durations and cleanup intervals on the server. Return allocated intervals and expiry or a conflict with a newly calculated alternative. The browser cannot reserve a blocked asset by omitting it.


### 15.2 M01 Branch administration Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-IAM-001 | GET | /api/v1/branches | List branches (paged, filtered, sorted, scoped). | iam.branches:V | Query: page, page_size, sort, filter, q → 200 Page[BrancheListItem]; 401/403/422. |
| API-IAM-002 | POST | /api/v1/branches | Create branches (draft for documents). | iam.branches:C | BrancheCreate → 201 BrancheRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-IAM-003 | GET | /api/v1/branches/{id} | Get one branches with lines and links. | iam.branches:V | → 200 BrancheRead; 404. |
| API-IAM-004 | PATCH | /api/v1/branches/{id} | Update branches (draft/editable fields only). | iam.branches:U | BrancheUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-005 | POST | /api/v1/branches/{id}/activate | Activate action on branches. | iam.branches:M | ActivateRequest (source ID, version where applicable, parameters) → 200 BrancheRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-006 | POST | /api/v1/branches/{id}/retire | Retire action on branches. | iam.branches:M | RetireRequest (source ID, version where applicable, parameters) → 200 BrancheRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-007 | GET | /api/v1/branches/{id}/history | Read-only view "history" of branches. | iam.branches:V | Query parameters → 200 HistoryResponse. |
| API-IAM-008 | GET | /api/v1/users | List users (paged, filtered, sorted, scoped). | iam.users:V | Query: page, page_size, sort, filter, q → 200 Page[UserListItem]; 401/403/422. |
| API-IAM-009 | POST | /api/v1/users | Create users (draft for documents). | iam.users:C | UserCreate → 201 UserRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-IAM-010 | GET | /api/v1/users/{id} | Get one users with lines and links. | iam.users:V | → 200 UserRead; 404. |
| API-IAM-011 | PATCH | /api/v1/users/{id} | Update users (draft/editable fields only). | iam.users:U | UserUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-012 | POST | /api/v1/users/{id}/disable | Disable action on users. | iam.users:M | DisableRequest (source ID, version where applicable, reason) → 200 UserRead; 409 INVALID_STATE, 422. |

15.2 M01 Branch administration Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-IAM-013 | POST | /api/v1/users/{id}/verify | Verify action on users. | iam.users:M | VerifyRequest (source ID, version where applicable, parameters) → 200 UserRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-014 | GET | /api/v1/users/{id}/history | Read-only view "history" of users. | iam.users:V | Query parameters → 200 HistoryResponse. |
| API-IAM-015 | GET | /api/v1/grants | List grants (paged, filtered, sorted, scoped). | iam.grants:V | Query: page, page_size, sort, filter, q → 200 Page[GrantListItem]; 401/403/422. |
| API-IAM-016 | POST | /api/v1/grants | Create grants (draft for documents). | iam.grants:C | GrantCreate → 201 GrantRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-IAM-017 | GET | /api/v1/grants/{id} | Get one grants with lines and links. | iam.grants:V | → 200 GrantRead; 404. |
| API-IAM-018 | PATCH | /api/v1/grants/{id} | Update grants (draft/editable fields only). | iam.grants:U | GrantUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-019 | POST | /api/v1/grants/{id}/assign | Assign action on grants. | iam.grants:M | AssignRequest (source ID, version where applicable, parameters) → 200 GrantRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-020 | POST | /api/v1/grants/{id}/revoke | Revoke action on grants. | iam.grants:M | RevokeRequest (source ID, version where applicable, reason) → 200 GrantRead; 409 INVALID_STATE, 422. |
| API-IAM-021 | GET | /api/v1/grants/{id}/history | Read-only view "history" of grants. | iam.grants:V | Query parameters → 200 HistoryResponse. |
| API-IAM-022 | GET | /api/v1/terminals | List terminals (paged, filtered, sorted, scoped). | iam.terminals:V | Query: page, page_size, sort, filter, q → 200 Page[TerminalListItem]; 401/403/422. |
| API-IAM-023 | POST | /api/v1/terminals | Create terminals (draft for documents). | iam.terminals:C | TerminalCreate → 201 TerminalRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-IAM-024 | GET | /api/v1/terminals/{id} | Get one terminals with lines and links. | iam.terminals:V | → 200 TerminalRead; 404. |
| API-IAM-025 | PATCH | /api/v1/terminals/{id} | Update terminals (draft/editable fields only). | iam.terminals:U | TerminalUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |

15.2 M01 Branch administration Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-IAM-026 | POST | /api/v1/terminals/{id}/pair | Pair action on terminals. | iam.terminals:M | PairRequest (source ID, version where applicable, parameters) → 200 TerminalRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-027 | POST | /api/v1/terminals/{id}/revoke | Revoke action on terminals. | iam.terminals:M | RevokeRequest (source ID, version where applicable, reason) → 200 TerminalRead; 409 INVALID_STATE, 422. |
| API-IAM-028 | GET | /api/v1/terminals/{id}/history | Read-only view "history" of terminals. | iam.terminals:V | Query parameters → 200 HistoryResponse. |
| API-IAM-029 | POST | /api/v1/auth/login | Login action on staff session. | Public (credential challenge) | LoginRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-030 | POST | /api/v1/auth/challenge | Challenge action on staff session. | Public (credential challenge) | ChallengeRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-031 | POST | /api/v1/auth/refresh | Refresh action on staff session. | Public (credential challenge) | RefreshRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-032 | POST | /api/v1/auth/logout | Logout action on staff session. | Authenticated user (own data) | LogoutRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |


### 15.3 M02 Customers and vehicles Endpoints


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

15.3 M02 Customers and vehicles Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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


### 15.4 M03 Services and pricing Endpoints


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

15.4 M03 Services and pricing Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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

15.4 M03 Services and pricing Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-CAT-025 | PATCH | /api/v1/promotions/{id} | Update promotions (draft/editable fields only). | cat.promotions:U | PromotionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-026 | POST | /api/v1/promotions/{id}/activate | Activate action on promotions. | cat.promotions:M | ActivateRequest (source ID, version where applicable, parameters) → 200 PromotionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-027 | POST | /api/v1/promotions/{id}/suspend | Suspend action on promotions. | cat.promotions:M | SuspendRequest (source ID, version where applicable, parameters) → 200 PromotionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CAT-028 | GET | /api/v1/promotions/{id}/history | Read-only view "history" of promotions. | cat.promotions:V | Query parameters → 200 HistoryResponse. |


### 15.5 M04 Bays and equipment Endpoints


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

15.5 M04 Bays and equipment Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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

15.5 M04 Bays and equipment Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-BAY-024 | POST | /api/v1/outages/{id}/close | Close action on outages. | bay.outages:M | CloseRequest (source ID, version where applicable, parameters) → 200 OutageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-025 | POST | /api/v1/outages/open | Open action on outages. | bay.outages:M | OpenRequest (source ID, version where applicable, parameters) → 200 OutageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BAY-026 | GET | /api/v1/outages/{id}/history | Read-only view "history" of outages. | bay.outages:V | Query parameters → 200 HistoryResponse. |


### 15.6 M05 Bookings and walk-in queue Endpoints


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

15.6 M05 Bookings and walk-in queue Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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

15.6 M05 Bookings and walk-in queue Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-BKG-025 | PATCH | /api/v1/reminders/{id} | Update reminders (draft/editable fields only). | bkg.reminders:U | ReminderUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-BKG-026 | POST | /api/v1/reminders/{id}/dispatch | Dispatch action on reminders. | bkg.reminders:M | DispatchRequest (source ID, version where applicable, parameters) → 200 ReminderRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-BKG-027 | POST | /api/v1/reminders/{id}/suppress | Suppress action on reminders. | bkg.reminders:M | SuppressRequest (source ID, version where applicable, parameters) → 200 ReminderRead; 409 INVALID_STATE, 422. |
| API-BKG-028 | GET | /api/v1/reminders/{id}/history | Read-only view "history" of reminders. | bkg.reminders:V | Query parameters → 200 HistoryResponse. |


### 15.7 M06 Intake and key custody Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-INT-001 | GET | /api/v1/inspections | List inspections (paged, filtered, sorted, scoped). | int.inspections:V | Query: page, page_size, sort, filter, q → 200 Page[InspectionListItem]; 401/403/422. |
| API-INT-002 | GET | /api/v1/inspections/{id} | Get one inspections with lines and links. | int.inspections:V | → 200 InspectionRead; 404. |
| API-INT-003 | POST | /api/v1/inspections/{id}/acknowledge | Capture dated acceptance and the exact record revision. | int.inspections:M | AcknowledgeRequest (source ID, version where applicable, parameters) → 200 InspectionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-004 | POST | /api/v1/inspections/record | Record action on inspections. | int.inspections:M | RecordRequest (source ID, version where applicable, parameters) → 200 InspectionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-005 | GET | /api/v1/inspections/{id}/history | Read-only view "history" of inspections. | int.inspections:V | Query parameters → 200 HistoryResponse. |
| API-INT-006 | GET | /api/v1/photos | List photos (paged, filtered, sorted, scoped). | int.photos:V | Query: page, page_size, sort, filter, q → 200 Page[PhotoListItem]; 401/403/422. |
| API-INT-007 | GET | /api/v1/photos/{id} | Get one photos with lines and links. | int.photos:V | → 200 PhotoRead; 404. |
| API-INT-008 | POST | /api/v1/photos/{id}/redact | Redact action on photos. | int.photos:M | RedactRequest (source ID, version where applicable, parameters) → 200 PhotoRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-009 | POST | /api/v1/photos/register | Register action on photos. | int.photos:M | RegisterRequest (source ID, version where applicable, parameters) → 200 PhotoRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-010 | GET | /api/v1/photos/{id}/history | Read-only view "history" of photos. | int.photos:V | Query parameters → 200 HistoryResponse. |
| API-INT-011 | GET | /api/v1/key-events | List key events (paged, filtered, sorted, scoped). | int.key_events:V | Query: page, page_size, sort, filter, q → 200 Page[KeyEventListItem]; 401/403/422. |
| API-INT-012 | GET | /api/v1/key-events/{id} | Get one key events with lines and links. | int.key_events:V | → 200 KeyEventRead; 404. |

15.7 M06 Intake and key custody Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-INT-013 | POST | /api/v1/key-events/{id}/reconcile | Compare source and committed events before applying a correction. | int.key_events:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 KeyEventRead; 409 INVALID_STATE, 422. |
| API-INT-014 | POST | /api/v1/key-events/record | Record action on key events. | int.key_events:M | RecordRequest (source ID, version where applicable, parameters) → 200 KeyEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-015 | GET | /api/v1/estimates | List estimates (paged, filtered, sorted, scoped). | int.estimates:V | Query: page, page_size, sort, filter, q → 200 Page[EstimateListItem]; 401/403/422. |
| API-INT-016 | POST | /api/v1/estimates | Create estimates (draft for documents). | int.estimates:C | EstimateCreate → 201 EstimateRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-INT-017 | GET | /api/v1/estimates/{id} | Get one estimates with lines and links. | int.estimates:V | → 200 EstimateRead; 404. |
| API-INT-018 | PATCH | /api/v1/estimates/{id} | Update estimates (draft/editable fields only). | int.estimates:U | EstimateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-INT-019 | POST | /api/v1/estimates/{id}/submit | Submit action on estimates. | int.estimates:M | SubmitRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-INT-020 | POST | /api/v1/estimates/{id}/accept | Accept action on estimates. | int.estimates:M | AcceptRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INT-021 | POST | /api/v1/estimates/{id}/decline | Decline action on estimates. | int.estimates:M | DeclineRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE, 422. |
| API-INT-022 | GET | /api/v1/estimates/{id}/history | Read-only view "history" of estimates. | int.estimates:V | Query parameters → 200 HistoryResponse. |


### 15.8 M07 Wash and detailing operations Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-JOB-001 | GET | /api/v1/jobs | List jobs (paged, filtered, sorted, scoped). | job.jobs:V | Query: page, page_size, sort, filter, q → 200 Page[JobListItem]; 401/403/422. |
| API-JOB-002 | GET | /api/v1/jobs/{id} | Get one jobs with lines and links. | job.jobs:V | → 200 JobRead; 404. |
| API-JOB-003 | POST | /api/v1/jobs/{id}/start | Start action on jobs. | job.jobs:M | StartRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-JOB-004 | POST | /api/v1/jobs/{id}/complete | Complete action on jobs. | job.jobs:M | CompleteRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-005 | POST | /api/v1/jobs/{id}/cancel | Cancel action on jobs. | job.jobs:M | CancelRequest (source ID, version where applicable, reason) → 200 JobRead; 409 INVALID_STATE, 422. |
| API-JOB-006 | POST | /api/v1/jobs/open | Open action on jobs. | job.jobs:M | OpenRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-007 | GET | /api/v1/jobs/{id}/history | Read-only view "history" of jobs. | job.jobs:V | Query parameters → 200 HistoryResponse. |
| API-JOB-008 | GET | /api/v1/stages | List stages (paged, filtered, sorted, scoped). | job.stages:V | Query: page, page_size, sort, filter, q → 200 Page[StageListItem]; 401/403/422. |
| API-JOB-009 | POST | /api/v1/stages | Create stages (draft for documents). | job.stages:C | StageCreate → 201 StageRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-JOB-010 | GET | /api/v1/stages/{id} | Get one stages with lines and links. | job.stages:V | → 200 StageRead; 404. |
| API-JOB-011 | PATCH | /api/v1/stages/{id} | Update stages (draft/editable fields only). | job.stages:U | StageUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |

15.8 M07 Wash and detailing operations Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-JOB-012 | POST | /api/v1/stages/{id}/start | Start action on stages. | job.stages:M | StartRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-JOB-013 | POST | /api/v1/stages/{id}/complete | Complete action on stages. | job.stages:M | CompleteRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-014 | POST | /api/v1/stages/{id}/pause | Pause action on stages. | job.stages:M | PauseRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-015 | POST | /api/v1/stages/{id}/resume | Resume action on stages. | job.stages:M | ResumeRequest (source ID, version where applicable, parameters) → 200 StageRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-016 | GET | /api/v1/stages/{id}/history | Read-only view "history" of stages. | job.stages:V | Query parameters → 200 HistoryResponse. |
| API-JOB-017 | GET | /api/v1/changes | List changes (paged, filtered, sorted, scoped). | job.changes:V | Query: page, page_size, sort, filter, q → 200 Page[ChangeListItem]; 401/403/422. |
| API-JOB-018 | POST | /api/v1/changes | Create changes (draft for documents). | job.changes:C | ChangeCreate → 201 ChangeRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-JOB-019 | GET | /api/v1/changes/{id} | Get one changes with lines and links. | job.changes:V | → 200 ChangeRead; 404. |
| API-JOB-020 | PATCH | /api/v1/changes/{id} | Update changes (draft/editable fields only). | job.changes:U | ChangeUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-021 | POST | /api/v1/changes/{id}/submit | Submit action on changes. | job.changes:M | SubmitRequest (source ID, version where applicable, parameters) → 200 ChangeRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-JOB-022 | POST | /api/v1/changes/{id}/approve | Check approval limit and separation of duties before recording the decision. | job.changes:M | ApproveRequest (source ID, version where applicable, parameters) → 200 ChangeRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.8 M07 Wash and detailing operations Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-JOB-023 | POST | /api/v1/changes/{id}/decline | Decline action on changes. | job.changes:M | DeclineRequest (source ID, version where applicable, parameters) → 200 ChangeRead; 409 INVALID_STATE, 422. |
| API-JOB-024 | GET | /api/v1/changes/{id}/history | Read-only view "history" of changes. | job.changes:V | Query parameters → 200 HistoryResponse. |
| API-JOB-025 | GET | /api/v1/stage-events | List stage events (paged, filtered, sorted, scoped). | job.stage_events:V | Query: page, page_size, sort, filter, q → 200 Page[StageEventListItem]; 401/403/422. |
| API-JOB-026 | GET | /api/v1/stage-events/{id} | Get one stage events with lines and links. | job.stage_events:V | → 200 StageEventRead; 404. |
| API-JOB-027 | POST | /api/v1/stage-events/{id}/correct | Correct action on stage events. | job.stage_events:M | CorrectRequest (source ID, version where applicable, parameters) → 200 StageEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-JOB-028 | POST | /api/v1/stage-events/record | Record action on stage events. | job.stage_events:M | RecordRequest (source ID, version where applicable, parameters) → 200 StageEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |


### 15.9 M08 Quality and collection Endpoints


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

15.9 M08 Quality and collection Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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


### 15.10 M09 Consumables and purchasing Endpoints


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

15.10 M09 Consumables and purchasing Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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

15.10 M09 Consumables and purchasing Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-INV-024 | POST | /api/v1/movements/{id}/reverse | Append a compensating event with the original reference and reason. | inv.movements:M | ReverseRequest (source ID, version where applicable, reason) → 200 MovementRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-025 | POST | /api/v1/movements/record | Record action on movements. | inv.movements:M | RecordRequest (source ID, version where applicable, parameters) → 200 MovementRead; 409 INVALID_STATE, 422. Idempotency-Key. |


### 15.11 M10 Memberships and rewards Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-MEM-001 | GET | /api/v1/plans | List plans (paged, filtered, sorted, scoped). | mem.plans:V | Query: page, page_size, sort, filter, q → 200 Page[PlanListItem]; 401/403/422. |
| API-MEM-002 | POST | /api/v1/plans | Create plans (draft for documents). | mem.plans:C | PlanCreate → 201 PlanRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-MEM-003 | GET | /api/v1/plans/{id} | Get one plans with lines and links. | mem.plans:V | → 200 PlanRead; 404. |
| API-MEM-004 | PATCH | /api/v1/plans/{id} | Update plans (draft/editable fields only). | mem.plans:U | PlanUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-005 | POST | /api/v1/plans/{id}/publish | Publish action on plans. | mem.plans:M | PublishRequest (source ID, version where applicable, parameters) → 200 PlanRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-006 | POST | /api/v1/plans/{id}/retire | Retire action on plans. | mem.plans:M | RetireRequest (source ID, version where applicable, parameters) → 200 PlanRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-007 | GET | /api/v1/plans/{id}/history | Read-only view "history" of plans. | mem.plans:V | Query parameters → 200 HistoryResponse. |
| API-MEM-008 | GET | /api/v1/memberships | List memberships (paged, filtered, sorted, scoped). | mem.memberships:V | Query: page, page_size, sort, filter, q → 200 Page[MembershipListItem]; 401/403/422. |
| API-MEM-009 | POST | /api/v1/memberships | Create memberships (draft for documents). | mem.memberships:C | MembershipCreate → 201 MembershipRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-MEM-010 | GET | /api/v1/memberships/{id} | Get one memberships with lines and links. | mem.memberships:V | → 200 MembershipRead; 404. |
| API-MEM-011 | PATCH | /api/v1/memberships/{id} | Update memberships (draft/editable fields only). | mem.memberships:U | MembershipUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |

15.11 M10 Memberships and rewards Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-MEM-012 | POST | /api/v1/memberships/{id}/activate | Activate action on memberships. | mem.memberships:M | ActivateRequest (source ID, version where applicable, parameters) → 200 MembershipRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-013 | POST | /api/v1/memberships/{id}/suspend | Suspend action on memberships. | mem.memberships:M | SuspendRequest (source ID, version where applicable, parameters) → 200 MembershipRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-014 | GET | /api/v1/memberships/{id}/history | Read-only view "history" of memberships. | mem.memberships:V | Query parameters → 200 HistoryResponse. |
| API-MEM-015 | GET | /api/v1/redemptions | List redemptions (paged, filtered, sorted, scoped). | mem.redemptions:V | Query: page, page_size, sort, filter, q → 200 Page[RedemptionListItem]; 401/403/422. |
| API-MEM-016 | POST | /api/v1/redemptions | Create redemptions (draft for documents). | mem.redemptions:C | RedemptionCreate → 201 RedemptionRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-MEM-017 | GET | /api/v1/redemptions/{id} | Get one redemptions with lines and links. | mem.redemptions:V | → 200 RedemptionRead; 404. |
| API-MEM-018 | PATCH | /api/v1/redemptions/{id} | Update redemptions (draft/editable fields only). | mem.redemptions:U | RedemptionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-019 | POST | /api/v1/redemptions/{id}/reserve | Lock availability and return a dated claim or a conflict. | mem.redemptions:M | ReserveRequest (source ID, version where applicable, parameters) → 200 RedemptionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-020 | POST | /api/v1/redemptions/{id}/commit | Commit action on redemptions. | mem.redemptions:M | CommitRequest (source ID, version where applicable, parameters) → 200 RedemptionRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-MEM-021 | POST | /api/v1/redemptions/{id}/release | Verify release gates and record the final disposition once. | mem.redemptions:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 RedemptionRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.11 M10 Memberships and rewards Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-MEM-022 | GET | /api/v1/redemptions/{id}/history | Read-only view "history" of redemptions. | mem.redemptions:V | Query parameters → 200 HistoryResponse. |
| API-MEM-023 | GET | /api/v1/points | List points (paged, filtered, sorted, scoped). | mem.points:V | Query: page, page_size, sort, filter, q → 200 Page[PointListItem]; 401/403/422. |
| API-MEM-024 | GET | /api/v1/points/{id} | Get one points with lines and links. | mem.points:V | → 200 PointRead; 404. |
| API-MEM-025 | POST | /api/v1/points/{id}/reverse | Append a compensating event with the original reference and reason. | mem.points:M | ReverseRequest (source ID, version where applicable, reason) → 200 PointRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-MEM-026 | POST | /api/v1/points/award | Award action on points. | mem.points:M | AwardRequest (source ID, version where applicable, parameters) → 200 PointRead; 409 INVALID_STATE, 422. Idempotency-Key. |


### 15.12 M11 Billing and checkout Endpoints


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

15.12 M11 Billing and checkout Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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

15.12 M11 Billing and checkout Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-BIL-024 | POST | /api/v1/documents/{id}/reprint | Reprint action on documents. | bil.documents:M | ReprintRequest (source ID, version where applicable, parameters) → 200 DocumentRead; 409 INVALID_STATE, 422. |
| API-BIL-025 | POST | /api/v1/documents/generate | Generate action on documents. | bil.documents:M | GenerateRequest (source ID, version where applicable, parameters) → 200 DocumentRead / 202 job; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-BIL-026 | GET | /api/v1/documents/{id}/history | Read-only view "history" of documents. | bil.documents:V | Query parameters → 200 HistoryResponse. |


### 15.13 M12 Payments and reconciliation Endpoints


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

15.13 M12 Payments and reconciliation Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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

15.13 M12 Payments and reconciliation Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-PAY-024 | POST | /api/v1/journals/{id}/reverse | Append a compensating event with the original reference and reason. | pay.journals:M | ReverseRequest (source ID, version where applicable, reason) → 200 JournalRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-025 | POST | /api/v1/journals/generate | Generate action on journals. | pay.journals:M | GenerateRequest (source ID, version where applicable, parameters) → 200 JournalRead / 202 job; 409 INVALID_STATE, 422. Idempotency-Key. |


### 15.14 M13 Fleet accounts Endpoints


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

15.14 M13 Fleet accounts Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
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

15.14 M13 Fleet accounts Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-FLT-022 | GET | /api/v1/statements | List statements (paged, filtered, sorted, scoped). | flt.statements:V | Query: page, page_size, sort, filter, q → 200 Page[StatementListItem]; 401/403/422. |
| API-FLT-023 | POST | /api/v1/statements | Create statements (draft for documents). | flt.statements:C | StatementCreate → 201 StatementRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-FLT-024 | GET | /api/v1/statements/{id} | Get one statements with lines and links. | flt.statements:V | → 200 StatementRead; 404. |
| API-FLT-025 | PATCH | /api/v1/statements/{id} | Update statements (draft/editable fields only). | flt.statements:U | StatementUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-026 | POST | /api/v1/statements/{id}/issue | Issue action on statements. | flt.statements:M | IssueRequest (source ID, version where applicable, parameters) → 200 StatementRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FLT-027 | POST | /api/v1/statements/{id}/reconcile | Compare source and committed events before applying a correction. | flt.statements:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 StatementRead; 409 INVALID_STATE, 422. |
| API-FLT-028 | GET | /api/v1/statements/{id}/history | Read-only view "history" of statements. | flt.statements:V | Query parameters → 200 HistoryResponse. |


### 15.15 M14 Staff scheduling and incentives Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-HR-001 | GET | /api/v1/rosters | List rosters (paged, filtered, sorted, scoped). | hr.rosters:V | Query: page, page_size, sort, filter, q → 200 Page[RosterListItem]; 401/403/422. |
| API-HR-002 | POST | /api/v1/rosters | Create rosters (draft for documents). | hr.rosters:C | RosterCreate → 201 RosterRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-003 | GET | /api/v1/rosters/{id} | Get one rosters with lines and links. | hr.rosters:V | → 200 RosterRead; 404. |
| API-HR-004 | PATCH | /api/v1/rosters/{id} | Update rosters (draft/editable fields only). | hr.rosters:U | RosterUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-HR-005 | POST | /api/v1/rosters/{id}/publish | Publish action on rosters. | hr.rosters:M | PublishRequest (source ID, version where applicable, parameters) → 200 RosterRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-006 | POST | /api/v1/rosters/{id}/withdraw | Withdraw action on rosters. | hr.rosters:M | WithdrawRequest (source ID, version where applicable, parameters) → 200 RosterRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-007 | GET | /api/v1/rosters/{id}/history | Read-only view "history" of rosters. | hr.rosters:V | Query parameters → 200 HistoryResponse. |
| API-HR-008 | GET | /api/v1/assignments | List assignments (paged, filtered, sorted, scoped). | hr.assignments:V | Query: page, page_size, sort, filter, q → 200 Page[AssignmentListItem]; 401/403/422. |
| API-HR-009 | POST | /api/v1/assignments | Create assignments (draft for documents). | hr.assignments:C | AssignmentCreate → 201 AssignmentRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-010 | GET | /api/v1/assignments/{id} | Get one assignments with lines and links. | hr.assignments:V | → 200 AssignmentRead; 404. |
| API-HR-011 | PATCH | /api/v1/assignments/{id} | Update assignments (draft/editable fields only). | hr.assignments:U | AssignmentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |

15.15 M14 Staff scheduling and incentives Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-HR-012 | POST | /api/v1/assignments/{id}/assign | Assign action on assignments. | hr.assignments:M | AssignRequest (source ID, version where applicable, parameters) → 200 AssignmentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-013 | POST | /api/v1/assignments/{id}/release | Verify release gates and record the final disposition once. | hr.assignments:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 AssignmentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-014 | GET | /api/v1/assignments/{id}/history | Read-only view "history" of assignments. | hr.assignments:V | Query parameters → 200 HistoryResponse. |
| API-HR-015 | GET | /api/v1/time-entries | List time entries (paged, filtered, sorted, scoped). | hr.time_entries:V | Query: page, page_size, sort, filter, q → 200 Page[TimeEntrieListItem]; 401/403/422. |
| API-HR-016 | POST | /api/v1/time-entries | Create time entries (draft for documents). | hr.time_entries:C | TimeEntrieCreate → 201 TimeEntrieRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-017 | GET | /api/v1/time-entries/{id} | Get one time entries with lines and links. | hr.time_entries:V | → 200 TimeEntrieRead; 404. |
| API-HR-018 | PATCH | /api/v1/time-entries/{id} | Update time entries (draft/editable fields only). | hr.time_entries:U | TimeEntrieUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-HR-019 | POST | /api/v1/time-entries/{id}/start | Start action on time entries. | hr.time_entries:M | StartRequest (source ID, version where applicable, parameters) → 200 TimeEntrieRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-HR-020 | POST | /api/v1/time-entries/{id}/stop | Stop action on time entries. | hr.time_entries:M | StopRequest (source ID, version where applicable, parameters) → 200 TimeEntrieRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-021 | POST | /api/v1/time-entries/{id}/approve | Check approval limit and separation of duties before recording the decision. | hr.time_entries:M | ApproveRequest (source ID, version where applicable, parameters) → 200 TimeEntrieRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.15 M14 Staff scheduling and incentives Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-HR-022 | GET | /api/v1/time-entries/{id}/history | Read-only view "history" of time entries. | hr.time_entries:V | Query parameters → 200 HistoryResponse. |
| API-HR-023 | GET | /api/v1/incentives | List incentives (paged, filtered, sorted, scoped). | hr.incentives:V | Query: page, page_size, sort, filter, q → 200 Page[IncentiveListItem]; 401/403/422. |
| API-HR-024 | POST | /api/v1/incentives | Create incentives (draft for documents). | hr.incentives:C | IncentiveCreate → 201 IncentiveRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-HR-025 | GET | /api/v1/incentives/{id} | Get one incentives with lines and links. | hr.incentives:V | → 200 IncentiveRead; 404. |
| API-HR-026 | PATCH | /api/v1/incentives/{id} | Update incentives (draft/editable fields only). | hr.incentives:U | IncentiveUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-HR-027 | POST | /api/v1/incentives/{id}/calculate | Compute all applicable amounts from versioned inputs on the server. | hr.incentives:M | CalculateRequest (source ID, version where applicable, parameters) → 200 IncentiveRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-028 | POST | /api/v1/incentives/{id}/approve | Check approval limit and separation of duties before recording the decision. | hr.incentives:M | ApproveRequest (source ID, version where applicable, parameters) → 200 IncentiveRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-029 | POST | /api/v1/incentives/{id}/reverse | Append a compensating event with the original reference and reason. | hr.incentives:M | ReverseRequest (source ID, version where applicable, reason) → 200 IncentiveRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-HR-030 | GET | /api/v1/incentives/{id}/history | Read-only view "history" of incentives. | hr.incentives:V | Query parameters → 200 HistoryResponse. |


### 15.16 M15 Reporting and integrations Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-GOV-001 | GET | /api/v1/reports | List reports (paged, filtered, sorted, scoped). | gov.reports:V | Query: page, page_size, sort, filter, q → 200 Page[ReportListItem]; 401/403/422. |
| API-GOV-002 | GET | /api/v1/reports/{id} | Get one reports with lines and links. | gov.reports:V | → 200 ReportRead; 404. |
| API-GOV-003 | POST | /api/v1/reports/{id}/export | Export action on reports. | gov.reports:M | ExportRequest (source ID, version where applicable, parameters) → 200 ReportRead / 202 job; 409 INVALID_STATE, 422. |
| API-GOV-004 | POST | /api/v1/reports/run | Run action on reports. | gov.reports:M | RunRequest (source ID, version where applicable, parameters) → 200 ReportRead / 202 job; 409 INVALID_STATE, 422. |
| API-GOV-005 | GET | /api/v1/reports/{id}/history | Read-only view "history" of reports. | gov.reports:V | Query parameters → 200 HistoryResponse. |
| API-GOV-006 | GET | /api/v1/messages | List messages (paged, filtered, sorted, scoped). | gov.messages:V | Query: page, page_size, sort, filter, q → 200 Page[MessageListItem]; 401/403/422. |
| API-GOV-007 | POST | /api/v1/messages | Create messages (draft for documents). | gov.messages:C | MessageCreate → 201 MessageRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-GOV-008 | GET | /api/v1/messages/{id} | Get one messages with lines and links. | gov.messages:V | → 200 MessageRead; 404. |
| API-GOV-009 | PATCH | /api/v1/messages/{id} | Update messages (draft/editable fields only). | gov.messages:U | MessageUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. Idempotency-Key. |
| API-GOV-010 | POST | /api/v1/messages/{id}/dispatch | Dispatch action on messages. | gov.messages:M | DispatchRequest (source ID, version where applicable, parameters) → 200 MessageRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-GOV-011 | POST | /api/v1/messages/{id}/retry | Retry action on messages. | gov.messages:M | RetryRequest (source ID, version where applicable, parameters) → 200 MessageRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.16 M15 Reporting and integrations Endpoints


| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-GOV-012 | GET | /api/v1/messages/{id}/history | Read-only view "history" of messages. | gov.messages:V | Query parameters → 200 HistoryResponse. |
| API-GOV-013 | GET | /api/v1/events | List events (paged, filtered, sorted, scoped). | gov.events:V | Query: page, page_size, sort, filter, q → 200 Page[EventListItem]; 401/403/422. |
| API-GOV-014 | GET | /api/v1/events/{id} | Get one events with lines and links. | gov.events:V | → 200 EventRead; 404. |
| API-GOV-015 | POST | /api/v1/events/{id}/reconcile | Compare source and committed events before applying a correction. | gov.events:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 EventRead; 409 INVALID_STATE, 422. |
| API-GOV-016 | POST | /api/v1/events/ingest | Authenticate and deduplicate the provider event before assigning a settlement. | gov.events:M | IngestRequest (source ID, version where applicable, parameters) → 200 EventRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-GOV-017 | GET | /api/v1/audits | List audits (paged, filtered, sorted, scoped). | gov.audits:V | Query: page, page_size, sort, filter, q → 200 Page[AuditListItem]; 401/403/422. |
| API-GOV-018 | GET | /api/v1/audits/{id} | Get one audits with lines and links. | gov.audits:V | → 200 AuditRead; 404. |
| API-GOV-019 | POST | /api/v1/audits/{id}/export | Export action on audits. | gov.audits:M | ExportRequest (source ID, version where applicable, parameters) → 200 AuditRead / 202 job; 409 INVALID_STATE, 422. |
| API-GOV-020 | POST | /api/v1/audits/record | Record action on audits. | gov.audits:M | RecordRequest (source ID, version where applicable, parameters) → 200 AuditRead; 409 INVALID_STATE, 422. Idempotency-Key. |


### 15.17 Example booking to release

Short references stand for synthetic IDs. Intermediate steps follow WF-01. Each row is a separate authorized operation.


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


# 16. Role and Permission Matrix

Module grants set upper limits. Branch, shift, ownership, approval limits and resource rules in Section 16 further restrict commands.


### 16.1 Roles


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


### 16.2 Role-by-Module Permission Matrix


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

Permission catalogue. The backend defines 198 permission codes (one per resource and action letter used by an endpoint). Examples: bay.allocations:C, bay.allocations:M, bay.allocations:U, bay.allocations:V, bay.bays:C, bay.bays:M. The full list is generated from the API inventory (Appendix D) and seeded by migration.


### 16.3 Effective permissions

Intersect module permissions with branch, shift, resource ownership, action, record state and permitted fields. Deny unlisted actions. Advisers record customer decisions and cannot approve extras on behalf of the customer. Detailers see assigned stages and necessary condition evidence only. A cashier may request a credit but may never approve their own request.


### 16.4 Independent review

Only authorized managers may approve exceptional release, drawer variance and refunds within assigned limits. Require a separate reviewer where premium inspection policy applies. Preserve actor, reason and supporting evidence. Financial exceptions cannot override a failed mandatory quality check or unverified collector.


### 16.5 Service accounts

Restrict workers to assigned channels and provider callbacks. Disable interactive login for workers. Public displays receive a separate anonymous queue projection. Customers do not obtain direct access to internal endpoints.


# 17. Data Validation Rules

Require a customer or guest reference, vehicle, branch and active service revision. Validate positive durations and quantities, explicit units, branch hours and capability. Reject out-of-sequence stages, double redemption, missing consent and unexplained manual price changes. Recalculate money using decimal arithmetic. Require a reference and reason for every correction.


# 18. Error Handling


| Response | Staff action | Guaranteed outcome |
|---|---|---|
| 403 SCOPE_DENIED | Switch to an assigned branch | No protected details returned |
| 409 RESOURCE_BUSY | Choose a new interval | Original confirmation remains |
| 409 KEY_CONFLICT | Reconcile physical custody | No second holder created |
| 409 STALE_SCOPE | Reopen latest estimate | Unapproved work remains blocked |
| 422 QC_REQUIRED | Complete reinspection | No collection event |
| 409 PAYMENT_PENDING | Check provider status | No duplicate transfer |
| 503 SERVICE_UNAVAILABLE | Follow numbered fallback procedure | No false confirmation |


# 19. Security Requirements

Use short-lived JWT sessions with revocation and role-based authorization. Require separate access checks for each photo request, export and custody action. Preserve denied decisions without storing raw credentials. The operator must approve retention, messaging, evidence release and incident response policies.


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

19. Security Requirements


| SEC ID | Category | Attribute | Measurable Requirement Specification |
|---|---|---|---|
| SEC-21 | Privacy | Retention | Exclude all held incident evidence from routine deletion tests. |
| SEC-22 | Storage | Transport | Reject unencrypted external access to staff and evidence endpoints. |
| SEC-23 | Storage | Secrets | Verify replacement of provider credentials without exposing values to clients. |
| SEC-24 | Storage | Backup | Encrypt backup objects and test access denial for ordinary staff. |
| SEC-25 | Auditability | History | Retain actor, branch, time, target, reason and outcome for all controlled exceptions. |
| SEC-26 | Auditability | Immutability | Deny modification or deletion of posted audit events by operational accounts. |
| SEC-27 | Auditability | Logging | Require zero synthetic customer contacts or access tokens in application log scans. |


# 20. Reporting Requirements

Use local intervals with an exclusive end and show branch scope, generation time, currency, filter values and cutoff. Aggregate currencies separately unless an approved reporting rate is supplied. Show unavailable for a zero denominator. Mark provisional figures while settlement or inventory exceptions remain.


### 20.1 Report Catalogue


| Report ID | Report Title | Domain | Mandatory Parameters | Output Columns and Aggregations |
|---|---|---|---|---|
| RPT-01 | Daily sales | Billing and checkout | Authorized branches, local date interval and cutoff | branch, services, discounts, tax, net |
| RPT-02 | Package mix | Billing and checkout | Authorized branches, local date interval and cutoff | package, vehicle class, units, net |
| RPT-03 | Bay utilization | Bays and equipment | Authorized branches, local date interval and cutoff | bay, available, occupied, cleanup, percentage |
| RPT-04 | Wait time | Bookings and walk-in queue | Authorized branches, local date interval and cutoff | channel, median, p95, waiting |
| RPT-05 | Appointment outcome | Bookings and walk-in queue | Authorized branches, local date interval and cutoff | branch, confirmed, arrived, missed, cancelled |
| RPT-06 | Collection punctuality | Wash and detailing operations | Authorized branches, local date interval and cutoff | job, promised, ready, late minutes |
| RPT-07 | Production queue | Wash and detailing operations | Authorized branches, local date interval and cutoff | job, bay, stage, delay |
| RPT-08 | First-pass quality | Quality and collection | Authorized branches, local date interval and cutoff | package, first passes, inspected, percentage |
| RPT-09 | Rework cost | Quality and collection | Authorized branches, local date interval and cutoff | reason, minutes, materials, currency |
| RPT-10 | Unreturned keys | Intake and key custody | Authorized branches, local date interval and cutoff | tag, current holder, age |
| RPT-11 | Incident register | Quality and collection | Authorized branches, local date interval and cutoff | zone, owner, age, hold |
| RPT-12 | Stock reconciliation | Consumables and purchasing | Authorized branches, local date interval and cutoff | batch, base unit, expected, actual, variance |
| RPT-13 | Prepaid liability | Memberships and rewards | Authorized branches, local date interval and cutoff | plan, sold, used, remaining, deferred |
| RPT-14 | Customer retention | Customers and vehicles | Authorized branches, local date interval and cutoff | branch, unique customers, repeat customers |
| RPT-15 | Tender reconciliation | Payments and reconciliation | Authorized branches, local date interval and cutoff | method, currency, receipts, refunds, net |

20.1 Report Catalogue


| Report ID | Report Title | Domain | Mandatory Parameters | Output Columns and Aggregations |
|---|---|---|---|---|
| RPT-16 | Fleet aging | Fleet accounts | Authorized branches, local date interval and cutoff | account, due date, open amount, age |
| RPT-17 | Incentive statement | Staff scheduling and incentives | Authorized branches, local date interval and cutoff | worker, eligible revenue, share, incentive |
| RPT-18 | Job contribution | Wash and detailing operations | Authorized branches, local date interval and cutoff | job, revenue, direct costs, contribution |
| RPT-19 | Integration exceptions | Reporting and integrations | Authorized branches, local date interval and cutoff | channel, oldest item, attempts, reason |


### 20.2 Report Logic, Sources, Permissions and Currency Treatment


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

20.2 Report Logic, Sources, Permissions and Currency Treatment


| Report ID | Formulas and logic | Source tables | Permission | Grouping and totals | Currency treatment |
|---|---|---|---|---|---|
| RPT-11 | Count unresolved incidents by zone and owner. Restrict evidence links to case reviewers. | incidents, jobs | qac.incidents:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-12 | Opening plus signed movements equals closing. Compare actual consumption with revision-specific standard. | movements, products, receipts | inv.movements:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-13 | Deduct earned allocations for committed uses from confirmed plan proceeds. Show expired unresolved balances separately. | memberships, redemptions, plans | mem.memberships:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-14 | Count distinct identified customers with at least two collected jobs in the interval. Exclude unidentified guests. | customers, jobs, handovers | crm.customers:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-15 | Group confirmed receipts less paid refunds by settlement method. Exclude application of earlier deposits from new receipts. | payments, refunds, shifts | pay.payments:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-16 | Subtract allocated payments from issued statement totals and bucket by days past contractual due date. | statements, accounts | flt.statements:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-17 | Sum approved accruals and reversing entries by worker, settlement and policy revision. | incentives, assignments | hr.incentives:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-18 | Deduct actual materials, approved direct labor and incentives from net service revenue excluding tax and overhead. | jobs, movements, time_entries, invoices, credits, incentives | job.jobs:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-19 | Count unresolved events and retries older than the configured threshold. | events, messages | gov.events:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |


# 21. Integration Requirements


| Boundary | Proposed contract | Acceptance evidence |
|---|---|---|
| Electronic payments | Approved bank or QR adapter, operation reference and verified transaction status | Mismatched amount and replay tests settle no extra money |
| Messaging | Approved SMS or chat adapter with permitted purpose, locale and schedule revision | Cancelled and superseded reminders are suppressed |
| Printing | Branch print agent with immutable document reference | Reconnect prints a marked copy |
| Evidence | Private object store with checksum and restricted retrieval | Withdrawn access blocks retrieval |
| Finance | Balanced event export with account and reversal references | Duplicate batches rejected by receiving system |
| Fleet | Customer-approved statement PDF or controlled CSV | Invoice references and allocated receipts reconcile |

Confirm vendor, test endpoint, event mapping, retry limits, availability and reconciliation ownership before activation. External services and hardware are proposed dependencies.


# 22. Acceptance Criteria

Use controlled test data and retain the starting state, actor, commands, observed result, audit reference and reconciled final state. Repeat interrupted operations. The proposed release gate blocks unresolved unauthorized collections, lost custody, duplicate payments and conflicting confirmed schedules.


### 22.1 Functional Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-001 | Keep branch codes unique per operator | FR-001; BR-IAM-01 | A second PP01 under one operator fails. |
| AC-002 | Preserve historical receipt details after closure | FR-002; BR-IAM-01 | Retiring PP01 leaves its prior receipts readable. |
| AC-003 | End active access when a staff account is disabled | FR-003; BR-IAM-02 | The next request after suspension fails. |
| AC-004 | Require a second factor for privileged staff | FR-004; BR-IAM-02 | A password alone cannot change branch permissions. |
| AC-005 | Restrict assignments by branch and effective date | FR-005 | A PP01 cashier cannot open the SR01 drawer. |
| AC-006 | Expire relief access at its recorded end | FR-006 | A grant ending at 17:00 fails at 17:00. |
| AC-007 | Bind a reception terminal to one branch | FR-007 | A terminal paired at PP01 cannot issue an SR01 ticket. |
| AC-008 | Revoke retired devices before accepting another job | FR-008 | A retired tablet cannot record a checklist. |
| AC-009 | Support a walk-in without a phone number | FR-009; BR-CRM-01 | A guest can receive a printed collection ticket. |
| AC-010 | Require review before merging similar profiles | FR-010; BR-CRM-01 | A shared household number keeps two customers distinct. |
| AC-011 | Match normalized plates within the issuing region | FR-011; BR-CRM-02 | Two regions may have the same plate string. |
| AC-012 | Allow temporary identification with visible distinguishing details | FR-012; BR-CRM-02 | An unplated vehicle gets a visit reference and requires manual verification. |
| AC-013 | Separate registered contact from authorized collector | FR-013 | One vehicle can have two active contacts with different rights. |
| AC-014 | Recheck authority at collection | FR-014 | A revoked contact cannot collect using an old message. |
| AC-015 | Separate service photography from promotional use | FR-015 | Intake consent alone never permits advertising. |
| AC-016 | Honor withdrawal before queued marketing dispatch | FR-016 | A queued promotion is suppressed after withdrawal. |

22.1 Functional Acceptance Criteria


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
| AC-025 | Match bay capability and size to the vehicle and stage | FR-025; BR-BAY-01 | An interior-only bay is absent from wash choices. |
| AC-026 | Flag affected reservations before blocking a bay | FR-026; BR-BAY-01 | Two future allocations create two review tasks. |
| AC-027 | Reject competing active allocations over the same blocked interval | FR-027; BR-BAY-02 | A stage ending 09:30 with ten minutes of cleanup blocks a 09:35 start. |
| AC-028 | Release expired holds before offering capacity | FR-028; BR-BAY-02 | An expired hold cannot be converted into a confirmed slot. |
| AC-029 | Reserve scarce equipment for required stage intervals | FR-029 | A single extractor cannot be assigned to two overlapping stages. |
| AC-030 | Remove unavailable equipment from recommendations | FR-030 | A withdrawn extractor blocks new dependent assignments. |
| AC-031 | Record planned and unexpected downtime against one resource | FR-031 | A closure from 11:00 to 12:00 removes 60 minutes of capacity. |
| AC-032 | Require a named clearance before return to service | FR-032 | Elapsed time alone does not clear a blocked resource. |
| AC-033 | Calculate occupied time and cleanup as separate half-open intervals | FR-033 | W1 is busy for 30 minutes and closed for cleanup for 10 minutes. |
| AC-034 | Confirm an appointment only after all required intervals are secured | FR-034; BR-BKG-01 | A failed second stage leaves no confirmed partial appointment. |

22.1 Functional Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-035 | Use the quoted schedule when confirming a live hold | FR-035; BR-BKG-01 | An expired hold returns a fresh availability request. |
| AC-036 | Create one active queue ticket per arrival | FR-036; BR-BKG-02 | Scanning the same arrival twice returns Q17 once. |
| AC-037 | Show an anonymous public queue token | FR-037; BR-BKG-02 | The waiting display shows Q17 without plate or phone. |
| AC-038 | Offer a released interval to compatible waiting requests | FR-038 | A wash-only gap excludes a two-stage detailing request. |
| AC-039 | Revalidate capacity before accepting an offer | FR-039 | An expired offer never displaces a confirmed booking. |
| AC-040 | Send a reminder only for the latest confirmed schedule | FR-040 | A move to 10:00 suppresses the 09:00 reminder. |
| AC-041 | Suppress cancelled appointment reminders | FR-041 | A cancelled booking produces no new dispatch. |
| AC-042 | Apply the stored cancellation policy to missed visits and route unclear deposits for review | FR-042 | A missed B17 with no approved forfeiture rule retains USD 5 pending review. |
| AC-043 | Record visible condition by vehicle zone before work | FR-043; BR-INT-01 | A left-door mark is visible on the handover comparison. |
| AC-044 | Capture acknowledgment or a documented exception | FR-044; BR-INT-01 | An unsigned intake without an exception cannot start. |
| AC-045 | Bind every image to its visit and permitted purpose | FR-045; BR-INT-02 | An unrelated customer's consent cannot authorize upload. |
| AC-046 | Remove restricted evidence from ordinary staff view | FR-046; BR-INT-02 | Redacted photos remain inaccessible through a previous link. |
| AC-047 | Assign a unique active key tag at check-in | FR-047; BR-INT-03 | Tag K17 cannot be held for two vehicles at once. |
| AC-048 | Record each transfer of custody in sequence | FR-048; BR-INT-03 | A transfer from a former holder fails. |
| AC-049 | Show itemized scope and total before work begins | FR-049; BR-INT-04 | USD 18 package plus USD 12 add-on less USD 3 shows USD 27. |
| AC-050 | Freeze the accepted revision and customer evidence | FR-050; BR-INT-04 | A later price edit cannot change revision 1. |
| AC-051 | Require customer evidence tied to the precise offer version and collection promise | FR-051 | Acceptance of revision 1 cannot authorize a revised USD 35 total. |
| AC-052 | Open one active work order per authorized intake | FR-052; BR-JOB-01 | Repeated opening of intake IN17 returns J17. |

22.1 Functional Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-053 | Start only with accepted scope and custody evidence | FR-053; BR-JOB-01 | A draft estimate cannot start paid work. |
| AC-054 | Enforce stage dependencies and recorded waiting periods | FR-054; BR-JOB-02 | A finishing stage due at 11:00 cannot start at 10:59. |
| AC-055 | Require completed checklist evidence before stage completion | FR-055; BR-JOB-02 | One unresolved mandatory item keeps the stage open. |
| AC-056 | Obtain authorization for additional work and revised collection time | FR-056; BR-JOB-03 | A proposed USD 8 extra remains unbillable before acceptance. |
| AC-057 | Retain the original scope after refusal | FR-057; BR-JOB-03 | A declined extra creates no task or charge. |
| AC-058 | Record pauses and resumptions without deleting prior events | FR-058 | A 45 minute interval with 10 paused minutes yields 35 active minutes. |
| AC-059 | Retain the occupied bay during a pause unless explicitly released | FR-059 | A paused vehicle still blocks its bay. |
| AC-060 | Retain completed tasks and material evidence on early cancellation | FR-060 | A cancelled partial wash retains the posted 120 mL issue. |
| AC-061 | Apply a service-specific checklist to completed work | FR-061; BR-QAC-01 | A failed glass check blocks ready status. |
| AC-062 | Require independent final review for configured premium packages | FR-062; BR-QAC-01 | The sole assigned detailer cannot approve that job. |
| AC-063 | Link failed checks to corrective work without new customer charges | FR-063; BR-QAC-02 | One missed interior area creates one no-charge correction. |
| AC-064 | Require a passing recheck before closure | FR-064; BR-QAC-02 | A second failure leaves the correction open. |
| AC-065 | Verify collection authority, quality and payment clearance together | FR-065; BR-QAC-03 | An unpaid private job cannot be released without a recorded exception. |
| AC-066 | Complete collection and key return once | FR-066; BR-QAC-03 | A duplicate confirmation emits no second key return. |
| AC-067 | Compare disputed condition with time-stamped intake evidence | FR-067 | A reported door mark links to the original zone record. |
| AC-068 | Preserve evidence while an incident is under review | FR-068 | Routine cleanup skips files on hold. |
| AC-069 | Allow deferred clearance only within valid fleet authority or an independently approved financial exception | FR-069 | A USD 27 charge under a valid USD 30 authority passes the financial check. |
| AC-070 | Convert purchases to one inventory base unit | FR-070; BR-INV-01 | Two 1,000 mL packs yield 2,000 mL. |

22.1 Functional Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-071 | Flag availability at or below reorder level | FR-071; BR-INV-01 | An available 200 mL triggers a 200 mL threshold. |
| AC-072 | Reject duplicate supplier deliveries for the same product line | FR-072; BR-INV-02 | Reposting delivery D17 leaves quantity unchanged. |
| AC-073 | Reverse only supported unconsumed quantities | FR-073; BR-INV-02 | A full receipt reversal after partial use requires review. |
| AC-074 | Version expected material usage by service and class | FR-074 | SUV and sedan estimates retain different amounts. |
| AC-075 | Keep estimates separate from actual consumption | FR-075 | Planning 100 mL does not reduce inventory. |
| AC-076 | Post actual material use once against the stage | FR-076; BR-INV-04 | A 120 mL issue from 2,000 leaves 1,880 mL. |
| AC-077 | Include rework materials in actual costs | FR-077; BR-INV-04 | A further 20 mL leaves 1,860 mL. |
| AC-078 | Report actual material variance against the captured service standard | FR-078 | Actual 140 mL against 100 mL is 40 mL above standard. |
| AC-079 | Bind prepaid plans to a versioned benefit and validity period | FR-079; BR-MEM-01 | A five-wash plan grants exactly five uses. |
| AC-080 | Keep existing contracts on their sold terms | FR-080; BR-MEM-01 | Retiring a plan prevents new enrollments only. |
| AC-081 | Verify settled purchase before activating prepaid benefits | FR-081; BR-MEM-02 | An unconfirmed payment grants zero available uses. |
| AC-082 | Check vehicle restrictions at redemption | FR-082; BR-MEM-02 | A vehicle-specific plan rejects another vehicle. |
| AC-083 | Lock the remaining balance when reserving a wash | FR-083; BR-MEM-03 | Two branches competing for the final use produce one hold. |
| AC-084 | Commit only once at authorized completion | FR-084; BR-MEM-03 | One completed wash reduces five uses to four. |
| AC-085 | Award points only on eligible settled spend | FR-085 | One point per whole USD on USD 27 yields 27 points. |
| AC-086 | Reverse only points affected by a credit | FR-086 | A USD 5 eligible refund reduces 27 to 22. |
| AC-087 | Restore a reserved benefit when an unused appointment is cancelled | FR-087 | One released hold restores availability from four to five. |
| AC-088 | Compute charges from approved billable lines on the server | FR-088; BR-BIL-01 | USD 18 plus 12 less 3 yields USD 27 at zero illustrative tax. |
| AC-089 | Block silent edits after issue | FR-089; BR-BIL-01 | A settled invoice requires a linked credit. |

22.1 Functional Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-090 | Allocate discounts proportionally with deterministic rounding | FR-090; BR-BIL-02 | USD 3 splits into USD 1.80 and USD 1.20 on USD 18 and USD 12. |
| AC-091 | Ensure line totals match invoice totals | FR-091; BR-BIL-02 | USD 16.20 plus USD 10.80 equals USD 27. |
| AC-092 | Limit cumulative credits to the original net line | FR-092 | A USD 11 credit against USD 10.80 fails. |
| AC-093 | Require independent approval before posting | FR-093 | The requesting cashier cannot approve the credit. |
| AC-094 | Archive the issued receipt with original values | FR-094 | A later rate change leaves the first receipt intact. |
| AC-095 | Mark each reprint with a copy sequence | FR-095 | A second print creates no second sale. |
| AC-096 | Apply a confirmed deposit to one invoice only | FR-096; BR-PAY-01 | USD 5 prepaid reduces USD 27 to USD 22 due. |
| AC-097 | Require confirmed settlement for each split payment | FR-097; BR-PAY-01 | USD 10 cash and USD 12 confirmed QR clear USD 22. |
| AC-098 | Limit payouts to approved refundable funds | FR-098; BR-PAY-02 | A USD 6 request on a USD 5 credit fails. |
| AC-099 | Investigate unknown provider outcomes before retry | FR-099; BR-PAY-02 | A timeout leaves one pending refund. |
| AC-100 | Calculate expected drawer cash independently of QR funds | FR-100; BR-PAY-03 | USD 50 float plus USD 10 cash gives USD 60. |
| AC-101 | Require explanation for cash discrepancies | FR-101; BR-PAY-03 | USD 59 counted against USD 60 records a USD 1 shortage. |
| AC-102 | Balance each accounting export by currency and event | FR-102 | USD 27 debits require USD 27 credits. |
| AC-103 | Use compensating entries for corrections | FR-103 | A reversed batch retains its source. |
| AC-104 | Preserve original currency and the accepted conversion rate on mixed tender | FR-104 | At KHR 4,000 per USD, KHR 88,000 clears USD 22. |
| AC-105 | Check available account credit before accepting deferred payment | FR-105; BR-FLT-01 | USD 90 open plus USD 15 exceeds a USD 100 limit. |
| AC-106 | Stop new credit on suspended accounts | FR-106; BR-FLT-01 | Past receivables remain visible. |
| AC-107 | Check vehicle enrollment against service date | FR-107; BR-FLT-02 | A removed vehicle cannot start a new fleet job. |
| AC-108 | Preserve historic cost centres | FR-108; BR-FLT-02 | A transfer leaves last month's statement unchanged. |

22.1 Functional Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-109 | Require valid fleet approval for the exact job scope | FR-109 | A USD 30 authorization covers an eligible USD 27 invoice. |
| AC-110 | Revalidate increases against the approved ceiling | FR-110 | An additional USD 8 exceeds the USD 30 ceiling. |
| AC-111 | Group eligible fleet invoices once per billing cycle | FR-111 | Three USD 27 invoices produce USD 81. |
| AC-112 | Allocate partial receipts by original invoice | FR-112 | USD 60 received leaves USD 21 open. |
| AC-113 | Check assigned staff skills and duty intervals | FR-113; BR-HR-01 | A wash-only worker is excluded from polishing assignments. |
| AC-114 | Prevent overlapping cross-branch duty | FR-114; BR-HR-01 | An existing PP01 shift blocks simultaneous SR01 scheduling. |
| AC-115 | Prevent overlapping exclusive assignments | FR-115; BR-HR-02 | A technician working until 10:00 cannot start another task at 09:45. |
| AC-116 | Validate team contribution shares | FR-116; BR-HR-02 | A 60 and 40 percent split passes while 60 and 50 fails. |
| AC-117 | Measure actual labor separately from elapsed bay time | FR-117 | Two workers active for 30 minutes yield 60 labor minutes. |
| AC-118 | Route manual time changes for approval | FR-118 | An edited duration is excluded until approved. |
| AC-119 | Calculate incentives on eligible settled service revenue | FR-119; BR-HR-04 | Ten percent of USD 27 yields a USD 2.70 pool. |
| AC-120 | Adjust incentives after refunds | FR-120; BR-HR-04 | A USD 5 eligible credit reduces the pool by USD 0.50. |
| AC-121 | Limit operational reports to assigned branches | FR-121; BR-GOV-01 | A PP01 report excludes SR01 transactions. |
| AC-122 | Recheck export permission on download | FR-122; BR-GOV-01 | An expired export returns no file. |
| AC-123 | Deduplicate status messages by job and revision | FR-123; BR-GOV-02 | Repeating ready status produces one notification. |
| AC-124 | Retain failures for controlled retry | FR-124; BR-GOV-02 | A failed delivery does not reverse a passed inspection. |
| AC-125 | Authenticate incoming provider events before updating tender | FR-125 | Unverified payment evidence leaves the balance unchanged. |
| AC-126 | Reject conflicting duplicate callbacks | FR-126 | The same reference with a different amount opens review. |
| AC-127 | Record sensitive staff actions with actor and branch | FR-127 | Every key override identifies its approving manager. |

22.1 Functional Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-128 | Limit exported evidence to approved fields | FR-128 | A finance export omits customer photographs. |


### 22.2 Non-Functional and Security Acceptance Criteria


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

22.2 Non-Functional and Security Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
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

22.2 Non-Functional and Security Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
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

22.2 Non-Functional and Security Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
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

22.2 Non-Functional and Security Acceptance Criteria


| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-SEC-20 | Privacy: Marketing | SEC-20 | Recheck the exact promotion channel and purpose before every dispatch. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-21 | Privacy: Retention | SEC-21 | Exclude all held incident evidence from routine deletion tests. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-22 | Storage: Transport | SEC-22 | Reject unencrypted external access to staff and evidence endpoints. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-23 | Storage: Secrets | SEC-23 | Verify replacement of provider credentials without exposing values to clients. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-24 | Storage: Backup | SEC-24 | Encrypt backup objects and test access denial for ordinary staff. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-25 | Auditability: History | SEC-25 | Retain actor, branch, time, target, reason and outcome for all controlled exceptions. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-26 | Auditability: Immutability | SEC-26 | Deny modification or deletion of posted audit events by operational accounts. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-27 | Auditability: Logging | SEC-27 | Require zero synthetic customer contacts or access tokens in application log scans. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |


# 23. Test Scenarios (Given-When-Then)

Reset fixtures for independent tests. Capture database effects, board state, external messages and printed evidence. For each concurrency test start both requests before committing either and verify the losing transaction has no partial side effects.

In addition to the scenarios below, every acceptance criterion in Section 22 is executed as an acceptance test case with ID AT-NNN equal to its AC number (e.g. AT-045 verifies AC-045 and FR-045); the traceability matrix lists both.


### 23.1 Branch administration

TS-001 — Keep branch codes unique per operator (Negative; traces: FR-001; BR-IAM-01)

GIVEN the system administrator is assigned to PP01 and the relevant branches records are in scope,

WHEN the user attempts to keep branch codes unique per operator,

THEN A second PP01 under one operator fails.

TS-002 — End active access when a staff account is disabled (Negative; traces: FR-003; BR-IAM-02)

GIVEN the system administrator is assigned to PP01 and the relevant users records are in scope,

WHEN the user attempts to end active access when a staff account is disabled,

THEN The next request after suspension fails.

TS-003 — Restrict assignments by branch and effective date (Negative; traces: FR-005; no rule)

GIVEN the system administrator is assigned to PP01 and the relevant grants records are in scope,

WHEN the user attempts to restrict assignments by branch and effective date,

THEN A PP01 cashier cannot open the SR01 drawer.

TS-004 — Bind a reception terminal to one branch (Negative; traces: FR-007; no rule)

GIVEN the system administrator is assigned to PP01 and the relevant terminals records are in scope,

WHEN the user attempts to bind a reception terminal to one branch,

THEN A terminal paired at PP01 cannot issue an SR01 ticket.


### 23.2 Customers and vehicles

TS-005 — Support a walk-in without a phone number (Positive; traces: FR-009; BR-CRM-01)

GIVEN the service adviser is assigned to PP01 and the relevant customers records are in scope,

WHEN the user attempts to support a walk-in without a phone number,

THEN A guest can receive a printed collection ticket.

TS-006 — Match normalized plates within the issuing region (Positive; traces: FR-011; BR-CRM-02)

GIVEN the service adviser is assigned to PP01 and the relevant vehicles records are in scope,

WHEN the user attempts to match normalized plates within the issuing region,

THEN Two regions may have the same plate string.

TS-007 — Separate registered contact from authorized collector (Positive; traces: FR-013; no rule)

GIVEN the service adviser is assigned to PP01 and the relevant custodians records are in scope,

WHEN the user attempts to separate registered contact from authorized collector,

THEN One vehicle can have two active contacts with different rights.

TS-008 — Separate service photography from promotional use (Positive; traces: FR-015; no rule)

GIVEN the service adviser is assigned to PP01 and the relevant consents records are in scope,

WHEN the user attempts to separate service photography from promotional use,

THEN Intake consent alone never permits advertising.


### 23.3 Services and pricing

TS-009 — Version each service with duration and required bay type (Positive; traces: FR-017; BR-CAT-01)

GIVEN the branch manager is assigned to PP01 and the relevant services records are in scope,

WHEN the user attempts to version each service with duration and required bay type,

THEN A new duration leaves existing bookings unchanged.

TS-010 — Store ordered component stages for each package revision (Positive; traces: FR-019; BR-CAT-02)

GIVEN the branch manager is assigned to PP01 and the relevant packages records are in scope,

WHEN the user attempts to store ordered component stages for each package revision,

THEN A wash and interior package creates two distinct stages.

TS-011 — Resolve exactly one effective rate for vehicle class and branch (Calculation; traces: FR-021; BR-CAT-03)

GIVEN the branch manager is assigned to PP01 and the relevant rates records are in scope,

WHEN the user attempts to resolve exactly one effective rate for vehicle class and branch,

THEN PP01 selects USD 18 for the sample SUV package.

TS-012 — Restrict discounts to eligible approved lines (Calculation; traces: FR-023; BR-CAT-04)

GIVEN the branch manager is assigned to PP01 and the relevant promotions records are in scope,

WHEN the user attempts to restrict discounts to eligible approved lines,

THEN Ten percent of USD 30 yields USD 3.


### 23.4 Bays and equipment

TS-013 — Match bay capability and size to the vehicle and stage (Positive; traces: FR-025; BR-BAY-01)

GIVEN the branch manager is assigned to PP01 and the relevant bays records are in scope,

WHEN the user attempts to match bay capability and size to the vehicle and stage,

THEN An interior-only bay is absent from wash choices.

TS-014 — Reject competing active allocations over the same blocked interval (Positive; traces: FR-027, FR-033; BR-BAY-02)

GIVEN the branch manager is assigned to PP01 and the relevant allocations records are in scope,

WHEN the user attempts to reject competing active allocations over the same blocked interval,

THEN A stage ending 09:30 with ten minutes of cleanup blocks a 09:35 start.

TS-015 — Reserve scarce equipment for required stage intervals (Negative; traces: FR-029; no rule)

GIVEN the branch manager is assigned to PP01 and the relevant equipment records are in scope,

WHEN the user attempts to reserve scarce equipment for required stage intervals,

THEN A single extractor cannot be assigned to two overlapping stages.

TS-016 — Record planned and unexpected downtime against one resource (Positive; traces: FR-031; no rule)

GIVEN the branch manager is assigned to PP01 and the relevant outages records are in scope,

WHEN the user attempts to record planned and unexpected downtime against one resource,

THEN A closure from 11:00 to 12:00 removes 60 minutes of capacity.


### 23.5 Bookings and walk-in queue

TS-017 — Confirm an appointment only after all required intervals are secured (Positive; traces: FR-034; BR-BKG-01)

GIVEN the service adviser is assigned to PP01 and the relevant bookings records are in scope,

WHEN the user attempts to confirm an appointment only after all required intervals are secured,

THEN A failed second stage leaves no confirmed partial appointment.

TS-018 — Create one active queue ticket per arrival (Positive; traces: FR-036; BR-BKG-02)

GIVEN the service adviser is assigned to PP01 and the relevant tickets records are in scope,

WHEN the user attempts to create one active queue ticket per arrival,

THEN Scanning the same arrival twice returns Q17 once.

TS-019 — Offer a released interval to compatible waiting requests (Positive; traces: FR-038; no rule)

GIVEN the service adviser is assigned to PP01 and the relevant waitlist records are in scope,

WHEN the user attempts to offer a released interval to compatible waiting requests,

THEN A wash-only gap excludes a two-stage detailing request.

TS-020 — Send a reminder only for the latest confirmed schedule (Positive; traces: FR-040; no rule)

GIVEN the service adviser is assigned to PP01 and the relevant reminders records are in scope,

WHEN the user attempts to send a reminder only for the latest confirmed schedule,

THEN A move to 10:00 suppresses the 09:00 reminder.


### 23.6 Intake and key custody

TS-021 — Record visible condition by vehicle zone before work (Positive; traces: FR-043; BR-INT-01)

GIVEN the service adviser is assigned to PP01 and the relevant inspections records are in scope,

WHEN the user attempts to record visible condition by vehicle zone before work,

THEN A left-door mark is visible on the handover comparison.

TS-022 — Bind every image to its visit and permitted purpose (Negative; traces: FR-045; BR-INT-02)

GIVEN the service adviser is assigned to PP01 and the relevant photos records are in scope,

WHEN the user attempts to bind every image to its visit and permitted purpose,

THEN An unrelated customer's consent cannot authorize upload.

TS-023 — Assign a unique active key tag at check-in (Negative; traces: FR-047; BR-INT-03)

GIVEN the service adviser is assigned to PP01 and the relevant key events records are in scope,

WHEN the user attempts to assign a unique active key tag at check-in,

THEN Tag K17 cannot be held for two vehicles at once.

TS-024 — Show itemized scope and total before work begins (Calculation; traces: FR-049; BR-INT-04)

GIVEN the service adviser is assigned to PP01 and the relevant estimates records are in scope,

WHEN the user attempts to show itemized scope and total before work begins,

THEN USD 18 package plus USD 12 add-on less USD 3 shows USD 27.


### 23.7 Wash and detailing operations

TS-025 — Open one active work order per authorized intake (Positive; traces: FR-052; BR-JOB-01)

GIVEN the production lead is assigned to PP01 and the relevant jobs records are in scope,

WHEN the user attempts to open one active work order per authorized intake,

THEN Repeated opening of intake IN17 returns J17.

TS-026 — Enforce stage dependencies and recorded waiting periods (Negative; traces: FR-054; BR-JOB-02)

GIVEN the production lead is assigned to PP01 and the relevant stages records are in scope,

WHEN the user attempts to enforce stage dependencies and recorded waiting periods,

THEN A finishing stage due at 11:00 cannot start at 10:59.

TS-027 — Obtain authorization for additional work and revised collection time (Calculation; traces: FR-056; BR-JOB-03)

GIVEN the production lead is assigned to PP01 and the relevant changes records are in scope,

WHEN the user attempts to obtain authorization for additional work and revised collection time,

THEN A proposed USD 8 extra remains unbillable before acceptance.

TS-028 — Record pauses and resumptions without deleting prior events (Positive; traces: FR-058; no rule)

GIVEN the production lead is assigned to PP01 and the relevant stage events records are in scope,

WHEN the user attempts to record pauses and resumptions without deleting prior events,

THEN A 45 minute interval with 10 paused minutes yields 35 active minutes.


### 23.8 Quality and collection

TS-029 — Apply a service-specific checklist to completed work (Positive; traces: FR-061; BR-QAC-01)

GIVEN the quality inspector is assigned to PP01 and the relevant checks records are in scope,

WHEN the user attempts to apply a service-specific checklist to completed work,

THEN A failed glass check blocks ready status.

TS-030 — Link failed checks to corrective work without new customer charges (Positive; traces: FR-063; BR-QAC-02)

GIVEN the quality inspector is assigned to PP01 and the relevant reworks records are in scope,

WHEN the user attempts to link failed checks to corrective work without new customer charges,

THEN One missed interior area creates one no-charge correction.

TS-031 — Verify collection authority, quality and payment clearance together (Negative; traces: FR-065, FR-069; BR-QAC-03)

GIVEN the quality inspector is assigned to PP01 and the relevant handovers records are in scope,

WHEN the user attempts to verify collection authority, quality and payment clearance together,

THEN An unpaid private job cannot be released without a recorded exception.

TS-032 — Compare disputed condition with time-stamped intake evidence (Positive; traces: FR-067; no rule)

GIVEN the quality inspector is assigned to PP01 and the relevant incidents records are in scope,

WHEN the user attempts to compare disputed condition with time-stamped intake evidence,

THEN A reported door mark links to the original zone record.


### 23.9 Consumables and purchasing

TS-033 — Convert purchases to one inventory base unit (Positive; traces: FR-070; BR-INV-01)

GIVEN the inventory controller is assigned to PP01 and the relevant products records are in scope,

WHEN the user attempts to convert purchases to one inventory base unit,

THEN Two 1,000 mL packs yield 2,000 mL.

TS-034 — Reject duplicate supplier deliveries for the same product line (Positive; traces: FR-072; BR-INV-02)

GIVEN the inventory controller is assigned to PP01 and the relevant receipts records are in scope,

WHEN the user attempts to reject duplicate supplier deliveries for the same product line,

THEN Reposting delivery D17 leaves quantity unchanged.

TS-035 — Version expected material usage by service and class (Positive; traces: FR-074; no rule)

GIVEN the inventory controller is assigned to PP01 and the relevant standards records are in scope,

WHEN the user attempts to version expected material usage by service and class,

THEN SUV and sedan estimates retain different amounts.

TS-036 — Post actual material use once against the stage (Positive; traces: FR-076, FR-078; BR-INV-04)

GIVEN the inventory controller is assigned to PP01 and the relevant movements records are in scope,

WHEN the user attempts to post actual material use once against the stage,

THEN A 120 mL issue from 2,000 leaves 1,880 mL.


### 23.10 Memberships and rewards

TS-037 — Bind prepaid plans to a versioned benefit and validity period (Positive; traces: FR-079; BR-MEM-01)

GIVEN the service adviser is assigned to PP01 and the relevant plans records are in scope,

WHEN the user attempts to bind prepaid plans to a versioned benefit and validity period,

THEN A five-wash plan grants exactly five uses.

TS-038 — Verify settled purchase before activating prepaid benefits (Negative; traces: FR-081; BR-MEM-02)

GIVEN the service adviser is assigned to PP01 and the relevant memberships records are in scope,

WHEN the user attempts to verify settled purchase before activating prepaid benefits,

THEN An unconfirmed payment grants zero available uses.

TS-039 — Lock the remaining balance when reserving a wash (Positive; traces: FR-083; BR-MEM-03)

GIVEN the service adviser is assigned to PP01 and the relevant redemptions records are in scope,

WHEN the user attempts to lock the remaining balance when reserving a wash,

THEN Two branches competing for the final use produce one hold.

TS-040 — Award points only on eligible settled spend (Calculation; traces: FR-085; no rule)

GIVEN the service adviser is assigned to PP01 and the relevant points records are in scope,

WHEN the user attempts to award points only on eligible settled spend,

THEN One point per whole USD on USD 27 yields 27 points.


### 23.11 Billing and checkout

TS-041 — Compute charges from approved billable lines on the server (Calculation; traces: FR-088; BR-BIL-01)

GIVEN the cashier is assigned to PP01 and the relevant invoices records are in scope,

WHEN the user attempts to compute charges from approved billable lines on the server,

THEN USD 18 plus 12 less 3 yields USD 27 at zero illustrative tax.

TS-042 — Allocate discounts proportionally with deterministic rounding (Calculation; traces: FR-090; BR-BIL-02)

GIVEN the cashier is assigned to PP01 and the relevant lines records are in scope,

WHEN the user attempts to allocate discounts proportionally with deterministic rounding,

THEN USD 3 splits into USD 1.80 and USD 1.20 on USD 18 and USD 12.

TS-043 — Limit cumulative credits to the original net line (Calculation; traces: FR-092; no rule)

GIVEN the cashier is assigned to PP01 and the relevant credits records are in scope,

WHEN the user attempts to limit cumulative credits to the original net line,

THEN A USD 11 credit against USD 10.80 fails.

TS-044 — Archive the issued receipt with original values (Positive; traces: FR-094; no rule)

GIVEN the cashier is assigned to PP01 and the relevant documents records are in scope,

WHEN the user attempts to archive the issued receipt with original values,

THEN A later rate change leaves the first receipt intact.


### 23.12 Payments and reconciliation

TS-045 — Apply a confirmed deposit to one invoice only (Calculation; traces: FR-096; BR-PAY-01)

GIVEN the cashier is assigned to PP01 and the relevant payments records are in scope,

WHEN the user attempts to apply a confirmed deposit to one invoice only,

THEN USD 5 prepaid reduces USD 27 to USD 22 due.

TS-046 — Limit payouts to approved refundable funds (Calculation; traces: FR-098; BR-PAY-02)

GIVEN the cashier is assigned to PP01 and the relevant refunds records are in scope,

WHEN the user attempts to limit payouts to approved refundable funds,

THEN A USD 6 request on a USD 5 credit fails.

TS-047 — Calculate expected drawer cash independently of QR funds (Calculation; traces: FR-100; BR-PAY-03)

GIVEN the cashier is assigned to PP01 and the relevant shifts records are in scope,

WHEN the user attempts to calculate expected drawer cash independently of QR funds,

THEN USD 50 float plus USD 10 cash gives USD 60.

TS-048 — Balance each accounting export by currency and event (Calculation; traces: FR-102; no rule)

GIVEN the cashier is assigned to PP01 and the relevant journals records are in scope,

WHEN the user attempts to balance each accounting export by currency and event,

THEN USD 27 debits require USD 27 credits.


### 23.13 Fleet accounts

TS-049 — Check available account credit before accepting deferred payment (Calculation; traces: FR-105; BR-FLT-01)

GIVEN the finance officer is assigned to PP01 and the relevant accounts records are in scope,

WHEN the user attempts to check available account credit before accepting deferred payment,

THEN USD 90 open plus USD 15 exceeds a USD 100 limit.

TS-050 — Check vehicle enrollment against service date (Negative; traces: FR-107; BR-FLT-02)

GIVEN the finance officer is assigned to PP01 and the relevant fleet units records are in scope,

WHEN the user attempts to check vehicle enrollment against service date,

THEN A removed vehicle cannot start a new fleet job.

TS-051 — Require valid fleet approval for the exact job scope (Calculation; traces: FR-109; no rule)

GIVEN the finance officer is assigned to PP01 and the relevant authorizations records are in scope,

WHEN the user attempts to require valid fleet approval for the exact job scope,

THEN A USD 30 authorization covers an eligible USD 27 invoice.

TS-052 — Group eligible fleet invoices once per billing cycle (Calculation; traces: FR-111; no rule)

GIVEN the finance officer is assigned to PP01 and the relevant statements records are in scope,

WHEN the user attempts to group eligible fleet invoices once per billing cycle,

THEN Three USD 27 invoices produce USD 81.


### 23.14 Staff scheduling and incentives

TS-053 — Check assigned staff skills and duty intervals (Positive; traces: FR-113; BR-HR-01)

GIVEN the production lead is assigned to PP01 and the relevant rosters records are in scope,

WHEN the user attempts to check assigned staff skills and duty intervals,

THEN A wash-only worker is excluded from polishing assignments.

TS-054 — Prevent overlapping exclusive assignments (Negative; traces: FR-115; BR-HR-02)

GIVEN the production lead is assigned to PP01 and the relevant assignments records are in scope,

WHEN the user attempts to prevent overlapping exclusive assignments,

THEN A technician working until 10:00 cannot start another task at 09:45.

TS-055 — Measure actual labor separately from elapsed bay time (Positive; traces: FR-117; no rule)

GIVEN the production lead is assigned to PP01 and the relevant time entries records are in scope,

WHEN the user attempts to measure actual labor separately from elapsed bay time,

THEN Two workers active for 30 minutes yield 60 labor minutes.

TS-056 — Calculate incentives on eligible settled service revenue (Calculation; traces: FR-119; BR-HR-04)

GIVEN the production lead is assigned to PP01 and the relevant incentives records are in scope,

WHEN the user attempts to calculate incentives on eligible settled service revenue,

THEN Ten percent of USD 27 yields a USD 2.70 pool.


### 23.15 Reporting and integrations

TS-057 — Limit operational reports to assigned branches (Positive; traces: FR-121; BR-GOV-01)

GIVEN the finance officer is assigned to PP01 and the relevant reports records are in scope,

WHEN the user attempts to limit operational reports to assigned branches,

THEN A PP01 report excludes SR01 transactions.

TS-058 — Deduplicate status messages by job and revision (Positive; traces: FR-123; BR-GOV-02)

GIVEN the finance officer is assigned to PP01 and the relevant messages records are in scope,

WHEN the user attempts to deduplicate status messages by job and revision,

THEN Repeating ready status produces one notification.

TS-059 — Authenticate incoming provider events before updating tender (Positive; traces: FR-125; no rule)

GIVEN the finance officer is assigned to PP01 and the relevant events records are in scope,

WHEN the user attempts to authenticate incoming provider events before updating tender,

THEN Unverified payment evidence leaves the balance unchanged.

TS-060 — Record sensitive staff actions with actor and branch (Positive; traces: FR-127; no rule)

GIVEN the finance officer is assigned to PP01 and the relevant audits records are in scope,

WHEN the user attempts to record sensitive staff actions with actor and branch,

THEN Every key override identifies its approving manager.


### 23.16 Cross-module acceptance

TS-061 — Competing bay reservations (Concurrency; traces: FR-027, FR-033, FR-034; no rule)

GIVEN W1 has one free interval,

WHEN two advisers confirm simultaneously,

THEN one request succeeds and the other sees a conflict.

TS-062 — Buffer boundary (Edge; traces: FR-025, FR-027, FR-033; no rule)

GIVEN work ends 09:30 with ten minutes of cleanup,

WHEN the next booking starts 09:40,

THEN the interval is available absent another block.

TS-063 — Failed reschedule (Recovery; traces: FR-027, FR-033, FR-034; no rule)

GIVEN D1 becomes unavailable,

WHEN a two-stage move fails,

THEN both original intervals remain secured.

TS-064 — Queue fairness (Positive; traces: FR-034, FR-036; no rule)

GIVEN a 40 minute gap is available,

WHEN a walk-in requires 45 minutes,

THEN the next confirmed appointment remains intact.

TS-065 — No-show credit (Edge; traces: FR-034, FR-096; no rule)

GIVEN a deposit has no approved forfeiture policy,

WHEN a booking is marked missed,

THEN funds remain under review.

TS-066 — Wrong vehicle (Negative; traces: FR-011, FR-043; no rule)

GIVEN two similar SUVs are present,

WHEN staff select another vehicle for Q17,

THEN intake is blocked pending verification.

TS-067 — Photo refusal (Privacy; traces: FR-015, FR-043, FR-045; no rule)

GIVEN intake photography was declined,

WHEN the adviser enters written condition notes,

THEN work may proceed after acknowledgment without a photo.

TS-068 — Tag collision (Concurrency; traces: FR-043, FR-047; no rule)

GIVEN K17 is held for V17,

WHEN another intake requests K17,

THEN the second request is rejected.

TS-069 — Unapproved extra (Negative; traces: FR-056, FR-090; no rule)

GIVEN a USD 8 extra is pending,

WHEN a cashier generates I17,

THEN the total stays USD 27.

TS-070 — Accepted extra (Calculation; traces: FR-049, FR-056; no rule)

GIVEN the current total is USD 27,

WHEN a non-discountable USD 8 addition is approved,

THEN the revised total is USD 35.

TS-071 — Equipment outage (Recovery; traces: FR-027, FR-031, FR-033; no rule)

GIVEN a shared extractor is blocked,

WHEN staff review affected work,

THEN all linked active stages are flagged.

TS-072 — Paused labor (Calculation; traces: FR-058, FR-117; no rule)

GIVEN 45 minutes elapsed with ten minutes paused,

WHEN the stage closes without releasing its bay,

THEN 35 active minutes and 45 occupied minutes result.

TS-073 — Capacity metric (Calculation; traces: FR-025, FR-027, FR-031, FR-033; no rule)

GIVEN 480 staffed minutes include 60 closed minutes,

WHEN 315 minutes were occupied,

THEN utilization is 75 percent.

TS-074 — Unresolved rework (Negative; traces: FR-061, FR-063, FR-065, FR-069; no rule)

GIVEN the invoice is settled but a mandatory check failed,

WHEN staff request release,

THEN custody remains active.

TS-075 — Material replay (Recovery; traces: FR-054, FR-076, FR-078; no rule)

GIVEN one 120 mL issue has committed,

WHEN the tablet retries the same operation,

THEN 1,880 mL remains from 2,000.

TS-076 — Last plan use (Concurrency; traces: FR-081, FR-083; no rule)

GIVEN only one use remains,

WHEN two branches reserve it,

THEN one hold succeeds.

TS-077 — Split settlement (Calculation; traces: FR-088, FR-096; no rule)

GIVEN USD 27 is due and USD 5 is prepaid,

WHEN USD 10 cash and USD 12 QR are confirmed,

THEN the balance reaches zero.

TS-078 — QR screenshot (Negative; traces: FR-096, FR-125; no rule)

GIVEN USD 12 QR is pending,

WHEN a customer presents a screenshot only,

THEN USD 12 remains unpaid.

TS-079 — Mixed currency (Calculation; traces: FR-088, FR-096; no rule)

GIVEN USD 22 remains at 4000 KHR per USD,

WHEN KHR 88000 is received,

THEN the remaining balance is zero.

TS-080 — Refund replay (Recovery; traces: FR-092, FR-098, FR-125; no rule)

GIVEN USD 5 payout is uncertain,

WHEN the same success event arrives twice,

THEN one USD 5 refund posts.

TS-081 — Revoked collector (Security; traces: FR-013, FR-065, FR-069; no rule)

GIVEN collection rights were revoked after dispatch,

WHEN the old token is presented,

THEN release fails and the key remains held.

TS-082 — Fleet limit (Negative; traces: FR-105, FR-109; no rule)

GIVEN USD 90 of USD 100 is committed,

WHEN another USD 15 is requested,

THEN the deferred allocation fails.

TS-083 — Team allocation (Calculation; traces: FR-115, FR-119; no rule)

GIVEN USD 2.70 is split 60 and 40 percent,

WHEN the allocation posts,

THEN USD 1.62 and USD 1.08 are recorded.

TS-084 — Protected evidence (Security; traces: FR-045, FR-067; no rule)

GIVEN an open incident holds an image,

WHEN scheduled cleanup runs,

THEN the image is retained with the hold reference.

TS-085 — Checkout retry (Recovery; traces: FR-088, FR-094; no rule)

GIVEN printer connection failed after commit,

WHEN the cashier requests another copy,

THEN one invoice remains and a marked copy prints.

TS-086 — Cross-branch evidence (Security; traces: FR-005, FR-045; no rule)

GIVEN a user has PP01 only,

WHEN the user requests a protected SR01 photograph,

THEN the request is denied and logged.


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


# 24. Project Scope and Implementation Phases


| Stage | Scope | Exit condition |
|---|---|---|
| Discovery | Branch survey, service durations, rate cards, intake forms, custody and provider contracts | Owners sign the working rules and test fixtures |
| Phase 1 | Registration, booking, bays, estimates, production, quality, supplies, billing, staffing and reports | One branch reconciles a complete day including a failed check and interrupted payment |
| Phase 2 | Memberships, points and fleet credit | Deferred balances, expiry exceptions and statements reconcile |
| Rollout | Extend branch by branch | Opening balances, staff grants and recovery rehearsal accepted |

Keep dependent features disabled until the associated phase is accepted. A phase 1 private checkout cannot select deferred fleet settlement.


# 25. Risks and Mitigation


| Risk | Signal | Owner and response |
|---|---|---|
| Unrealistic promises | Frequent late handovers | Lead compares actual stage times and revises future buffers |
| Wrong vehicle release | Duplicate tags or ambiguous plate | Manager verifies authority and reconciles custody before release |
| Disputed scope | Missing decision evidence | Adviser stops extra work and requests explicit approval |
| Understated costs | Rework without stock movement | Lead reconciles corrective stages with labor and supplies |
| Double payment | Provider response delayed | Cashier retrieves original outcome before retry |
| Photo disclosure | Unexpected export request | Privacy lead restricts access and reviews audit evidence |


# 26. Appendices

The appendices provide deployment, traceability, inventory and reference material. Appendices B, C, D, E and H are generated from the same requirement registry as Sections 7–23, so identifiers are consistent.


## Appendix A. Docker Compose Deployment Blueprint

Pilot deployment excerpt. Pin images, keep secrets outside source control and protect persistent volumes. Add approved ingress, branch printing, monitoring and backup services before production.

services:

web:

image: ${WEB_IMAGE}

networks: [edge, app]

api:

image: ${API_IMAGE}

env_file: ./secrets/api.env

networks: [app, data]

worker:

image: ${WORKER_IMAGE}

env_file: ./secrets/worker.env

networks: [data, outbound]

postgres:

image: ${POSTGRES_IMAGE}

env_file: ./secrets/postgres.env

volumes: ["db:/var/lib/postgresql/data"]

networks: [data]

redis:

image: ${REDIS_IMAGE}

networks: [data]

objectstore:

image: ${MINIO_IMAGE}

command: ["server", "/data"]

env_file: ./secrets/storage.env

volumes: ["media:/data"]

networks: [data]

networks:

edge: {}

app: {internal: true}

data: {internal: true}

outbound: {}

volumes:

db: {}

media: {}


## Appendix B. Requirements Traceability Matrix

Every mandatory functional requirement is mapped to business rules, database entities, API endpoints, UI screens, acceptance criteria, acceptance test cases and Given-When-Then scenarios. Optional requirements follow the same pattern when enabled.


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-001 | Keep branch codes unique per operator | 1 | BR-IAM-01 | branches | API-IAM-005 | UI-IAM-01 | AC-001 | AT-001 ; TS-001 |
| FR-002 | Preserve historical receipt details after closure | 1 | BR-IAM-01 | branches | API-IAM-006 | UI-IAM-01 | AC-002 | AT-002 |
| FR-003 | End active access when a staff account is disabled | 1 | BR-IAM-02 | users | API-IAM-012 | UI-IAM-02 | AC-003 | AT-003 ; TS-002 |
| FR-004 | Require a second factor for privileged staff | 1 | BR-IAM-02 | users | API-IAM-013 | UI-IAM-02 | AC-004 | AT-004 |
| FR-005 | Restrict assignments by branch and effective date | 1 | — | grants | API-IAM-019 | UI-IAM-03 | AC-005 | AT-005 ; TS-003, TS-086 |
| FR-006 | Expire relief access at its recorded end | 1 | — | grants | API-IAM-020 | UI-IAM-03 | AC-006 | AT-006 |
| FR-007 | Bind a reception terminal to one branch | 1 | — | terminals | API-IAM-026 | UI-IAM-04 | AC-007 | AT-007 ; TS-004 |
| FR-008 | Revoke retired devices before accepting another job | 1 | — | terminals | API-IAM-027 | UI-IAM-04 | AC-008 | AT-008 |
| FR-009 | Support a walk-in without a phone number | 1 | BR-CRM-01 | customers | API-CRM-004 | UI-CRM-01 | AC-009 | AT-009 ; TS-005 |
| FR-010 | Require review before merging similar profiles | 1 | BR-CRM-01 | customers | API-CRM-003 | UI-CRM-01 | AC-010 | AT-010 |
| FR-011 | Match normalized plates within the issuing region | 1 | BR-CRM-02 | vehicles | API-CRM-009 | UI-CRM-02 | AC-011 | AT-011 ; TS-006, TS-066 |
| FR-012 | Allow temporary identification with visible distinguishing details | 1 | BR-CRM-02 | vehicles | API-CRM-008 | UI-CRM-02 | AC-012 | AT-012 |
| FR-013 | Separate registered contact from authorized collector | 1 | — | custodians | API-CRM-015 | UI-CRM-03 | AC-013 | AT-013 ; TS-007, TS-081 |
| FR-014 | Recheck authority at collection | 1 | — | custodians | API-CRM-016 | UI-CRM-03 | AC-014 | AT-014 |
| FR-015 | Separate service photography from promotional use | 1 | — | consents | API-CRM-021 | UI-CRM-04 | AC-015 | AT-015 ; TS-008, TS-067 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-016 | Honor withdrawal before queued marketing dispatch | 1 | — | consents | API-CRM-020 | UI-CRM-04 | AC-016 | AT-016 |
| FR-017 | Version each service with duration and required bay type | 1 | BR-CAT-01 | services | API-CAT-005 | UI-CAT-01 | AC-017 | AT-017 ; TS-009 |
| FR-018 | Prevent new bookings of retired services | 1 | BR-CAT-01 | services | API-CAT-006 | UI-CAT-01 | AC-018 | AT-018 |
| FR-019 | Store ordered component stages for each package revision | 1 | BR-CAT-02 | packages | API-CAT-012 | UI-CAT-02 | AC-019 | AT-019 ; TS-010 |
| FR-020 | Prevent charging included components twice | 1 | BR-CAT-02 | packages | API-CAT-013 | UI-CAT-02 | AC-020 | AT-020 |
| FR-021 | Resolve exactly one effective rate for vehicle class and branch | 1 | BR-CAT-03 | rates | API-CAT-019 | UI-CAT-03 | AC-021 | AT-021 ; TS-011 |
| FR-022 | Reject overlapping rates for one price key | 1 | BR-CAT-03 | rates | API-CAT-020 | UI-CAT-03 | AC-022 | AT-022 |
| FR-023 | Restrict discounts to eligible approved lines | 1 | BR-CAT-04 | promotions | API-CAT-026 | UI-CAT-04 | AC-023 | AT-023 ; TS-012 |
| FR-024 | Block incompatible simultaneous offers | 1 | BR-CAT-04 | promotions | API-CAT-027 | UI-CAT-04 | AC-024 | AT-024 |
| FR-025 | Match bay capability and size to the vehicle and stage | 1 | BR-BAY-01 | bays | API-BAY-005 | UI-BAY-01 | AC-025 | AT-025 ; TS-013, TS-062, TS-073 |
| FR-026 | Flag affected reservations before blocking a bay | 1 | BR-BAY-01 | bays | API-BAY-006 | UI-BAY-01 | AC-026 | AT-026 |
| FR-027 | Reject competing active allocations over the same blocked interval | 1 | BR-BAY-02 | allocations | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-027 | AT-027 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 |
| FR-028 | Release expired holds before offering capacity | 1 | BR-BAY-02 | allocations | API-BAY-013 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-028 | AT-028 |
| FR-029 | Reserve scarce equipment for required stage intervals | 1 | — | equipment | API-BAY-019 | UI-BAY-03 | AC-029 | AT-029 ; TS-015 |
| FR-030 | Remove unavailable equipment from recommendations | 1 | — | equipment | API-BAY-020 | UI-BAY-03 | AC-030 | AT-030 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-031 | Record planned and unexpected downtime against one resource | 1 | — | outages | API-BAY-025 | UI-BAY-04 | AC-031 | AT-031 ; TS-016, TS-071, TS-073 |
| FR-032 | Require a named clearance before return to service | 1 | — | outages | API-BAY-024 | UI-BAY-04 | AC-032 | AT-032 |
| FR-033 | Calculate occupied time and cleanup as separate half-open intervals | 1 | — | allocations | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-033 | AT-033 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 |
| FR-034 | Confirm an appointment only after all required intervals are secured | 1 | BR-BKG-01 | bookings | API-BKG-005 | UI-BKG-01, UI-BKG-05 | AC-034 | AT-034 ; TS-017, TS-061, TS-063, TS-064, TS-065 |
| FR-035 | Use the quoted schedule when confirming a live hold | 1 | BR-BKG-01 | bookings | API-BKG-006 | UI-BKG-01, UI-BKG-05 | AC-035 | AT-035 |
| FR-036 | Create one active queue ticket per arrival | 1 | BR-BKG-02 | tickets | API-BKG-013 | UI-BKG-02, UI-BKG-05 | AC-036 | AT-036 ; TS-018, TS-064 |
| FR-037 | Show an anonymous public queue token | 1 | BR-BKG-02 | tickets | API-BKG-012 | UI-BKG-02, UI-BKG-05 | AC-037 | AT-037 |
| FR-038 | Offer a released interval to compatible waiting requests | 1 | — | waitlist | API-BKG-019 | UI-BKG-03 | AC-038 | AT-038 ; TS-019 |
| FR-039 | Revalidate capacity before accepting an offer | 1 | — | waitlist | API-BKG-020 | UI-BKG-03 | AC-039 | AT-039 |
| FR-040 | Send a reminder only for the latest confirmed schedule | 1 | — | reminders | API-BKG-026 | UI-BKG-04 | AC-040 | AT-040 ; TS-020 |
| FR-041 | Suppress cancelled appointment reminders | 1 | — | reminders | API-BKG-027 | UI-BKG-04 | AC-041 | AT-041 |
| FR-042 | Apply the stored cancellation policy to missed visits and route unclear deposits for review | 1 | — | bookings | API-BKG-007 | UI-BKG-01, UI-BKG-05 | AC-042 | AT-042 |
| FR-043 | Record visible condition by vehicle zone before work | 1 | BR-INT-01 | inspections | API-INT-004 | UI-INT-01, UI-INT-05 | AC-043 | AT-043 ; TS-021, TS-066, TS-067, TS-068 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-044 | Capture acknowledgment or a documented exception | 1 | BR-INT-01 | inspections | API-INT-003 | UI-INT-01, UI-INT-05 | AC-044 | AT-044 |
| FR-045 | Bind every image to its visit and permitted purpose | 1 | BR-INT-02 | photos | API-INT-009 | UI-INT-02, UI-INT-05 | AC-045 | AT-045 ; TS-022, TS-067, TS-084, TS-086 |
| FR-046 | Remove restricted evidence from ordinary staff view | 1 | BR-INT-02 | photos | API-INT-008 | UI-INT-02, UI-INT-05 | AC-046 | AT-046 |
| FR-047 | Assign a unique active key tag at check-in | 1 | BR-INT-03 | key_events | API-INT-014 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-047 | AT-047 ; TS-023, TS-068 |
| FR-048 | Record each transfer of custody in sequence | 1 | BR-INT-03 | key_events | API-INT-013 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-048 | AT-048 |
| FR-049 | Show itemized scope and total before work begins | 1 | BR-INT-04 | estimates | API-INT-019 | UI-INT-04, UI-INT-05 | AC-049 | AT-049 ; TS-024, TS-070 |
| FR-050 | Freeze the accepted revision and customer evidence | 1 | BR-INT-04 | estimates | API-INT-020 | UI-INT-04, UI-INT-05 | AC-050 | AT-050 |
| FR-051 | Require customer evidence tied to the precise offer version and collection promise | 1 | — | estimates | API-INT-020 | UI-INT-04, UI-INT-05 | AC-051 | AT-051 |
| FR-052 | Open one active work order per authorized intake | 1 | BR-JOB-01 | jobs | API-JOB-006 | UI-JOB-01, UI-JOB-05 | AC-052 | AT-052 ; TS-025 |
| FR-053 | Start only with accepted scope and custody evidence | 1 | BR-JOB-01 | jobs | API-JOB-003 | UI-JOB-01, UI-JOB-05 | AC-053 | AT-053 |
| FR-054 | Enforce stage dependencies and recorded waiting periods | 1 | BR-JOB-02 | stages | API-JOB-012 | UI-JOB-02, UI-JOB-05 | AC-054 | AT-054 ; TS-026, TS-075 |
| FR-055 | Require completed checklist evidence before stage completion | 1 | BR-JOB-02 | stages | API-JOB-013 | UI-JOB-02, UI-JOB-05 | AC-055 | AT-055 |
| FR-056 | Obtain authorization for additional work and revised collection time | 1 | BR-JOB-03 | changes | API-JOB-021 | UI-JOB-03 | AC-056 | AT-056 ; TS-027, TS-069, TS-070 |
| FR-057 | Retain the original scope after refusal | 1 | BR-JOB-03 | changes | API-JOB-022 | UI-JOB-03 | AC-057 | AT-057 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-058 | Record pauses and resumptions without deleting prior events | 1 | — | stage_events | API-JOB-028 | UI-JOB-04 | AC-058 | AT-058 ; TS-028, TS-072 |
| FR-059 | Retain the occupied bay during a pause unless explicitly released | 1 | — | stage_events | API-JOB-027 | UI-JOB-04 | AC-059 | AT-059 |
| FR-060 | Retain completed tasks and material evidence on early cancellation | 1 | — | jobs | API-JOB-005 | UI-JOB-01, UI-JOB-05 | AC-060 | AT-060 |
| FR-061 | Apply a service-specific checklist to completed work | 1 | BR-QAC-01 | checks | API-QAC-004 | UI-QAC-01, UI-QAC-05 | AC-061 | AT-061 ; TS-029, TS-074 |
| FR-062 | Require independent final review for configured premium packages | 1 | BR-QAC-01 | checks | API-QAC-003 | UI-QAC-01, UI-QAC-05 | AC-062 | AT-062 |
| FR-063 | Link failed checks to corrective work without new customer charges | 1 | BR-QAC-02 | reworks | API-QAC-009 | UI-QAC-02 | AC-063 | AT-063 ; TS-030, TS-074 |
| FR-064 | Require a passing recheck before closure | 1 | BR-QAC-02 | reworks | API-QAC-008 | UI-QAC-02 | AC-064 | AT-064 |
| FR-065 | Verify collection authority, quality and payment clearance together | 1 | BR-QAC-03 | handovers | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-065 | AT-065 ; TS-031, TS-074, TS-081 |
| FR-066 | Complete collection and key return once | 1 | BR-QAC-03 | handovers | API-QAC-016 | UI-QAC-03, UI-QAC-05 | AC-066 | AT-066 |
| FR-067 | Compare disputed condition with time-stamped intake evidence | 1 | — | incidents | API-QAC-021 | UI-QAC-04 | AC-067 | AT-067 ; TS-032, TS-084 |
| FR-068 | Preserve evidence while an incident is under review | 1 | — | incidents | API-QAC-020 | UI-QAC-04 | AC-068 | AT-068 |
| FR-069 | Allow deferred clearance only within valid fleet authority or an independently approved financial exception | 1 | — | handovers | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-069 | AT-069 ; TS-031, TS-074, TS-081 |
| FR-070 | Convert purchases to one inventory base unit | 1 | BR-INV-01 | products | API-INV-005 | UI-INV-01 | AC-070 | AT-070 ; TS-033 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-071 | Flag availability at or below reorder level | 1 | BR-INV-01 | products | API-INV-006 | UI-INV-01 | AC-071 | AT-071 |
| FR-072 | Reject duplicate supplier deliveries for the same product line | 1 | BR-INV-02 | receipts | API-INV-012 | UI-INV-02 | AC-072 | AT-072 ; TS-034 |
| FR-073 | Reverse only supported unconsumed quantities | 1 | BR-INV-02 | receipts | API-INV-013 | UI-INV-02 | AC-073 | AT-073 |
| FR-074 | Version expected material usage by service and class | 1 | — | standards | API-INV-019 | UI-INV-03 | AC-074 | AT-074 ; TS-035 |
| FR-075 | Keep estimates separate from actual consumption | 1 | — | standards | API-INV-020 | UI-INV-03 | AC-075 | AT-075 |
| FR-076 | Post actual material use once against the stage | 1 | BR-INV-04 | movements | API-INV-025 | UI-INV-04 | AC-076 | AT-076 ; TS-036, TS-075 |
| FR-077 | Include rework materials in actual costs | 1 | BR-INV-04 | movements | API-INV-024 | UI-INV-04 | AC-077 | AT-077 |
| FR-078 | Report actual material variance against the captured service standard | 1 | — | movements | API-INV-025 | UI-INV-04 | AC-078 | AT-078 ; TS-036, TS-075 |
| FR-079 | Bind prepaid plans to a versioned benefit and validity period | 2 | BR-MEM-01 | plans | API-MEM-005 | UI-MEM-01 | AC-079 | AT-079 ; TS-037 |
| FR-080 | Keep existing contracts on their sold terms | 2 | BR-MEM-01 | plans | API-MEM-006 | UI-MEM-01 | AC-080 | AT-080 |
| FR-081 | Verify settled purchase before activating prepaid benefits | 2 | BR-MEM-02 | memberships | API-MEM-012 | UI-MEM-02 | AC-081 | AT-081 ; TS-038, TS-076 |
| FR-082 | Check vehicle restrictions at redemption | 2 | BR-MEM-02 | memberships | API-MEM-013 | UI-MEM-02 | AC-082 | AT-082 |
| FR-083 | Lock the remaining balance when reserving a wash | 2 | BR-MEM-03 | redemptions | API-MEM-019 | UI-MEM-03 | AC-083 | AT-083 ; TS-039, TS-076 |
| FR-084 | Commit only once at authorized completion | 2 | BR-MEM-03 | redemptions | API-MEM-020 | UI-MEM-03 | AC-084 | AT-084 |
| FR-085 | Award points only on eligible settled spend | 2 | — | points | API-MEM-026 | UI-MEM-04 | AC-085 | AT-085 ; TS-040 |
| FR-086 | Reverse only points affected by a credit | 2 | — | points | API-MEM-025 | UI-MEM-04 | AC-086 | AT-086 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-087 | Restore a reserved benefit when an unused appointment is cancelled | 2 | — | redemptions | API-MEM-021 | UI-MEM-03 | AC-087 | AT-087 |
| FR-088 | Compute charges from approved billable lines on the server | 1 | BR-BIL-01 | invoices | API-BIL-005 | UI-BIL-01, UI-BIL-05 | AC-088 | AT-088 ; TS-041, TS-077, TS-079, TS-085 |
| FR-089 | Block silent edits after issue | 1 | BR-BIL-01 | invoices | API-BIL-006 | UI-BIL-01, UI-BIL-05 | AC-089 | AT-089 |
| FR-090 | Allocate discounts proportionally with deterministic rounding | 1 | BR-BIL-02 | lines | API-BIL-012 | UI-BIL-02, UI-BIL-05 | AC-090 | AT-090 ; TS-042, TS-069 |
| FR-091 | Ensure line totals match invoice totals | 1 | BR-BIL-02 | lines | API-BIL-013 | UI-BIL-02, UI-BIL-05 | AC-091 | AT-091 |
| FR-092 | Limit cumulative credits to the original net line | 1 | — | credits | API-BIL-019 | UI-BIL-03 | AC-092 | AT-092 ; TS-043, TS-080 |
| FR-093 | Require independent approval before posting | 1 | — | credits | API-BIL-020 | UI-BIL-03 | AC-093 | AT-093 |
| FR-094 | Archive the issued receipt with original values | 1 | — | documents | API-BIL-025 | UI-BIL-04 | AC-094 | AT-094 ; TS-044, TS-085 |
| FR-095 | Mark each reprint with a copy sequence | 1 | — | documents | API-BIL-024 | UI-BIL-04 | AC-095 | AT-095 |
| FR-096 | Apply a confirmed deposit to one invoice only | 1 | BR-PAY-01 | payments | API-PAY-005 | UI-PAY-01, UI-BIL-05 | AC-096 | AT-096 ; TS-045, TS-065, TS-077, TS-078, TS-079 |
| FR-097 | Require confirmed settlement for each split payment | 1 | BR-PAY-01 | payments | API-PAY-006 | UI-PAY-01, UI-BIL-05 | AC-097 | AT-097 |
| FR-098 | Limit payouts to approved refundable funds | 1 | BR-PAY-02 | refunds | API-PAY-013 | UI-PAY-02 | AC-098 | AT-098 ; TS-046, TS-080 |
| FR-099 | Investigate unknown provider outcomes before retry | 1 | BR-PAY-02 | refunds | API-PAY-014 | UI-PAY-02 | AC-099 | AT-099 |
| FR-100 | Calculate expected drawer cash independently of QR funds | 1 | BR-PAY-03 | shifts | API-PAY-020 | UI-PAY-03, UI-GOV-05 | AC-100 | AT-100 ; TS-047 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-101 | Require explanation for cash discrepancies | 1 | BR-PAY-03 | shifts | API-PAY-019 | UI-PAY-03, UI-GOV-05 | AC-101 | AT-101 |
| FR-102 | Balance each accounting export by currency and event | 1 | — | journals | API-PAY-025 | UI-PAY-04 | AC-102 | AT-102 ; TS-048 |
| FR-103 | Use compensating entries for corrections | 1 | — | journals | API-PAY-024 | UI-PAY-04 | AC-103 | AT-103 |
| FR-104 | Preserve original currency and the accepted conversion rate on mixed tender | 1 | — | payments | API-PAY-007 | UI-PAY-01, UI-BIL-05 | AC-104 | AT-104 |
| FR-105 | Check available account credit before accepting deferred payment | 2 | BR-FLT-01 | accounts | API-FLT-005 | UI-FLT-01 | AC-105 | AT-105 ; TS-049, TS-082 |
| FR-106 | Stop new credit on suspended accounts | 2 | BR-FLT-01 | accounts | API-FLT-006 | UI-FLT-01 | AC-106 | AT-106 |
| FR-107 | Check vehicle enrollment against service date | 2 | BR-FLT-02 | fleet_units | API-FLT-012 | UI-FLT-02 | AC-107 | AT-107 ; TS-050 |
| FR-108 | Preserve historic cost centres | 2 | BR-FLT-02 | fleet_units | API-FLT-013 | UI-FLT-02 | AC-108 | AT-108 |
| FR-109 | Require valid fleet approval for the exact job scope | 2 | — | authorizations | API-FLT-019 | UI-FLT-03 | AC-109 | AT-109 ; TS-051, TS-082 |
| FR-110 | Revalidate increases against the approved ceiling | 2 | — | authorizations | API-FLT-020 | UI-FLT-03 | AC-110 | AT-110 |
| FR-111 | Group eligible fleet invoices once per billing cycle | 2 | — | statements | API-FLT-026 | UI-FLT-04, UI-GOV-05 | AC-111 | AT-111 ; TS-052 |
| FR-112 | Allocate partial receipts by original invoice | 2 | — | statements | API-FLT-027 | UI-FLT-04, UI-GOV-05 | AC-112 | AT-112 |
| FR-113 | Check assigned staff skills and duty intervals | 1 | BR-HR-01 | rosters | API-HR-005 | UI-HR-01 | AC-113 | AT-113 ; TS-053 |
| FR-114 | Prevent overlapping cross-branch duty | 1 | BR-HR-01 | rosters | API-HR-006 | UI-HR-01 | AC-114 | AT-114 |
| FR-115 | Prevent overlapping exclusive assignments | 1 | BR-HR-02 | assignments | API-HR-012 | UI-HR-02, UI-JOB-05 | AC-115 | AT-115 ; TS-054, TS-083 |
| FR-116 | Validate team contribution shares | 1 | BR-HR-02 | assignments | API-HR-013 | UI-HR-02, UI-JOB-05 | AC-116 | AT-116 |

Appendix B. Requirements Traceability Matrix


| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-117 | Measure actual labor separately from elapsed bay time | 1 | — | time_entries | API-HR-019 | UI-HR-03 | AC-117 | AT-117 ; TS-055, TS-072 |
| FR-118 | Route manual time changes for approval | 1 | — | time_entries | API-HR-020 | UI-HR-03 | AC-118 | AT-118 |
| FR-119 | Calculate incentives on eligible settled service revenue | 1 | BR-HR-04 | incentives | API-HR-027 | UI-HR-04 | AC-119 | AT-119 ; TS-056, TS-083 |
| FR-120 | Adjust incentives after refunds | 1 | BR-HR-04 | incentives | API-HR-028 | UI-HR-04 | AC-120 | AT-120 |
| FR-121 | Limit operational reports to assigned branches | 1 | BR-GOV-01 | reports | API-GOV-004 | UI-GOV-01, UI-GOV-05 | AC-121 | AT-121 ; TS-057 |
| FR-122 | Recheck export permission on download | 1 | BR-GOV-01 | reports | API-GOV-003 | UI-GOV-01, UI-GOV-05 | AC-122 | AT-122 |
| FR-123 | Deduplicate status messages by job and revision | 1 | BR-GOV-02 | messages | API-GOV-010 | UI-GOV-02 | AC-123 | AT-123 ; TS-058 |
| FR-124 | Retain failures for controlled retry | 1 | BR-GOV-02 | messages | API-GOV-011 | UI-GOV-02 | AC-124 | AT-124 |
| FR-125 | Authenticate incoming provider events before updating tender | 1 | — | events | API-GOV-016 | UI-GOV-03 | AC-125 | AT-125 ; TS-059, TS-078, TS-080 |
| FR-126 | Reject conflicting duplicate callbacks | 1 | — | events | API-GOV-015 | UI-GOV-03 | AC-126 | AT-126 |
| FR-127 | Record sensitive staff actions with actor and branch | 1 | — | audits | API-GOV-020 | UI-GOV-04 | AC-127 | AT-127 ; TS-060 |
| FR-128 | Limit exported evidence to approved fields | 1 | — | audits | API-GOV-019 | UI-GOV-04 | AC-128 | AT-128 |


## Appendix C. Database Data Dictionary Catalogue

The complete column-level data dictionary is Section 10.2 (60 tables). This catalogue indexes every table with its module, kind, column count and the number of the subsection that defines it.


| Table | Module | Kind | Specific columns | Defined in | Description |
|---|---|---|---|---|---|
| branches | M01 Branch administration | master | 6 | 10.2.1 | Branches for branch administration. |
| users | M01 Branch administration | master | 4 | 10.2.2 | Users for branch administration. |
| grants | M01 Branch administration | master | 5 | 10.2.3 | Grants for branch administration. |
| terminals | M01 Branch administration | master | 4 | 10.2.4 | Terminals for branch administration. |
| customers | M02 Customers and vehicles | master | 4 | 10.2.5 | Customers for customers and vehicles. |
| vehicles | M02 Customers and vehicles | master | 8 | 10.2.6 | Vehicles for customers and vehicles. |
| custodians | M02 Customers and vehicles | master | 5 | 10.2.7 | Custodians for customers and vehicles. |
| consents | M02 Customers and vehicles | master | 6 | 10.2.8 | Consents for customers and vehicles. |
| services | M03 Services and pricing | master | 7 | 10.2.9 | Services for services and pricing. |
| packages | M03 Services and pricing | master | 6 | 10.2.10 | Packages for services and pricing. |
| rates | M03 Services and pricing | master | 9 | 10.2.11 | Rates for services and pricing. |
| promotions | M03 Services and pricing | master | 7 | 10.2.12 | Promotions for services and pricing. |
| bays | M04 Bays and equipment | master | 5 | 10.2.13 | Bays for bays and equipment. |
| allocations | M04 Bays and equipment | doc | 8 | 10.2.14 | Allocations for bays and equipment. |
| equipment | M04 Bays and equipment | master | 5 | 10.2.15 | Equipment for bays and equipment. |

Appendix C. Database Data Dictionary Catalogue


| Table | Module | Kind | Specific columns | Defined in | Description |
|---|---|---|---|---|---|
| outages | M04 Bays and equipment | master | 6 | 10.2.16 | Outages for bays and equipment. |
| bookings | M05 Bookings and walk-in queue | doc | 9 | 10.2.17 | Bookings for bookings and walk-in queue. |
| tickets | M05 Bookings and walk-in queue | doc | 7 | 10.2.18 | Tickets for bookings and walk-in queue. |
| waitlist | M05 Bookings and walk-in queue | master | 6 | 10.2.19 | Waitlist for bookings and walk-in queue. |
| reminders | M05 Bookings and walk-in queue | master | 5 | 10.2.20 | Reminders for bookings and walk-in queue. |
| inspections | M06 Intake and key custody | master | 7 | 10.2.21 | Inspections for intake and key custody. |
| photos | M06 Intake and key custody | master | 9 | 10.2.22 | Photos for intake and key custody. |
| key_events | M06 Intake and key custody | ledger | 8 | 10.2.23 | Key events for intake and key custody. |
| estimates | M06 Intake and key custody | doc | 12 | 10.2.24 | Estimates for intake and key custody. |
| jobs | M07 Wash and detailing operations | doc | 7 | 10.2.25 | Jobs for wash and detailing operations. |
| stages | M07 Wash and detailing operations | doc | 9 | 10.2.26 | Stages for wash and detailing operations. |
| changes | M07 Wash and detailing operations | doc | 7 | 10.2.27 | Changes for wash and detailing operations. |
| stage_events | M07 Wash and detailing operations | ledger | 6 | 10.2.28 | Stage events for wash and detailing operations. |
| checks | M08 Quality and collection | master | 6 | 10.2.29 | Checks for quality and collection. |
| reworks | M08 Quality and collection | doc | 6 | 10.2.30 | Reworks for quality and collection. |
| handovers | M08 Quality and collection | doc | 7 | 10.2.31 | Handovers for quality and collection. |
| incidents | M08 Quality and collection | doc | 7 | 10.2.32 | Incidents for quality and collection. |

Appendix C. Database Data Dictionary Catalogue


| Table | Module | Kind | Specific columns | Defined in | Description |
|---|---|---|---|---|---|
| products | M09 Consumables and purchasing | master | 8 | 10.2.33 | Products for consumables and purchasing. |
| receipts | M09 Consumables and purchasing | doc | 9 | 10.2.34 | Receipts for consumables and purchasing. |
| standards | M09 Consumables and purchasing | master | 5 | 10.2.35 | Standards for consumables and purchasing. |
| movements | M09 Consumables and purchasing | ledger | 10 | 10.2.36 | Movements for consumables and purchasing. |
| plans | M10 Memberships and rewards | master | 8 | 10.2.37 | Plans for memberships and rewards. |
| memberships | M10 Memberships and rewards | doc | 6 | 10.2.38 | Memberships for memberships and rewards. |
| redemptions | M10 Memberships and rewards | doc | 6 | 10.2.39 | Redemptions for memberships and rewards. |
| points | M10 Memberships and rewards | ledger | 6 | 10.2.40 | Points for memberships and rewards. |
| invoices | M11 Billing and checkout | doc | 11 | 10.2.41 | Invoices for billing and checkout. |
| lines | M11 Billing and checkout | master | 8 | 10.2.42 | Lines for billing and checkout. |
| credits | M11 Billing and checkout | doc | 6 | 10.2.43 | Credits for billing and checkout. |
| documents | M11 Billing and checkout | master | 5 | 10.2.44 | Documents for billing and checkout. |
| payments | M12 Payments and reconciliation | doc | 12 | 10.2.45 | Payments for payments and reconciliation. |
| refunds | M12 Payments and reconciliation | doc | 6 | 10.2.46 | Refunds for payments and reconciliation. |
| shifts | M12 Payments and reconciliation | doc | 8 | 10.2.47 | Shifts for payments and reconciliation. |
| journals | M12 Payments and reconciliation | ledger | 7 | 10.2.48 | Journals for payments and reconciliation. |
| accounts | M13 Fleet accounts | master | 5 | 10.2.49 | Accounts for fleet accounts. |

Appendix C. Database Data Dictionary Catalogue


| Table | Module | Kind | Specific columns | Defined in | Description |
|---|---|---|---|---|---|
| fleet_units | M13 Fleet accounts | master | 5 | 10.2.50 | Fleet units for fleet accounts. |
| authorizations | M13 Fleet accounts | master | 6 | 10.2.51 | Authorizations for fleet accounts. |
| statements | M13 Fleet accounts | doc | 6 | 10.2.52 | Statements for fleet accounts. |
| rosters | M14 Staff scheduling and incentives | master | 5 | 10.2.53 | Rosters for staff scheduling and incentives. |
| assignments | M14 Staff scheduling and incentives | master | 6 | 10.2.54 | Assignments for staff scheduling and incentives. |
| time_entries | M14 Staff scheduling and incentives | master | 5 | 10.2.55 | Time entries for staff scheduling and incentives. |
| incentives | M14 Staff scheduling and incentives | doc | 7 | 10.2.56 | Incentives for staff scheduling and incentives. |
| reports | M15 Reporting and integrations | master | 5 | 10.2.57 | Reports for reporting and integrations. |
| messages | M15 Reporting and integrations | master | 6 | 10.2.58 | Messages for reporting and integrations. |
| events | M15 Reporting and integrations | ledger | 6 | 10.2.59 | Events for reporting and integrations. |
| audits | M15 Reporting and integrations | ledger | 7 | 10.2.60 | Audits for reporting and integrations. |


## Appendix D. API Endpoint Inventory

The API exposes 388 endpoints across 61 resources. The table summarizes endpoints per module; full specifications are in Section 15.


| Module | Resources | Endpoints | ID range | Idempotent endpoints |
|---|---|---|---|---|
| M01 Branch administration | branches, users, grants, terminals, auth | 32 | API-IAM-001 – API-IAM-032 | 13 |
| M02 Customers and vehicles | customers, vehicles, custodians, consents | 22 | API-CRM-001 – API-CRM-022 | 9 |
| M03 Services and pricing | services, packages, rates, promotions | 28 | API-CAT-001 – API-CAT-028 | 16 |
| M04 Bays and equipment | bays, allocations, equipment, outages | 26 | API-BAY-001 – API-BAY-026 | 14 |
| M05 Bookings and walk-in queue | bookings, tickets, waitlist, reminders | 28 | API-BKG-001 – API-BKG-028 | 13 |
| M06 Intake and key custody | inspections, photos, key_events, estimates | 22 | API-INT-001 – API-INT-022 | 9 |
| M07 Wash and detailing operations | jobs, stages, changes, stage_events | 28 | API-JOB-001 – API-JOB-028 | 15 |
| M08 Quality and collection | checks, reworks, handovers, incidents | 22 | API-QAC-001 – API-QAC-022 | 10 |
| M09 Consumables and purchasing | products, receipts, standards, movements | 25 | API-INV-001 – API-INV-025 | 14 |
| M10 Memberships and rewards | plans, memberships, redemptions, points | 26 | API-MEM-001 – API-MEM-026 | 15 |
| M11 Billing and checkout | invoices, lines, credits, documents | 26 | API-BIL-001 – API-BIL-026 | 12 |
| M12 Payments and reconciliation | payments, refunds, shifts, journals | 25 | API-PAY-001 – API-PAY-025 | 12 |
| M13 Fleet accounts | accounts, fleet_units, authorizations, statements | 28 | API-FLT-001 – API-FLT-028 | 14 |
| M14 Staff scheduling and incentives | rosters, assignments, time_entries, incentives | 30 | API-HR-001 – API-HR-030 | 18 |
| M15 Reporting and integrations | reports, messages, events, audits | 20 | API-GOV-001 – API-GOV-020 | 6 |


## Appendix E. UI Screen Inventory and Navigation Map

The sidebar hierarchy, screen inventory and routes are specified in Sections 14.1 and 14.3. The table below groups screens by top-level navigation entry.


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

Appendix E. UI Screen Inventory and Navigation Map


| Navigation group | Screens |
|---|---|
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

Appendix E. UI Screen Inventory and Navigation Map


| Navigation group | Screens |
|---|---|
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


## Appendix F. Accounting Export and Control Accounts

Each example is a proposed mapping for a specific business event. Finance approves recognition timing and account codes.

Proposed export accounts


| Code | Account | Type | Normal balance | Group |
|---|---|---|---|---|
| 101 | Drawer | Asset | DR | No |
| 102 | Provider clearing | Asset | DR | No |
| 110 | Receivables | Asset | DR | No |
| 130 | Materials | Asset | DR | No |
| 201 | Supplier payable | Liability | CR | No |
| 210 | Deposits | Liability | CR | No |
| 220 | Prepaid plans | Liability | CR | No |
| 400 | Service income | Income | CR | No |
| 501 | Materials consumed | Expense | DR | No |


| Example | Transaction | Trigger and transaction boundary | Debit | Credit | Balanced | Notes |
|---|---|---|---|---|---|---|
| EX-01 | Booking deposit | Confirmed electronic deposit | 102 Provider clearing 5.00 | 210 Deposits 5.00 | Yes | Hold until applied or refunded. |
| EX-02 | Invoice I17 | Approved services | 110 Receivables 27.00 | 400 Service income 27.00 | Yes | USD 30 less USD 3. |
| EX-03 | Settlement | Deposit plus split tender | 210 Deposits 5.00; 101 Drawer 10.00; 102 Provider clearing 12.00 | 110 Receivables 27.00 | Yes | No outstanding amount. |
| EX-04 | Credit | Separate correction | 400 Service income 5.00 | 110 Receivables 5.00 | Yes | Customer now has a USD 5 credit. |
| EX-05 | Refund | Confirmed electronic payout | 110 Receivables 5.00 | 102 Provider clearing 5.00 | Yes | Clears credit. |
| EX-06 | Plan sale | Five prepaid washes | 101 Drawer 40.00 | 220 Prepaid plans 40.00 | Yes | Independent example. |
| EX-07 | Plan use | Complete one prepaid wash | 220 Prepaid plans 8.00 | 400 Service income 8.00 | Yes | USD 32 remains deferred. |
| EX-08 | Stock receipt | Two packs | 130 Materials 20.00 | 201 Supplier payable 20.00 | Yes | USD 10 each. |

Export each source event once per currency and retain its event ID on replay. Use a linked reversal to correct posted errors.


## Appendix G. Document Numbering Conventions

Issue permanent internal UUIDs. Use independent branch and year sequences for estimates, jobs, invoices, credits and receipts. PP01-INV-2026-000017 is the full example for I17. Never reuse posted numbers. Queue tokens may restart on the branch business date. A reusable key tag requires a completed return and a new custody chain.


## Appendix H. Business Document Status Transitions

Allowed transitions for every document table. Any other transition returns 409 INVALID_STATE. The status CHECK constraint of each table lists exactly these states.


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

Bookings lifecycle

Jobs lifecycle

Payments lifecycle


## Appendix I. Sample Business Data and Transaction Scenarios

Chan Lina, C17, brings silver SUV V17 to PP01 on 14 December 2026. The booking B17 has a confirmed USD 5 electronic deposit from the prior day. Q17 arrives at 08:50. Intake IN17 records a left-door mark and tag K17. At 09:00 J17 enters W1. At 09:30 the vehicle moves to D1. W1 cleanup lasts until 09:40. Interior work ends at 10:15, with 15 minutes left before the 10:30 promise. The ordinary case passes inspection.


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

Alternative tenders, rework, membership, refund and fleet cases have independent starting states. Wireframes show selected moments and exception paths.


## Appendix J. Environment Variable and Configuration Specifications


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


## Appendix K. Business Document Templates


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


## Appendix L. Data Migration and Reconciliation Plan

Stage branches, staff, resources, service revisions, customers and vehicles before loading open bookings. Quarantine uncertain plate matches. Import open jobs, accepted estimates, active keys, held deposits, unused plans, fleet balances and stock by batch. Map each source reference to a durable target.

Rehearse a masked import and compare counts and monetary totals by branch and currency. Require a physical check of active keys and occupied bays. At cutover freeze source writes, import the final delta and obtain operational and finance acceptance. If reconciliation fails, preserve intervening activity, return to the approved fallback and resolve every orphaned item before reopening.


## Appendix M. Outstanding Stakeholder Decisions and Assumptions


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


## Appendix N. Requirements Coverage Summary and Quality Control Report


### N.1 Coverage Summary (actual counts generated from the registry)


| Item | Count |
|---|---|
| Modules | 15 |
| Functional requirements (total) | 128 |
| — Mandatory | 128 |
| — Optional | 0 |
| Business rules | 40 |
| Non-functional requirements | 39 |
| Security requirements | 27 |
| Localization requirements | 5 |
| Database tables | 60 |
| Database columns (table-specific) | 403 |
| API resources | 61 |
| API endpoints | 388 |
| Permission codes | 198 |
| Roles | 10 |
| UI screens | 67 |
| Wireframes | 14 |
| Business workflows | 17 |
| Reports | 19 |
| Acceptance criteria (FR + NFR + SEC) | 194 |
| Given-When-Then test scenarios | 86 |
| Acceptance test cases (AT, one per FR) | 128 |
| Journal examples (all balanced) | 8 |
| Integration requirements | 0 |
| Figures (including wireframes) | 40 |

N.1 Coverage Summary (actual counts generated from the registry)


| Item | Count |
|---|---|
| Mandatory FRs with explicit GWT scenarios | 63 |
| Mandatory FRs without a UI screen (backend-only) | 0 |


### N.2 Internal Consistency Checks

The checks below were executed automatically by the document generator before export. "FAIL" items, if any, are listed with detail and are tracked in Appendix M.


| Check | Result | Detail |
|---|---|---|
| All foreign keys reference defined tables | Pass |  |
| No FLOAT/DOUBLE/REAL types in data dictionary | Pass |  |
| Monetary columns use exact NUMERIC types | Pass |  |
| Every document table has defined status transitions (Appendix H) | Pass |  |
| State diagram booking_state uses only statuses defined for bookings | Pass |  |
| State diagram job_state uses only statuses defined for jobs | Pass |  |
| State diagram payment_state uses only statuses defined for payments | Pass |  |
| Resource table exists (61 items) | Pass |  |
| Every API permission code is granted to at least one role in the matrix | Pass |  |
| Business rule IDs unique | Pass | 40 rules |
| All API references in FRs resolve to defined endpoints | Pass | [] |
| All table references in FRs exist in the data dictionary | Pass | [] |
| All business-rule references in FRs exist | Pass | [] |
| FR IDs unique and sequential | Pass |  |
| All mandatory FRs use "The system shall" | Pass |  |
| All 15 modules have functional requirements | Pass |  |
| Every UI screen maps to at least one backend endpoint | Pass |  |
| All test-scenario traces resolve to endpoints or business rules | Pass | [] |
| Workflow WF-01 API references resolve | Pass |  |
| Workflow WF-01 traces to at least one FR | Pass |  |
| Workflow WF-02 API references resolve | Pass |  |

N.2 Internal Consistency Checks


| Check | Result | Detail |
|---|---|---|
| Workflow WF-02 traces to at least one FR | Pass |  |
| Workflow WF-03 API references resolve | Pass |  |
| Workflow WF-03 traces to at least one FR | Pass |  |
| Workflow WF-04 API references resolve | Pass |  |
| Workflow WF-04 traces to at least one FR | Pass |  |
| Workflow WF-05 API references resolve | Pass |  |
| Workflow WF-05 traces to at least one FR | Pass |  |
| Workflow WF-06 API references resolve | Pass |  |
| Workflow WF-06 traces to at least one FR | Pass |  |
| Workflow WF-07 API references resolve | Pass |  |
| Workflow WF-07 traces to at least one FR | Pass |  |
| Workflow WF-08 API references resolve | Pass |  |
| Workflow WF-08 traces to at least one FR | Pass |  |
| Workflow WF-09 API references resolve | Pass |  |
| Workflow WF-09 traces to at least one FR | Pass |  |
| Workflow WF-10 API references resolve | Pass |  |
| Workflow WF-10 traces to at least one FR | Pass |  |
| Workflow WF-11 API references resolve | Pass |  |
| Workflow WF-11 traces to at least one FR | Pass |  |
| Workflow WF-12 API references resolve | Pass |  |
| Workflow WF-12 traces to at least one FR | Pass |  |
| Workflow WF-13 API references resolve | Pass |  |
| Workflow WF-13 traces to at least one FR | Pass |  |
| Workflow WF-14 API references resolve | Pass |  |
| Workflow WF-14 traces to at least one FR | Pass |  |
| Workflow WF-15 API references resolve | Pass |  |
| Workflow WF-15 traces to at least one FR | Pass |  |
| Workflow WF-16 API references resolve | Pass |  |

N.2 Internal Consistency Checks


| Check | Result | Detail |
|---|---|---|
| Workflow WF-16 traces to at least one FR | Pass |  |
| Workflow WF-17 API references resolve | Pass |  |
| Workflow WF-17 traces to at least one FR | Pass |  |
| All journal examples are balanced (Σ debit = Σ credit) | Pass | 8 examples checked |
| Every table appears in at least one module ERD | Pass |  |
| All ERD entities are defined tables | Pass |  |
| Every table appears exactly once in Section 10.2 | Pass |  |
| All report source tables are defined | Pass | [] |
| Every mandatory FR has an acceptance criterion | Pass |  |
| Every mandatory FR has an acceptance test case (AT) in the RTM | Pass | 128 AT cases |
| Every business rule is referenced by at least one FR or test | Pass |  |
| Every FR ID referenced in the document exists | Pass |  |
| Every API ID referenced in the document exists | Pass |  |
| Every business rule ID referenced in the document exists | Pass |  |
| Every UI screen ID referenced exists | Pass |  |
| Every test scenario ID referenced exists | Pass |  |
| Declared coverage counts equal registry counts | Pass | FR 128, BR 40, tables 60, endpoints 388, screens 67, workflows 17, reports 19, TS 86 |


### N.3 Backend-Only Requirements

These mandatory requirements have no dedicated screen because they are enforced in the backend or by infrastructure; they are verified through API and integration tests: .


## Appendix O. Mermaid Diagram Source

The rendered figures in this document were produced from the Mermaid definitions below. Keep them under version control with the requirement registry and re-render when the specification changes. Wireframes are produced from HTML mock-ups and are not Mermaid diagrams.


### O.context — System context of the Car Wash & Detailing Management System

flowchart TB

N0["Customer"]

N1["Wash desk"]

N2["Production team"]

N3["Payment provider"]

N4["Fleet office"]

N0 --> N1

N1 --> N2

N1 --> N3

N1 --> N4


### O.modules — Module dependency map

flowchart TB

N0["Booking"]

N1["Intake"]

N2["Approved scope"]

N3["Work stages"]

N4["Quality"]

N5["Collection"]

N6["Invoice"]

N7["Settlement"]

N8["Material issue"]

N0 --> N1

N1 --> N2

N2 --> N3

N3 --> N4

N4 --> N5

N2 --> N6

N6 --> N7

N7 --> N5

N3 --> N8


### O.erd_core — Conceptual ERD of core entities

erDiagram

bays ||--o{ allocations : ""

bookings |o--o{ allocations : ""

stages |o--o{ allocations : ""

customers ||--o{ bookings : ""

vehicles ||--o{ bookings : ""

bookings |o--o{ tickets : ""

vehicles ||--o{ tickets : ""

tickets ||--o{ inspections : ""

vehicles ||--o{ inspections : ""

inspections ||--o{ estimates : ""

inspections ||--o{ jobs : ""

estimates ||--o{ jobs : ""

customers ||--o{ jobs : ""

jobs ||--o{ stages : ""

jobs ||--o{ checks : ""

stages |o--o{ checks : ""

jobs ||--o{ handovers : ""

jobs |o--o{ invoices : ""

customers ||--o{ invoices : ""

invoices |o--o{ payments : ""

bookings |o--o{ payments : ""


### O.erd_02 — ERD — Branch administration

erDiagram

users ||--o{ grants : ""

branches ||--o{ grants : ""

branches ||--o{ terminals : ""


### O.erd_03 — ERD — Customers and vehicles

erDiagram

vehicles ||--o{ custodians : ""

customers ||--o{ custodians : ""

customers ||--o{ consents : ""


### O.erd_04 — ERD — Services and pricing

erDiagram

services |o--o{ rates : ""

packages |o--o{ rates : ""

branches ||--o{ rates : ""


### O.erd_05 — ERD — Bays and equipment

erDiagram

branches ||--o{ bays : ""

bays ||--o{ allocations : ""

bookings |o--o{ allocations : ""

stages |o--o{ allocations : ""

equipment |o--o{ allocations : ""

branches ||--o{ equipment : ""

bays |o--o{ outages : ""

equipment |o--o{ outages : ""

users |o--o{ outages : ""

branches ||--o{ bookings : ""


### O.erd_06 — ERD — Bookings and walk-in queue

erDiagram

customers ||--o{ bookings : ""

vehicles ||--o{ bookings : ""

branches ||--o{ bookings : ""

bookings |o--o{ tickets : ""

vehicles ||--o{ tickets : ""

branches ||--o{ tickets : ""

customers ||--o{ waitlist : ""

vehicles ||--o{ waitlist : ""

bookings ||--o{ reminders : ""


### O.erd_07 — ERD — Intake and key custody

erDiagram

vehicles ||--o{ tickets : ""

tickets ||--o{ inspections : ""

vehicles ||--o{ inspections : ""

users ||--o{ inspections : ""

inspections ||--o{ photos : ""

stages |o--o{ photos : ""

consents ||--o{ photos : ""

inspections ||--o{ key_events : ""

users ||--o{ key_events : ""

inspections ||--o{ estimates : ""


### O.erd_08 — ERD — Wash and detailing operations

erDiagram

users ||--o{ inspections : ""

inspections ||--o{ estimates : ""

inspections ||--o{ jobs : ""

estimates ||--o{ jobs : ""

users ||--o{ jobs : ""

customers ||--o{ jobs : ""

jobs ||--o{ stages : ""

services ||--o{ stages : ""

jobs ||--o{ changes : ""

estimates ||--o{ changes : ""

users ||--o{ changes : ""

stages ||--o{ stage_events : ""

users ||--o{ stage_events : ""


### O.erd_09 — ERD — Quality and collection

erDiagram

users ||--o{ jobs : ""

jobs ||--o{ stages : ""

jobs ||--o{ checks : ""

stages |o--o{ checks : ""

users ||--o{ checks : ""

checks ||--o{ reworks : ""

stages ||--o{ reworks : ""

users ||--o{ reworks : ""

jobs ||--o{ handovers : ""

users |o--o{ handovers : ""

jobs ||--o{ incidents : ""

users ||--o{ incidents : ""


### O.erd_10 — ERD — Consumables and purchasing

erDiagram

services ||--o{ stages : ""

branches ||--o{ receipts : ""

products ||--o{ receipts : ""

products ||--o{ standards : ""

services ||--o{ standards : ""

products ||--o{ movements : ""

branches ||--o{ movements : ""

receipts |o--o{ movements : ""

stages |o--o{ movements : ""


### O.erd_11 — ERD — Memberships and rewards

erDiagram

customers ||--o{ jobs : ""

services ||--o{ plans : ""

plans ||--o{ memberships : ""

customers ||--o{ memberships : ""

vehicles |o--o{ memberships : ""

memberships ||--o{ redemptions : ""

jobs ||--o{ redemptions : ""

customers ||--o{ points : ""


### O.erd_12 — ERD — Billing and checkout

erDiagram

customers ||--o{ jobs : ""

customers ||--o{ memberships : ""

jobs |o--o{ invoices : ""

memberships |o--o{ invoices : ""

authorizations |o--o{ invoices : ""

customers ||--o{ invoices : ""

invoices ||--o{ lines : ""

services |o--o{ lines : ""

invoices ||--o{ credits : ""

lines ||--o{ credits : ""

invoices ||--o{ documents : ""

jobs ||--o{ authorizations : ""


### O.erd_13 — ERD — Payments and reconciliation

erDiagram

branches ||--o{ bookings : ""

invoices ||--o{ credits : ""

users |o--o{ credits : ""

users ||--o{ credits : ""

invoices |o--o{ payments : ""

bookings |o--o{ payments : ""

shifts |o--o{ payments : ""

payments ||--o{ refunds : ""

credits |o--o{ refunds : ""

users |o--o{ refunds : ""

branches ||--o{ shifts : ""

users ||--o{ shifts : ""


### O.erd_14 — ERD — Fleet accounts

erDiagram

accounts ||--o{ fleet_units : ""

vehicles ||--o{ fleet_units : ""

fleet_units ||--o{ authorizations : ""

jobs ||--o{ authorizations : ""

accounts ||--o{ statements : ""


### O.erd_15 — ERD — Staff scheduling and incentives

erDiagram

users ||--o{ rosters : ""

branches ||--o{ rosters : ""

rosters ||--o{ assignments : ""

stages ||--o{ assignments : ""

assignments ||--o{ time_entries : ""

users |o--o{ time_entries : ""

invoices ||--o{ incentives : ""

users ||--o{ incentives : ""


### O.erd_16 — ERD — Reporting and integrations

erDiagram

users ||--o{ reports : ""

payments |o--o{ events : ""

users ||--o{ audits : ""

branches ||--o{ audits : ""


### O.three_tier — Three-tier architecture with modular monolith backend

flowchart TB

N0["Staff browser"]

N1["FastAPI"]

N2["PostgreSQL"]

N3["Private evidence"]

N4["Outbox worker"]

N5["Adapters"]

N0 --> N1

N1 --> N2

N1 --> N3

N2 --> N4

N4 --> N5


### O.deploy — Docker deployment architecture

flowchart TB

N0["TLS gateway"]

N1["Web"]

N2["API"]

N3["Private data"]

N4["Backup"]

N5["Worker"]

N0 --> N1

N1 --> N2

N2 --> N3

N3 --> N4

N5 --> N3


### O.auth — Authentication and token sequence

flowchart TB

N0["Staff identity"]

N1["Verify MFA"]

N2["Session token"]

N3["Branch and role"]

N4["Action decision"]

N0 --> N1

N1 --> N2

N2 --> N3

N3 --> N4


### O.posting — Posting

flowchart TB

N0["Approved invoice"]

N1["Lock outstanding"]

N2["Confirmed funds"]

N3["Allocate once"]

N4["Clear account"]

N5["Unknown outcome"]

N6["Reconcile payment"]

N0 --> N1

N1 --> N2

N2 --> N3

N3 --> N4

N1 --> N5

N5 --> N6


### O.nav — Application navigation map (top-level sidebar groups)

flowchart LR

APP["CWDS"]

APP --> N0["Branch administration > Branches"]

APP --> N1["Branch administration > Users"]

APP --> N2["Branch administration > Grants"]

APP --> N3["Branch administration > Terminals"]

APP --> N4["Customers and vehicles > Customers"]

APP --> N5["Customers and vehicles > Vehicles"]

APP --> N6["Customers and vehicles > Custodians"]

APP --> N7["Customers and vehicles > Consents"]

APP --> N8["Services and pricing > Services"]

APP --> N9["Services and pricing > Packages"]

APP --> N10["Services and pricing > Rates"]

APP --> N11["Services and pricing > Promotions"]

APP --> N12["Bays and equipment > Bays"]

APP --> N13["Bays and equipment > Allocations"]

APP --> N14["Bays and equipment > Equipment"]

APP --> N15["Bays and equipment > Outages"]

APP --> N16["Bookings and walk-in queue > Bookings"]

APP --> N17["Bookings and walk-in queue > Tickets"]

APP --> N18["Bookings and walk-in queue > Waitlist"]

APP --> N19["Bookings and walk-in queue > Reminders"]

APP --> N20["Intake and key custody > Inspections"]

APP --> N21["Intake and key custody > Photos"]

APP --> N22["Intake and key custody > Key events"]

APP --> N23["Intake and key custody > Estimates"]

APP --> N24["Wash and detailing operations > Jobs"]

APP --> N25["Wash and detailing operations > Stages"]

APP --> N26["Wash and detailing operations > Changes"]

APP --> N27["Wash and detailing operations > Stage events"]

APP --> N28["Quality and collection > Checks"]

APP --> N29["Quality and collection > Reworks"]

APP --> N30["Quality and collection > Handovers"]

APP --> N31["Quality and collection > Incidents"]

APP --> N32["Consumables and purchasing > Products"]

APP --> N33["Consumables and purchasing > Receipts"]

APP --> N34["Consumables and purchasing > Standards"]

APP --> N35["Consumables and purchasing > Movements"]

APP --> N36["Memberships and rewards > Plans"]

APP --> N37["Memberships and rewards > Memberships"]

APP --> N38["Memberships and rewards > Redemptions"]

APP --> N39["Memberships and rewards > Points"]

APP --> N40["Billing and checkout > Invoices"]

APP --> N41["Billing and checkout > Lines"]

APP --> N42["Billing and checkout > Credits"]

APP --> N43["Billing and checkout > Documents"]

APP --> N44["Payments and reconciliation > Payments"]

APP --> N45["Payments and reconciliation > Refunds"]

APP --> N46["Payments and reconciliation > Shifts"]

APP --> N47["Payments and reconciliation > Journals"]

APP --> N48["Fleet accounts > Accounts"]

APP --> N49["Fleet accounts > Fleet units"]

APP --> N50["Fleet accounts > Authorizations"]

APP --> N51["Fleet accounts > Statements"]

APP --> N52["Staff scheduling and incentives > Rosters"]

APP --> N53["Staff scheduling and incentives > Assignments"]

APP --> N54["Staff scheduling and incentives > Time entries"]

APP --> N55["Staff scheduling and incentives > Incentives"]

APP --> N56["Reporting and integrations > Reports"]

APP --> N57["Reporting and integrations > Messages"]

APP --> N58["Reporting and integrations > Events"]

APP --> N59["Reporting and integrations > Audits"]

APP --> N61["Bookings and walk-in queue > Arrival desk"]

APP --> N62["Intake and key custody > Condition review"]

APP --> N63["Wash and detailing operations > Live production board"]

APP --> N64["Quality and collection > Collection desk"]

APP --> N65["Billing and checkout > Checkout"]

APP --> N66["Reporting and integrations > Branch performance"]


### O.booking_state — Bookings lifecycle

stateDiagram-v2

held --> confirmed

confirmed --> arrived

confirmed --> cancelled

held --> expired

confirmed --> missed


### O.job_state — Jobs lifecycle

stateDiagram-v2

open --> active

active --> checking

checking --> ready

ready --> collected

checking --> rework

rework --> checking

open --> cancelled

active --> cancelled


### O.payment_state — Payments lifecycle

stateDiagram-v2

draft --> submitted

submitted --> verified

verified --> applied

submitted --> uncertain

uncertain --> verified

submitted --> failed

uncertain --> failed
