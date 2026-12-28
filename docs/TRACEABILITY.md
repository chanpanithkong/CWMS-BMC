# Traceability â€” CWDS SRS

Status: `todo` â†’ `api` (backend + tests) â†’ `ui` (page) â†’ `done` (acceptance test passes).
Update this file as each requirement is implemented. `O` (optional) requirements may be `deferred`.

| Req ID | Prio | Module | Title | API | UI | AC / Tests | Status | Notes |
|---|---|---|---|---|---|---|---|---|
| FR-001 | M | M01 | Keep branch codes unique per operator | API-IAM-005 | UI-IAM-01 | AC-001 AT-001 ; TS-001 ; `test_ac_access.py::test_ac001_branch_codes_are_unique` | done |  |
| FR-002 | M | M01 | Preserve historical receipt details after closure | API-IAM-006 | UI-IAM-01 | AC-002 AT-002 ; `test_ac_access.py::test_ac002_history_stays_readable_after_closure`, `test_ac_access.py::test_ac002_no_new_work_in_a_closed_branch` | done |  |
| FR-003 | M | M01 | End active access when a staff account is disabled | API-IAM-012 | UI-IAM-02 | AC-003 AT-003 ; TS-002 ; `test_ac_access.py::test_ac003_disabled_account_ends_at_once`, `test_ac_access.py::test_ac003_next_request_after_suspension_fails` | done |  |
| FR-004 | M | M01 | Require a second factor for privileged staff | API-IAM-013 | UI-IAM-02 | AC-004 AT-004 ; `test_ac_access.py::test_ac004_password_alone_cannot_change_permissions`, `test_ac_access.py::test_ac004_second_factor_can_be_switched_on` | done |  |
| FR-005 | M | M01 | Restrict assignments by branch and effective date | API-IAM-019 | UI-IAM-03 | AC-005 AT-005 ; TS-003, TS-086 ; `test_ac_access.py::test_ac005_cashier_cannot_open_the_drawer_of_another_branch` | done |  |
| FR-006 | M | M01 | Expire relief access at its recorded end | API-IAM-020 | UI-IAM-03 | AC-006 AT-006 ; `test_ac_access.py::test_ac006_relief_access_ends` | done |  |
| FR-007 | M | M01 | Bind a reception terminal to one branch | API-IAM-026 | UI-IAM-04 | AC-007 AT-007 ; TS-004 ; `test_ac_access.py::test_ac007_and_ac008_terminal_is_bound_and_can_be_revoked` | done |  |
| FR-008 | M | M01 | Revoke retired devices before accepting another job | API-IAM-027 | UI-IAM-04 | AC-008 AT-008 ; `test_ac_access.py::test_ac007_and_ac008_terminal_is_bound_and_can_be_revoked` | done |  |
| FR-009 | M | M02 | Support a walk-in without a phone number | API-CRM-004 | UI-CRM-01 | AC-009 AT-009 ; TS-005 ; `test_ac_access.py::test_ac009_walk_in_without_phone` | done |  |
| FR-010 | M | M02 | Require review before merging similar profiles | API-CRM-003 | UI-CRM-01 | AC-010 AT-010 ; `test_ac_access.py::test_ac010_shared_number_keeps_two_customers` | done |  |
| FR-011 | M | M02 | Match normalized plates within the issuing region | API-CRM-009 | UI-CRM-02 | AC-011 AT-011 ; TS-006, TS-066 ; `test_ac_access.py::test_ac011_plates_are_unique_within_a_region` | done |  |
| FR-012 | M | M02 | Allow temporary identification with visible distinguishing details | API-CRM-008 | UI-CRM-02 | AC-012 AT-012 ; `test_ac_access.py::test_ac012_vehicle_without_plate` | done |  |
| FR-013 | M | M02 | Separate registered contact from authorized collector | API-CRM-015 | UI-CRM-03 | AC-013 AT-013 ; TS-007, TS-081 ; `test_ac_access.py::test_ac013_and_ac014_contact_and_collector` | done |  |
| FR-014 | M | M02 | Recheck authority at collection | API-CRM-016 | UI-CRM-03 | AC-014 AT-014 ; `test_ac_access.py::test_ac013_and_ac014_contact_and_collector` | done |  |
| FR-015 | M | M02 | Separate service photography from promotional use | API-CRM-021 | UI-CRM-04 | AC-015 AT-015 ; TS-008, TS-067 ; `test_ac_access.py::test_ac015_photo_consent_is_not_a_consent_for_offers` | done |  |
| FR-016 | M | M02 | Honor withdrawal before queued marketing dispatch | API-CRM-020 | UI-CRM-04 | AC-016 AT-016 ; `test_ac_access.py::test_ac016_withdrawal_stops_queued_offers` | done |  |
| FR-017 | M | M03 | Version each service with duration and required bay type | API-CAT-005 | UI-CAT-01 | AC-017 AT-017 ; TS-009 ; `test_ac_planning.py::test_ac017_new_duration_leaves_bookings_alone` | done |  |
| FR-018 | M | M03 | Prevent new bookings of retired services | API-CAT-006 | UI-CAT-01 | AC-018 AT-018 ; `test_ac_planning.py::test_ac018_retired_service_takes_no_new_bookings` | done |  |
| FR-019 | M | M03 | Store ordered component stages for each package revision | API-CAT-012 | UI-CAT-02 | AC-019 AT-019 ; TS-010 ; `test_ac_planning.py::test_ac019_and_ac020_package_stages_and_no_double_charge` | done |  |
| FR-020 | M | M03 | Prevent charging included components twice | API-CAT-013 | UI-CAT-02 | AC-020 AT-020 ; `test_ac_planning.py::test_ac019_and_ac020_package_stages_and_no_double_charge` | done |  |
| FR-021 | M | M03 | Resolve exactly one effective rate for vehicle class and branch | API-CAT-019 | UI-CAT-03 | AC-021 AT-021 ; TS-011 ; `test_ac_planning.py::test_ac021_exactly_one_price` | done |  |
| FR-022 | M | M03 | Reject overlapping rates for one price key | API-CAT-020 | UI-CAT-03 | AC-022 AT-022 ; `test_ac_planning.py::test_ac022_overlapping_prices` | done |  |
| FR-023 | M | M03 | Restrict discounts to eligible approved lines | API-CAT-026 | UI-CAT-04 | AC-023 AT-023 ; TS-012 ; `test_ac_planning.py::test_ac023_discount_only_on_eligible_lines` | done |  |
| FR-024 | M | M03 | Block incompatible simultaneous offers | API-CAT-027 | UI-CAT-04 | AC-024 AT-024 ; `test_ac_planning.py::test_ac024_offers_that_do_not_fit_together` | done |  |
| FR-025 | M | M04 | Match bay capability and size to the vehicle and stage | API-BAY-005 | UI-BAY-01 | AC-025 AT-025 ; TS-013, TS-062, TS-073 ; `test_ac_planning.py::test_ac025_bay_has_to_fit` | done |  |
| FR-026 | M | M04 | Flag affected reservations before blocking a bay | API-BAY-006 | UI-BAY-01 | AC-026 AT-026 ; `test_ac_planning.py::test_ac026_blocking_a_bay_shows_who_is_affected` | done |  |
| FR-027 | M | M04 | Reject competing active allocations over the same blocked interval | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-027 AT-027 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 ; `test_ac_planning.py::test_ac027_cleaning_blocks_the_bay` | done |  |
| FR-028 | M | M04 | Release expired holds before offering capacity | API-BAY-013 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-028 AT-028 ; `test_ac_planning.py::test_ac028_and_ac035_expired_hold` | done |  |
| FR-029 | M | M04 | Reserve scarce equipment for required stage intervals | API-BAY-019 | UI-BAY-03 | AC-029 AT-029 ; TS-015 ; `test_ac_planning.py::test_ac029_and_ac030_equipment` | done |  |
| FR-030 | M | M04 | Remove unavailable equipment from recommendations | API-BAY-020 | UI-BAY-03 | AC-030 AT-030 ; `test_ac_planning.py::test_ac029_and_ac030_equipment` | done |  |
| FR-031 | M | M04 | Record planned and unexpected downtime against one resource | API-BAY-025 | UI-BAY-04 | AC-031 AT-031 ; TS-016, TS-071, TS-073 ; `test_ac_planning.py::test_ac031_and_ac032_outage` | done |  |
| FR-032 | M | M04 | Require a named clearance before return to service | API-BAY-024 | UI-BAY-04 | AC-032 AT-032 ; `test_ac_planning.py::test_ac031_and_ac032_outage` | done |  |
| FR-033 | M | M04 | Calculate occupied time and cleanup as separate half-open intervals | API-BAY-012 | UI-BAY-02, UI-BKG-05, UI-JOB-05 | AC-033 AT-033 ; TS-014, TS-061, TS-062, TS-063, TS-071, TS-073 ; `test_ac_planning.py::test_ac033_work_and_cleaning_are_counted_apart` | done |  |
| FR-034 | M | M05 | Confirm an appointment only after all required intervals are secured | API-BKG-005 | UI-BKG-01, UI-BKG-05 | AC-034 AT-034 ; TS-017, TS-061, TS-063, TS-064, TS-065 ; `test_ac_planning.py::test_ac034_all_stages_or_none` | done |  |
| FR-035 | M | M05 | Use the quoted schedule when confirming a live hold | API-BKG-006 | UI-BKG-01, UI-BKG-05 | AC-035 AT-035 ; `test_ac_planning.py::test_ac028_and_ac035_expired_hold` | done |  |
| FR-036 | M | M05 | Create one active queue ticket per arrival | API-BKG-013 | UI-BKG-02, UI-BKG-05 | AC-036 AT-036 ; TS-018, TS-064 ; `test_ac_planning.py::test_ac036_and_ac037_ticket` | done |  |
| FR-037 | M | M05 | Show an anonymous public queue token | API-BKG-012 | UI-BKG-02, UI-BKG-05 | AC-037 AT-037 ; `test_ac_planning.py::test_ac036_and_ac037_ticket` | done |  |
| FR-038 | M | M05 | Offer a released interval to compatible waiting requests | API-BKG-019 | UI-BKG-03 | AC-038 AT-038 ; TS-019 ; `test_ac_planning.py::test_ac038_offer_only_what_fits_all_stages` | done |  |
| FR-039 | M | M05 | Revalidate capacity before accepting an offer | API-BKG-020 | UI-BKG-03 | AC-039 AT-039 ; `test_ac_planning.py::test_ac039_old_offer_takes_nothing_away` | done |  |
| FR-040 | M | M05 | Send a reminder only for the latest confirmed schedule | API-BKG-026 | UI-BKG-04 | AC-040 AT-040 ; TS-020 ; `test_ac_planning.py::test_ac040_reminder_follows_the_latest_time` | done |  |
| FR-041 | M | M05 | Suppress cancelled appointment reminders | API-BKG-027 | UI-BKG-04 | AC-041 AT-041 ; `test_ac_planning.py::test_ac041_no_reminder_for_a_cancelled_booking` | done |  |
| FR-042 | M | M05 | Apply the stored cancellation policy to missed visits and route unclear deposits for review | API-BKG-007 | UI-BKG-01, UI-BKG-05 | AC-042 AT-042 ; `test_ac_planning.py::test_ac042_deposit_of_a_missed_visit_waits_for_a_decision` | done |  |
| FR-043 | M | M06 | Record visible condition by vehicle zone before work | API-INT-004 | UI-INT-01, UI-INT-05 | AC-043 AT-043 ; TS-021, TS-066, TS-067, TS-068 ; `test_ac_work.py::test_ac043_and_ac067_condition_is_there_at_the_end` | done |  |
| FR-044 | M | M06 | Capture acknowledgment or a documented exception | API-INT-003 | UI-INT-01, UI-INT-05 | AC-044 AT-044 ; `test_ac_work.py::test_ac044_no_start_without_a_signature_or_exception` | done |  |
| FR-045 | M | M06 | Bind every image to its visit and permitted purpose | API-INT-009 | UI-INT-02, UI-INT-05 | AC-045 AT-045 ; TS-022, TS-067, TS-084, TS-086 ; `test_ac_work.py::test_ac045_photo_needs_the_consent_of_this_customer` | done |  |
| FR-046 | M | M06 | Remove restricted evidence from ordinary staff view | API-INT-008 | UI-INT-02, UI-INT-05 | AC-046 AT-046 ; `test_ac_work.py::test_ac046_hidden_photo_stays_hidden` | done |  |
| FR-047 | M | M06 | Assign a unique active key tag at check-in | API-INT-014 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-047 AT-047 ; TS-023, TS-068 ; `test_ac_work.py::test_ac047_one_tag_one_vehicle` | done |  |
| FR-048 | M | M06 | Record each transfer of custody in sequence | API-INT-013 | UI-INT-03, UI-INT-05, UI-QAC-05 | AC-048 AT-048 ; `test_ac_work.py::test_ac048_only_the_holder_can_pass_a_key_on` | done |  |
| FR-049 | M | M06 | Show itemized scope and total before work begins | API-INT-019 | UI-INT-04, UI-INT-05 | AC-049 AT-049 ; TS-024, TS-070 ; `test_ac_work.py::test_ac049_to_ac051_offer_and_acceptance` | done |  |
| FR-050 | M | M06 | Freeze the accepted revision and customer evidence | API-INT-020 | UI-INT-04, UI-INT-05 | AC-050 AT-050 ; `test_ac_work.py::test_ac049_to_ac051_offer_and_acceptance` | done |  |
| FR-051 | M | M06 | Require customer evidence tied to the precise offer version and collection promise | API-INT-020 | UI-INT-04, UI-INT-05 | AC-051 AT-051 ; `test_ac_work.py::test_ac049_to_ac051_offer_and_acceptance` | done |  |
| FR-052 | M | M07 | Open one active work order per authorized intake | API-JOB-006 | UI-JOB-01, UI-JOB-05 | AC-052 AT-052 ; TS-025 ; `test_ac_work.py::test_ac052_one_job_per_intake` | done |  |
| FR-053 | M | M07 | Start only with accepted scope and custody evidence | API-JOB-003 | UI-JOB-01, UI-JOB-05 | AC-053 AT-053 ; `test_ac_work.py::test_ac053_start_needs_scope_and_key` | done |  |
| FR-054 | M | M07 | Enforce stage dependencies and recorded waiting periods | API-JOB-012 | UI-JOB-02, UI-JOB-05 | AC-054 AT-054 ; TS-026, TS-075 ; `test_ac_work.py::test_ac054_order_and_resting_time` | done |  |
| FR-055 | M | M07 | Require completed checklist evidence before stage completion | API-JOB-013 | UI-JOB-02, UI-JOB-05 | AC-055 AT-055 ; `test_ac_work.py::test_ac055_open_point_keeps_the_stage_open` | done |  |
| FR-056 | M | M07 | Obtain authorization for additional work and revised collection time | API-JOB-021 | UI-JOB-03 | AC-056 AT-056 ; TS-027, TS-069, TS-070 ; `test_ac_work.py::test_ac056_extra_work_only_after_a_yes` | done |  |
| FR-057 | M | M07 | Retain the original scope after refusal | API-JOB-022 | UI-JOB-03 | AC-057 AT-057 ; `test_ac_work.py::test_ac057_a_no_changes_nothing` | done |  |
| FR-058 | M | M07 | Record pauses and resumptions without deleting prior events | API-JOB-028 | UI-JOB-04 | AC-058 AT-058 ; TS-028, TS-072 ; `test_ac_work.py::test_ac058_and_ac059_pause` | done |  |
| FR-059 | M | M07 | Retain the occupied bay during a pause unless explicitly released | API-JOB-027 | UI-JOB-04 | AC-059 AT-059 ; `test_ac_work.py::test_ac058_and_ac059_pause` | done |  |
| FR-060 | M | M07 | Retain completed tasks and material evidence on early cancellation | API-JOB-005 | UI-JOB-01, UI-JOB-05 | AC-060 AT-060 ; `test_ac_work.py::test_ac060_early_end_keeps_the_material` | done |  |
| FR-061 | M | M08 | Apply a service-specific checklist to completed work | API-QAC-004 | UI-QAC-01, UI-QAC-05 | AC-061 AT-061 ; TS-029, TS-074 ; `test_ac_work.py::test_ac061_063_064_failed_check_and_correction` | done |  |
| FR-062 | M | M08 | Require independent final review for configured premium packages | API-QAC-003 | UI-QAC-01, UI-QAC-05 | AC-062 AT-062 ; `test_ac_work.py::test_ac062_premium_needs_another_reviewer` | done |  |
| FR-063 | M | M08 | Link failed checks to corrective work without new customer charges | API-QAC-009 | UI-QAC-02 | AC-063 AT-063 ; TS-030, TS-074 ; `test_ac_work.py::test_ac061_063_064_failed_check_and_correction` | done |  |
| FR-064 | M | M08 | Require a passing recheck before closure | API-QAC-008 | UI-QAC-02 | AC-064 AT-064 ; `test_ac_work.py::test_ac061_063_064_failed_check_and_correction` | done |  |
| FR-065 | M | M08 | Verify collection authority, quality and payment clearance together | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-065 AT-065 ; TS-031, TS-074, TS-081 ; `test_ac_work.py::test_ac065_and_ac066_release` | done |  |
| FR-066 | M | M08 | Complete collection and key return once | API-QAC-016 | UI-QAC-03, UI-QAC-05 | AC-066 AT-066 ; `test_ac_work.py::test_ac065_and_ac066_release` | done |  |
| FR-067 | M | M08 | Compare disputed condition with time-stamped intake evidence | API-QAC-021 | UI-QAC-04 | AC-067 AT-067 ; TS-032, TS-084 ; `test_ac_work.py::test_ac043_and_ac067_condition_is_there_at_the_end` | done |  |
| FR-068 | M | M08 | Preserve evidence while an incident is under review | API-QAC-020 | UI-QAC-04 | AC-068 AT-068 ; `test_ac_work.py::test_ac068_cleaning_up_spares_held_evidence` | done |  |
| FR-069 | M | M08 | Allow deferred clearance only within valid fleet authority or an independently approved financial exception | API-QAC-015 | UI-QAC-03, UI-QAC-05 | AC-069 AT-069 ; TS-031, TS-074, TS-081 ; `test_ac_work.py::test_ac065_and_ac066_release` | done (fleet part deferred) | Independently approved exception done; fleet authority comes with M13 (Phase 2) |
| FR-070 | M | M09 | Convert purchases to one inventory base unit | API-INV-005 | UI-INV-01 | AC-070 AT-070 ; TS-033 ; `test_ac_work.py::test_ac070_071_072_units_level_and_duplicates` | done |  |
| FR-071 | M | M09 | Flag availability at or below reorder level | API-INV-006 | UI-INV-01 | AC-071 AT-071 ; `test_ac_work.py::test_ac070_071_072_units_level_and_duplicates` | done |  |
| FR-072 | M | M09 | Reject duplicate supplier deliveries for the same product line | API-INV-012 | UI-INV-02 | AC-072 AT-072 ; TS-034 ; `test_ac_work.py::test_ac070_071_072_units_level_and_duplicates` | done |  |
| FR-073 | M | M09 | Reverse only supported unconsumed quantities | API-INV-013 | UI-INV-02 | AC-073 AT-073 ; `test_ac_work.py::test_ac073_reversal_only_when_unused` | done |  |
| FR-074 | M | M09 | Version expected material usage by service and class | API-INV-019 | UI-INV-03 | AC-074 AT-074 ; TS-035 ; `test_ac_work.py::test_ac074_075_078_standard_and_real_use` | done |  |
| FR-075 | M | M09 | Keep estimates separate from actual consumption | API-INV-020 | UI-INV-03 | AC-075 AT-075 ; `test_ac_work.py::test_ac074_075_078_standard_and_real_use` | done |  |
| FR-076 | M | M09 | Post actual material use once against the stage | API-INV-025 | UI-INV-04 | AC-076 AT-076 ; TS-036, TS-075 ; `test_ac_work.py::test_ac061_063_064_failed_check_and_correction`, `test_ac_work.py::test_ac076_one_operation_books_once` | done |  |
| FR-077 | M | M09 | Include rework materials in actual costs | API-INV-024 | UI-INV-04 | AC-077 AT-077 ; `test_ac_work.py::test_ac061_063_064_failed_check_and_correction` | done |  |
| FR-078 | M | M09 | Report actual material variance against the captured service standard | API-INV-025 | UI-INV-04 | AC-078 AT-078 ; TS-036, TS-075 ; `test_ac_work.py::test_ac074_075_078_standard_and_real_use` | done |  |
| FR-079 | M | M10 | Bind prepaid plans to a versioned benefit and validity period | API-MEM-005 | UI-MEM-01 | AC-079 AT-079 ; TS-037 | deferred | Phase 2 |
| FR-080 | M | M10 | Keep existing contracts on their sold terms | API-MEM-006 | UI-MEM-01 | AC-080 AT-080 | deferred | Phase 2 |
| FR-081 | M | M10 | Verify settled purchase before activating prepaid benefits | API-MEM-012 | UI-MEM-02 | AC-081 AT-081 ; TS-038, TS-076 | deferred | Phase 2 |
| FR-082 | M | M10 | Check vehicle restrictions at redemption | API-MEM-013 | UI-MEM-02 | AC-082 AT-082 | deferred | Phase 2 |
| FR-083 | M | M10 | Lock the remaining balance when reserving a wash | API-MEM-019 | UI-MEM-03 | AC-083 AT-083 ; TS-039, TS-076 | deferred | Phase 2 |
| FR-084 | M | M10 | Commit only once at authorized completion | API-MEM-020 | UI-MEM-03 | AC-084 AT-084 | deferred | Phase 2 |
| FR-085 | M | M10 | Award points only on eligible settled spend | API-MEM-026 | UI-MEM-04 | AC-085 AT-085 ; TS-040 | deferred | Phase 2 |
| FR-086 | M | M10 | Reverse only points affected by a credit | API-MEM-025 | UI-MEM-04 | AC-086 AT-086 | deferred | Phase 2 |
| FR-087 | M | M10 | Restore a reserved benefit when an unused appointment is cancelled | API-MEM-021 | UI-MEM-03 | AC-087 AT-087 | deferred | Phase 2 |
| FR-088 | M | M11 | Compute charges from approved billable lines on the server | API-BIL-005 | UI-BIL-01, UI-BIL-05 | AC-088 AT-088 ; TS-041, TS-077, TS-079, TS-085 ; `test_ac_money.py::test_ac088_090_091_amounts` | done |  |
| FR-089 | M | M11 | Block silent edits after issue | API-BIL-006 | UI-BIL-01, UI-BIL-05 | AC-089 AT-089 ; `test_ac_money.py::test_ac089_092_093_credit_instead_of_edit` | done |  |
| FR-090 | M | M11 | Allocate discounts proportionally with deterministic rounding | API-BIL-012 | UI-BIL-02, UI-BIL-05 | AC-090 AT-090 ; TS-042, TS-069 ; `test_ac_money.py::test_ac088_090_091_amounts` | done |  |
| FR-091 | M | M11 | Ensure line totals match invoice totals | API-BIL-013 | UI-BIL-02, UI-BIL-05 | AC-091 AT-091 ; `test_ac_money.py::test_ac088_090_091_amounts` | done |  |
| FR-092 | M | M11 | Limit cumulative credits to the original net line | API-BIL-019 | UI-BIL-03 | AC-092 AT-092 ; TS-043, TS-080 ; `test_ac_money.py::test_ac089_092_093_credit_instead_of_edit` | done |  |
| FR-093 | M | M11 | Require independent approval before posting | API-BIL-020 | UI-BIL-03 | AC-093 AT-093 ; `test_ac_money.py::test_ac089_092_093_credit_instead_of_edit` | done |  |
| FR-094 | M | M11 | Archive the issued receipt with original values | API-BIL-025 | UI-BIL-04 | AC-094 AT-094 ; TS-044, TS-085 ; `test_ac_money.py::test_ac094_and_ac095_receipt_and_copies` | done |  |
| FR-095 | M | M11 | Mark each reprint with a copy sequence | API-BIL-024 | UI-BIL-04 | AC-095 AT-095 ; `test_ac_money.py::test_ac094_and_ac095_receipt_and_copies` | done |  |
| FR-096 | M | M12 | Apply a confirmed deposit to one invoice only | API-PAY-005 | UI-PAY-01, UI-BIL-05 | AC-096 AT-096 ; TS-045, TS-065, TS-077, TS-078, TS-079 ; `test_ac_money.py::test_ac096_and_ac097_deposit_and_split_payment` | done |  |
| FR-097 | M | M12 | Require confirmed settlement for each split payment | API-PAY-006 | UI-PAY-01, UI-BIL-05 | AC-097 AT-097 ; `test_ac_money.py::test_ac096_and_ac097_deposit_and_split_payment` | done |  |
| FR-098 | M | M12 | Limit payouts to approved refundable funds | API-PAY-013 | UI-PAY-02 | AC-098 AT-098 ; TS-046, TS-080 ; `test_ac_money.py::test_ac098_and_ac099_refund` | done |  |
| FR-099 | M | M12 | Investigate unknown provider outcomes before retry | API-PAY-014 | UI-PAY-02 | AC-099 AT-099 ; `test_ac_money.py::test_ac098_and_ac099_refund` | done |  |
| FR-100 | M | M12 | Calculate expected drawer cash independently of QR funds | API-PAY-020 | UI-PAY-03, UI-GOV-05 | AC-100 AT-100 ; TS-047 ; `test_ac_money.py::test_ac100_and_ac101_drawer` | done |  |
| FR-101 | M | M12 | Require explanation for cash discrepancies | API-PAY-019 | UI-PAY-03, UI-GOV-05 | AC-101 AT-101 ; `test_ac_money.py::test_ac100_and_ac101_drawer` | done |  |
| FR-102 | M | M12 | Balance each accounting export by currency and event | API-PAY-025 | UI-PAY-04 | AC-102 AT-102 ; TS-048 ; `test_ac_money.py::test_ac102_and_ac103_journal` | done |  |
| FR-103 | M | M12 | Use compensating entries for corrections | API-PAY-024 | UI-PAY-04 | AC-103 AT-103 ; `test_ac_money.py::test_ac102_and_ac103_journal` | done |  |
| FR-104 | M | M12 | Preserve original currency and the accepted conversion rate on mixed tender | API-PAY-007 | UI-PAY-01, UI-BIL-05 | AC-104 AT-104 ; `test_ac_money.py::test_ac104_riel` | done |  |
| FR-105 | M | M13 | Check available account credit before accepting deferred payment | API-FLT-005 | UI-FLT-01 | AC-105 AT-105 ; TS-049, TS-082 | deferred | Phase 2 |
| FR-106 | M | M13 | Stop new credit on suspended accounts | API-FLT-006 | UI-FLT-01 | AC-106 AT-106 | deferred | Phase 2 |
| FR-107 | M | M13 | Check vehicle enrollment against service date | API-FLT-012 | UI-FLT-02 | AC-107 AT-107 ; TS-050 | deferred | Phase 2 |
| FR-108 | M | M13 | Preserve historic cost centres | API-FLT-013 | UI-FLT-02 | AC-108 AT-108 | deferred | Phase 2 |
| FR-109 | M | M13 | Require valid fleet approval for the exact job scope | API-FLT-019 | UI-FLT-03 | AC-109 AT-109 ; TS-051, TS-082 | deferred | Phase 2 |
| FR-110 | M | M13 | Revalidate increases against the approved ceiling | API-FLT-020 | UI-FLT-03 | AC-110 AT-110 | deferred | Phase 2 |
| FR-111 | M | M13 | Group eligible fleet invoices once per billing cycle | API-FLT-026 | UI-FLT-04, UI-GOV-05 | AC-111 AT-111 ; TS-052 | deferred | Phase 2 |
| FR-112 | M | M13 | Allocate partial receipts by original invoice | API-FLT-027 | UI-FLT-04, UI-GOV-05 | AC-112 AT-112 | deferred | Phase 2 |
| FR-113 | M | M14 | Check assigned staff skills and duty intervals | API-HR-005 | UI-HR-01 | AC-113 AT-113 ; TS-053 ; `test_ac_money.py::test_ac113_skill` | done |  |
| FR-114 | M | M14 | Prevent overlapping cross-branch duty | API-HR-006 | UI-HR-01 | AC-114 AT-114 ; `test_ac_money.py::test_ac114_no_duty_in_two_branches` | done |  |
| FR-115 | M | M14 | Prevent overlapping exclusive assignments | API-HR-012 | UI-HR-02, UI-JOB-05 | AC-115 AT-115 ; TS-054, TS-083 ; `test_ac_money.py::test_ac115_one_exclusive_task_at_a_time` | done |  |
| FR-116 | M | M14 | Validate team contribution shares | API-HR-013 | UI-HR-02, UI-JOB-05 | AC-116 AT-116 ; `test_ac_money.py::test_ac116_shares` | done |  |
| FR-117 | M | M14 | Measure actual labor separately from elapsed bay time | API-HR-019 | UI-HR-03 | AC-117 AT-117 ; TS-055, TS-072 ; `test_ac_money.py::test_ac117_and_ac118_minutes` | done |  |
| FR-118 | M | M14 | Route manual time changes for approval | API-HR-020 | UI-HR-03 | AC-118 AT-118 ; `test_ac_money.py::test_ac117_and_ac118_minutes` | done |  |
| FR-119 | M | M14 | Calculate incentives on eligible settled service revenue | API-HR-027 | UI-HR-04 | AC-119 AT-119 ; TS-056, TS-083 ; `test_ac_money.py::test_ac119_and_ac120_incentive` | done |  |
| FR-120 | M | M14 | Adjust incentives after refunds | API-HR-028 | UI-HR-04 | AC-120 AT-120 ; `test_ac_money.py::test_ac119_and_ac120_incentive` | done |  |
| FR-121 | M | M15 | Limit operational reports to assigned branches | API-GOV-004 | UI-GOV-01, UI-GOV-05 | AC-121 AT-121 ; TS-057 ; `test_ac_money.py::test_ac121_reports_stay_in_the_branch` | done |  |
| FR-122 | M | M15 | Recheck export permission on download | API-GOV-003 | UI-GOV-01, UI-GOV-05 | AC-122 AT-122 ; `test_ac_money.py::test_ac122_download_is_checked_again` | done |  |
| FR-123 | M | M15 | Deduplicate status messages by job and revision | API-GOV-010 | UI-GOV-02 | AC-123 AT-123 ; TS-058 ; `test_ac_work.py::test_ac123_one_message_per_event` | done |  |
| FR-124 | M | M15 | Retain failures for controlled retry | API-GOV-011 | UI-GOV-02 | AC-124 AT-124 ; `test_ac_money.py::test_ac124_failed_message_changes_nothing_else` | done |  |
| FR-125 | M | M15 | Authenticate incoming provider events before updating tender | API-GOV-016 | UI-GOV-03 | AC-125 AT-125 ; TS-059, TS-078, TS-080 ; `test_ac_money.py::test_ac125_and_ac126_provider_events` | done |  |
| FR-126 | M | M15 | Reject conflicting duplicate callbacks | API-GOV-015 | UI-GOV-03 | AC-126 AT-126 ; `test_ac_money.py::test_ac125_and_ac126_provider_events` | done |  |
| FR-127 | M | M15 | Record sensitive staff actions with actor and branch | API-GOV-020 | UI-GOV-04 | AC-127 AT-127 ; TS-060 ; `test_ac_access.py::test_ac127_and_ac128_audit` | done |  |
| FR-128 | M | M15 | Limit exported evidence to approved fields | API-GOV-019 | UI-GOV-04 | AC-128 AT-128 ; `test_ac_access.py::test_ac127_and_ac128_audit` | done |  |

## Decisions made while building

- One operator per installation: there is no tenant column; branches are the scope (SEC-01).
- M10 Memberships (FR-079 to FR-087) and M13 Fleet accounts (FR-105 to FR-112) are Phase 2 and switched off. The fleet part of FR-069 waits for M13.
- Ledger accounts 190 and 211 are a proposal; the accountant has to confirm them.
- An electronic payment or bank difference is confirmed by a manager or finance person, not by the one who recorded it.
- A change of scope is approved by another staff member than the one who asked for it.
- Cancelled jobs are not billed for part of the work.
- The public queue screen (`/p/queue/<branch>`) shows ticket numbers only.
- Added to the API of the SRS: withdraw a queue ticket, approve the difference of a cash drawer.
- The handover is prepared by itself when the quality check is approved. The collector may be changed when their identity is checked.
