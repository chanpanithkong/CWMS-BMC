# Traceability — CWDS SRS

Status: `todo` → `api` (backend + tests) → `ui` (page) → `done` (acceptance test passes).
Update this file as each requirement is implemented. `O` (optional) requirements may be `deferred`.

| Req ID | Prio | Module | Title | API | UI | AC / Tests | Status | Notes |
|---|---|---|---|---|---|---|---|---|
| FR-001 | M | M01 | Keep branch codes unique per operator | API-IAM-005 | UI-IAM-01 | AC-001 AT-001 ; TS-001 | todo | |
| FR-002 | M | M01 | Preserve historical receipt details after closure | API-IAM-006 | UI-IAM-01 | AC-002 AT-002 | todo | |
| FR-003 | M | M01 | End active access when a staff account is disabled | API-IAM-012 | UI-IAM-02 | AC-003 AT-003 ; TS-002 | todo | |
| FR-004 | M | M01 | Require a second factor for privileged staff | API-IAM-013 | UI-IAM-02 | AC-004 AT-004 | todo | |
| FR-005 | M | M01 | Restrict assignments by branch and effective date | API-IAM-019 | UI-IAM-03 | AC-005 AT-005 ; TS-003, TS-086 | todo | |
| FR-006 | M | M01 | Expire relief access at its recorded end | API-IAM-020 | UI-IAM-03 | AC-006 AT-006 | todo | |
| FR-007 | M | M01 | Bind a reception terminal to one branch | API-IAM-026 | UI-IAM-04 | AC-007 AT-007 ; TS-004 | todo | |
| FR-008 | M | M01 | Revoke retired devices before accepting another job | API-IAM-027 | UI-IAM-04 | AC-008 AT-008 | todo | |
| FR-009 | M | M02 | Support a walk-in without a phone number | API-CRM-004 | UI-CRM-01 | AC-009 AT-009 ; TS-005 | todo | |
| FR-010 | M | M02 | Require review before merging similar profiles | API-CRM-003 | UI-CRM-01 | AC-010 AT-010 | todo | |
| FR-011 | M | M02 | Match normalized plates within the issuing region | API-CRM-009 | UI-CRM-02 | AC-011 AT-011 ; TS-006, TS-066 | todo | |
| FR-012 | M | M02 | Allow temporary identification with visible distinguishing details | API-CRM-008 | UI-CRM-02 | AC-012 AT-012 | todo | |
| FR-013 | M | M02 | Separate registered contact from authorized collector | API-CRM-015 | UI-CRM-03 | AC-013 AT-013 ; TS-007, TS-081 | todo | |
| FR-014 | M | M02 | Recheck authority at collection | API-CRM-016 | UI-CRM-03 | AC-014 AT-014 | todo | |
| FR-015 | M | M02 | Separate service photography from promotional use | API-CRM-021 | UI-CRM-04 | AC-015 AT-015 ; TS-008, TS-067 | todo | |
| FR-016 | M | M02 | Honor withdrawal before queued marketing dispatch | API-CRM-020 | UI-CRM-04 | AC-016 AT-016 | todo | |
| FR-017 | M | M03 | Version each service with duration and required bay type | API-CAT-005 | UI-CAT-01 | AC-017 AT-017 ; TS-009 | todo | |
| FR-018 | M | M03 | Prevent new bookings of retired services | API-CAT-006 | UI-CAT-01 | AC-018 AT-018 | todo | |
| FR-019 | M | M03 | Store ordered component stages for each package revision | API-CAT-012 | UI-CAT-02 | AC-019 AT-019 ; TS-010 | todo | |
| FR-020 | M | M03 | Prevent charging included components twice | API-CAT-013 | UI-CAT-02 | AC-020 AT-020 | todo | |
| FR-021 | M | M03 | Resolve exactly one effective rate for vehicle class and branch | API-CAT-019 | UI-CAT-03 | AC-021 AT-021 ; TS-011 | todo | |
| FR-022 | M | M03 | Reject overlapping rates for one price key | API-CAT-020 | UI-CAT-03 | AC-022 AT-022 | todo | |
| FR-023 | M | M03 | Restrict discounts to eligible approved lines | API-CAT-026 | UI-CAT-04 | AC-023 AT-023 ; TS-012 | todo | |
| FR-024 | M | M03 | Block incompatible simultaneous offers | API-CAT-027 | UI-CAT-04 | AC-024 AT-024 | todo | |
| FR-025 | M | M04 | Match bay capability and size to the vehicle and stage | API-BAY-005 | UI-BAY-01 | AC-025 AT-025 ; TS-013, TS-062, TS-073 | todo | |
| FR-026 | M | M04 | Flag affected reservations before blocking a bay | API-BAY-006 | UI-BAY-01 | AC-026 AT-026 | todo | |
| FR-027 | M | M04 | Reject competing active allocations over the same blocked interval | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-027 AT-027 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 | todo | |
| FR-028 | M | M04 | Release expired holds before offering capacity | API-BAY-013 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-028 AT-028 | todo | |
| FR-029 | M | M04 | Reserve scarce equipment for required stage intervals | API-BAY-019 | UI-BAY-03 | AC-029 AT-029 ; TS-015 | todo | |
| FR-030 | M | M04 | Remove unavailable equipment from recommendations | API-BAY-020 | UI-BAY-03 | AC-030 AT-030 | todo | |
| FR-031 | M | M04 | Record planned and unexpected downtime against one resource | API-BAY-025 | UI-BAY-04 | AC-031 AT-031 ; TS-016, TS-071, TS-073 | todo | |
| FR-032 | M | M04 | Require a named clearance before return to service | API-BAY-024 | UI-BAY-04 | AC-032 AT-032 | todo | |
| FR-033 | M | M04 | Calculate occupied time and cleanup as separate half-open intervals | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-033 AT-033 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 | todo | |
| FR-034 | M | M05 | Confirm an appointment only after all required intervals are secured | API-BKG-005 | UI-BKG-01, UI-BKG-05 | AC-034 AT-034 ; TS-017, TS-061, TS-063, TS-064, TS-065 | todo | |
| FR-035 | M | M05 | Use the quoted schedule when confirming a live hold | API-BKG-006 | UI-BKG-01, UI-BKG-05 | AC-035 AT-035 | todo | |
| FR-036 | M | M05 | Create one active queue ticket per arrival | API-BKG-013 | UI-BKG-02, UI-BKG-05 | AC-036 AT-036 ; TS-018, TS-064 | todo | |
| FR-037 | M | M05 | Show an anonymous public queue token | API-BKG-012 | UI-BKG-02, UI-BKG-05 | AC-037 AT-037 | todo | |
| FR-038 | M | M05 | Offer a released interval to compatible waiting requests | API-BKG-019 | UI-BKG-03 | AC-038 AT-038 ; TS-019 | todo | |
| FR-039 | M | M05 | Revalidate capacity before accepting an offer | API-BKG-020 | UI-BKG-03 | AC-039 AT-039 | todo | |
| FR-040 | M | M05 | Send a reminder only for the latest confirmed schedule | API-BKG-026 | UI-BKG-04 | AC-040 AT-040 ; TS-020 | todo | |
| FR-041 | M | M05 | Suppress cancelled appointment reminders | API-BKG-027 | UI-BKG-04 | AC-041 AT-041 | todo | |
| FR-042 | M | M05 | Apply the stored cancellation policy to missed visits and route unclear deposits for review | API-BKG-007 | UI-BKG-01, UI-BKG-05 | AC-042 AT-042 | todo | |
| FR-043 | M | M06 | Record visible condition by vehicle zone before work | API-INT-004 | UI-INT-01, UI-INT-05 | AC-043 AT-043 ; TS-021, TS-066, TS-067, TS-068 | todo | |
| FR-044 | M | M06 | Capture acknowledgment or a documented exception | API-INT-003 | UI-INT-01, UI-INT-05 | AC-044 AT-044 | todo | |
| FR-045 | M | M06 | Bind every image to its visit and permitted purpose | API-INT-009 | UI-INT-02, UI-INT-05 | AC-045 AT-045 ; TS-022, TS-067, TS-084, TS-086 | todo | |
| FR-046 | M | M06 | Remove restricted evidence from ordinary staff view | API-INT-008 | UI-INT-02, UI-INT-05 | AC-046 AT-046 | todo | |
| FR-047 | M | M06 | Assign a unique active key tag at check-in | API-INT-014 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-047 AT-047 ; TS-023, TS-068 | todo | |
| FR-048 | M | M06 | Record each transfer of custody in sequence | API-INT-013 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-048 AT-048 | todo | |
| FR-049 | M | M06 | Show itemized scope and total before work begins | API-INT-019 | UI-INT-04, UI-INT-05 | AC-049 AT-049 ; TS-024, TS-070 | todo | |
| FR-050 | M | M06 | Freeze the accepted revision and customer evidence | API-INT-020 | UI-INT-04, UI-INT-05 | AC-050 AT-050 | todo | |
| FR-051 | M | M06 | Require customer evidence tied to the precise offer version and collection promise | API-INT-020 | UI-INT-04, UI-INT-05 | AC-051 AT-051 | todo | |
| FR-052 | M | M07 | Open one active work order per authorized intake | API-JOB-006 | UI-JOB-01, UI-JOB-05 | AC-052 AT-052 ; TS-025 | todo | |
| FR-053 | M | M07 | Start only with accepted scope and custody evidence | API-JOB-003 | UI-JOB-01, UI-JOB-05 | AC-053 AT-053 | todo | |
| FR-054 | M | M07 | Enforce stage dependencies and recorded waiting periods | API-JOB-012 | UI-JOB-02, UI-JOB-05 | AC-054 AT-054 ; TS-026, TS-075 | todo | |
| FR-055 | M | M07 | Require completed checklist evidence before stage completion | API-JOB-013 | UI-JOB-02, UI-JOB-05 | AC-055 AT-055 | todo | |
| FR-056 | M | M07 | Obtain authorization for additional work and revised collection time | API-JOB-021 | UI-JOB-03 | AC-056 AT-056 ; TS-027, TS-069, TS-070 | todo | |
| FR-057 | M | M07 | Retain the original scope after refusal | API-JOB-022 | UI-JOB-03 | AC-057 AT-057 | todo | |
| FR-058 | M | M07 | Record pauses and resumptions without deleting prior events | API-JOB-028 | UI-JOB-04 | AC-058 AT-058 ; TS-028, TS-072 | todo | |
| FR-059 | M | M07 | Retain the occupied bay during a pause unless explicitly released | API-JOB-027 | UI-JOB-04 | AC-059 AT-059 | todo | |
| FR-060 | M | M07 | Retain completed tasks and material evidence on early cancellation | API-JOB-005 | UI-JOB-01, UI-JOB-05 | AC-060 AT-060 | todo | |
| FR-061 | M | M08 | Apply a service-specific checklist to completed work | API-QAC-004 | UI-QAC-01, UI-QAC-05 | AC-061 AT-061 ; TS-029, TS-074 | todo | |
| FR-062 | M | M08 | Require independent final review for configured premium packages | API-QAC-003 | UI-QAC-01, UI-QAC-05 | AC-062 AT-062 | todo | |
| FR-063 | M | M08 | Link failed checks to corrective work without new customer charges | API-QAC-009 | UI-QAC-02 | AC-063 AT-063 ; TS-030, TS-074 | todo | |
| FR-064 | M | M08 | Require a passing recheck before closure | API-QAC-008 | UI-QAC-02 | AC-064 AT-064 | todo | |
| FR-065 | M | M08 | Verify collection authority, quality and payment clearance together | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-065 AT-065 ; TS-031, TS-074, TS-081 | todo | |
| FR-066 | M | M08 | Complete collection and key return once | API-QAC-016 | UI-QAC-03, UI-QAC-05 | AC-066 AT-066 | todo | |
| FR-067 | M | M08 | Compare disputed condition with time-stamped intake evidence | API-QAC-021 | UI-QAC-04 | AC-067 AT-067 ; TS-032, TS-084 | todo | |
| FR-068 | M | M08 | Preserve evidence while an incident is under review | API-QAC-020 | UI-QAC-04 | AC-068 AT-068 | todo | |
| FR-069 | M | M08 | Allow deferred clearance only within valid fleet authority or an independently approved financial exception | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-069 AT-069 ; TS-031, TS-074, TS-081 | todo | |
| FR-070 | M | M09 | Convert purchases to one inventory base unit | API-INV-005 | UI-INV-01 | AC-070 AT-070 ; TS-033 | todo | |
| FR-071 | M | M09 | Flag availability at or below reorder level | API-INV-006 | UI-INV-01 | AC-071 AT-071 | todo | |
| FR-072 | M | M09 | Reject duplicate supplier deliveries for the same product line | API-INV-012 | UI-INV-02 | AC-072 AT-072 ; TS-034 | todo | |
| FR-073 | M | M09 | Reverse only supported unconsumed quantities | API-INV-013 | UI-INV-02 | AC-073 AT-073 | todo | |
| FR-074 | M | M09 | Version expected material usage by service and class | API-INV-019 | UI-INV-03 | AC-074 AT-074 ; TS-035 | todo | |
| FR-075 | M | M09 | Keep estimates separate from actual consumption | API-INV-020 | UI-INV-03 | AC-075 AT-075 | todo | |
| FR-076 | M | M09 | Post actual material use once against the stage | API-INV-025 | UI-INV-04 | AC-076 AT-076 ; TS-036, TS-075 | todo | |
| FR-077 | M | M09 | Include rework materials in actual costs | API-INV-024 | UI-INV-04 | AC-077 AT-077 | todo | |
| FR-078 | M | M09 | Report actual material variance against the captured service standard | API-INV-025 | UI-INV-04 | AC-078 AT-078 ; TS-036, TS-075 | todo | |
| FR-079 | M | M10 | Bind prepaid plans to a versioned benefit and validity period | API-MEM-005 | UI-MEM-01 | AC-079 AT-079 ; TS-037 | todo | |
| FR-080 | M | M10 | Keep existing contracts on their sold terms | API-MEM-006 | UI-MEM-01 | AC-080 AT-080 | todo | |
| FR-081 | M | M10 | Verify settled purchase before activating prepaid benefits | API-MEM-012 | UI-MEM-02 | AC-081 AT-081 ; TS-038, TS-076 | todo | |
| FR-082 | M | M10 | Check vehicle restrictions at redemption | API-MEM-013 | UI-MEM-02 | AC-082 AT-082 | todo | |
| FR-083 | M | M10 | Lock the remaining balance when reserving a wash | API-MEM-019 | UI-MEM-03 | AC-083 AT-083 ; TS-039, TS-076 | todo | |
| FR-084 | M | M10 | Commit only once at authorized completion | API-MEM-020 | UI-MEM-03 | AC-084 AT-084 | todo | |
| FR-085 | M | M10 | Award points only on eligible settled spend | API-MEM-026 | UI-MEM-04 | AC-085 AT-085 ; TS-040 | todo | |
| FR-086 | M | M10 | Reverse only points affected by a credit | API-MEM-025 | UI-MEM-04 | AC-086 AT-086 | todo | |
| FR-087 | M | M10 | Restore a reserved benefit when an unused appointment is cancelled | API-MEM-021 | UI-MEM-03 | AC-087 AT-087 | todo | |
| FR-088 | M | M11 | Compute charges from approved billable lines on the server | API-BIL-005 | UI-BIL-01, UI-BIL-05 | AC-088 AT-088 ; TS-041, TS-077, TS-079, TS-085 | todo | |
| FR-089 | M | M11 | Block silent edits after issue | API-BIL-006 | UI-BIL-01, UI-BIL-05 | AC-089 AT-089 | todo | |
| FR-090 | M | M11 | Allocate discounts proportionally with deterministic rounding | API-BIL-012 | UI-BIL-02, UI-BIL-05 | AC-090 AT-090 ; TS-042, TS-069 | todo | |
| FR-091 | M | M11 | Ensure line totals match invoice totals | API-BIL-013 | UI-BIL-02, UI-BIL-05 | AC-091 AT-091 | todo | |
| FR-092 | M | M11 | Limit cumulative credits to the original net line | API-BIL-019 | UI-BIL-03 | AC-092 AT-092 ; TS-043, TS-080 | todo | |
| FR-093 | M | M11 | Require independent approval before posting | API-BIL-020 | UI-BIL-03 | AC-093 AT-093 | todo | |
| FR-094 | M | M11 | Archive the issued receipt with original values | API-BIL-025 | UI-BIL-04 | AC-094 AT-094 ; TS-044, TS-085 | todo | |
| FR-095 | M | M11 | Mark each reprint with a copy sequence | API-BIL-024 | UI-BIL-04 | AC-095 AT-095 | todo | |
| FR-096 | M | M12 | Apply a confirmed deposit to one invoice only | API-PAY-005 | UI-PAY-01, UI-BIL-05 | AC-096 AT-096 ; TS-045, TS-065, TS-077, TS-078, TS-079 | todo | |
| FR-097 | M | M12 | Require confirmed settlement for each split payment | API-PAY-006 | UI-PAY-01, UI-BIL-05 | AC-097 AT-097 | todo | |
| FR-098 | M | M12 | Limit payouts to approved refundable funds | API-PAY-013 | UI-PAY-02 | AC-098 AT-098 ; TS-046, TS-080 | todo | |
| FR-099 | M | M12 | Investigate unknown provider outcomes before retry | API-PAY-014 | UI-PAY-02 | AC-099 AT-099 | todo | |
| FR-100 | M | M12 | Calculate expected drawer cash independently of QR funds | API-PAY-020 | UI-PAY-03, UI-GOV-05 | AC-100 AT-100 ; TS-047 | todo | |
| FR-101 | M | M12 | Require explanation for cash discrepancies | API-PAY-019 | UI-PAY-03, UI-GOV-05 | AC-101 AT-101 | todo | |
| FR-102 | M | M12 | Balance each accounting export by currency and event | API-PAY-025 | UI-PAY-04 | AC-102 AT-102 ; TS-048 | todo | |
| FR-103 | M | M12 | Use compensating entries for corrections | API-PAY-024 | UI-PAY-04 | AC-103 AT-103 | todo | |
| FR-104 | M | M12 | Preserve original currency and the accepted conversion rate on mixed tender | API-PAY-007 | UI-PAY-01, UI-BIL-05 | AC-104 AT-104 | todo | |
| FR-105 | M | M13 | Check available account credit before accepting deferred payment | API-FLT-005 | UI-FLT-01 | AC-105 AT-105 ; TS-049, TS-082 | todo | |
| FR-106 | M | M13 | Stop new credit on suspended accounts | API-FLT-006 | UI-FLT-01 | AC-106 AT-106 | todo | |
| FR-107 | M | M13 | Check vehicle enrollment against service date | API-FLT-012 | UI-FLT-02 | AC-107 AT-107 ; TS-050 | todo | |
| FR-108 | M | M13 | Preserve historic cost centres | API-FLT-013 | UI-FLT-02 | AC-108 AT-108 | todo | |
| FR-109 | M | M13 | Require valid fleet approval for the exact job scope | API-FLT-019 | UI-FLT-03 | AC-109 AT-109 ; TS-051, TS-082 | todo | |
| FR-110 | M | M13 | Revalidate increases against the approved ceiling | API-FLT-020 | UI-FLT-03 | AC-110 AT-110 | todo | |
| FR-111 | M | M13 | Group eligible fleet invoices once per billing cycle | API-FLT-026 | UI-FLT-04, UI-GOV-05 | AC-111 AT-111 ; TS-052 | todo | |
| FR-112 | M | M13 | Allocate partial receipts by original invoice | API-FLT-027 | UI-FLT-04, UI-GOV-05 | AC-112 AT-112 | todo | |
| FR-113 | M | M14 | Check assigned staff skills and duty intervals | API-HR-005 | UI-HR-01 | AC-113 AT-113 ; TS-053 | todo | |
| FR-114 | M | M14 | Prevent overlapping cross-branch duty | API-HR-006 | UI-HR-01 | AC-114 AT-114 | todo | |
| FR-115 | M | M14 | Prevent overlapping exclusive assignments | API-HR-012 | UI-HR-02, UI-JOB-05 | AC-115 AT-115 ; TS-054, TS-083 | todo | |
| FR-116 | M | M14 | Validate team contribution shares | API-HR-013 | UI-HR-02, UI-JOB-05 | AC-116 AT-116 | todo | |
| FR-117 | M | M14 | Measure actual labor separately from elapsed bay time | API-HR-019 | UI-HR-03 | AC-117 AT-117 ; TS-055, TS-072 | todo | |
| FR-118 | M | M14 | Route manual time changes for approval | API-HR-020 | UI-HR-03 | AC-118 AT-118 | todo | |
| FR-119 | M | M14 | Calculate incentives on eligible settled service revenue | API-HR-027 | UI-HR-04 | AC-119 AT-119 ; TS-056, TS-083 | todo | |
| FR-120 | M | M14 | Adjust incentives after refunds | API-HR-028 | UI-HR-04 | AC-120 AT-120 | todo | |
| FR-121 | M | M15 | Limit operational reports to assigned branches | API-GOV-004 | UI-GOV-01, UI-GOV-05 | AC-121 AT-121 ; TS-057 | todo | |
| FR-122 | M | M15 | Recheck export permission on download | API-GOV-003 | UI-GOV-01, UI-GOV-05 | AC-122 AT-122 | todo | |
| FR-123 | M | M15 | Deduplicate status messages by job and revision | API-GOV-010 | UI-GOV-02 | AC-123 AT-123 ; TS-058 | todo | |
| FR-124 | M | M15 | Retain failures for controlled retry | API-GOV-011 | UI-GOV-02 | AC-124 AT-124 | todo | |
| FR-125 | M | M15 | Authenticate incoming provider events before updating tender | API-GOV-016 | UI-GOV-03 | AC-125 AT-125 ; TS-059, TS-078, TS-080 | todo | |
| FR-126 | M | M15 | Reject conflicting duplicate callbacks | API-GOV-015 | UI-GOV-03 | AC-126 AT-126 | todo | |
| FR-127 | M | M15 | Record sensitive staff actions with actor and branch | API-GOV-020 | UI-GOV-04 | AC-127 AT-127 ; TS-060 | todo | |
| FR-128 | M | M15 | Limit exported evidence to approved fields | API-GOV-019 | UI-GOV-04 | AC-128 AT-128 | todo | |
