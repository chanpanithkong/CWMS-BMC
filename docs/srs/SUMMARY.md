# SRS extraction summary — ICT_BMC_Car_Wash_and_Detailing_Management_System_SRS_v1.0

- Source: `ICT_BMC_Car_Wash_and_Detailing_Management_System_SRS_v1.0.docx`

## Record counts
- acceptance_criterion: 194
- api_endpoint: 388
- api_summary: 15
- business_rule: 40
- db_columns: 463
- db_table_index: 60
- functional_requirement: 128
- glossary: 9
- module_summary: 15
- navigation: 67
- nfr: 39
- other: 227
- rbac_matrix: 10
- report: 19
- report_logic: 19
- role: 10
- security: 27
- state_transition: 20
- traceability: 128
- ui_mapping: 67
- ui_screen: 67
- ui_sitemap: 67
- workflow: 221

## Modules (build briefs in `modules/`)
- **M01 Branch administration** → `modules/M01-branch-administration.md` (8 functional requirements, 2 business rules, 4 db tables (23 columns), 32 api endpoints, 4 ui screens, 8 acceptance criteria, 8 traceability)
- **M02 Customers and vehicles** → `modules/M02-customers-and-vehicles.md` (8 functional requirements, 2 business rules, 4 db tables (27 columns), 22 api endpoints, 4 ui screens, 8 acceptance criteria, 8 traceability)
- **M03 Services and pricing** → `modules/M03-services-and-pricing.md` (8 functional requirements, 4 business rules, 4 db tables (33 columns), 28 api endpoints, 4 ui screens, 8 acceptance criteria, 8 traceability)
- **M04 Bays and equipment** → `modules/M04-bays-and-equipment.md` (9 functional requirements, 2 business rules, 4 db tables (28 columns), 1 status transitions, 26 api endpoints, 4 ui screens, 9 acceptance criteria, 9 traceability)
- **M05 Bookings and walk-in queue** → `modules/M05-bookings-and-walk-in-queue.md` (9 functional requirements, 2 business rules, 4 db tables (31 columns), 2 status transitions, 28 api endpoints, 5 ui screens, 9 acceptance criteria, 9 traceability)
- **M06 Intake and key custody** → `modules/M06-intake-and-key-custody.md` (9 functional requirements, 4 business rules, 4 db tables (40 columns), 1 status transitions, 22 api endpoints, 5 ui screens, 9 acceptance criteria, 9 traceability)
- **M07 Wash and detailing operations** → `modules/M07-wash-and-detailing-operations.md` (9 functional requirements, 3 business rules, 4 db tables (33 columns), 3 status transitions, 28 api endpoints, 5 ui screens, 9 acceptance criteria, 9 traceability)
- **M08 Quality and collection** → `modules/M08-quality-and-collection.md` (9 functional requirements, 3 business rules, 4 db tables (30 columns), 3 status transitions, 22 api endpoints, 5 ui screens, 9 acceptance criteria, 9 traceability)
- **M09 Consumables and purchasing** → `modules/M09-consumables-and-purchasing.md` (9 functional requirements, 3 business rules, 4 db tables (36 columns), 1 status transitions, 25 api endpoints, 4 ui screens, 9 acceptance criteria, 9 traceability)
- **M10 Memberships and rewards** → `modules/M10-memberships-and-rewards.md` (9 functional requirements, 3 business rules, 4 db tables (30 columns), 2 status transitions, 26 api endpoints, 4 ui screens, 9 acceptance criteria, 9 traceability)
- **M11 Billing and checkout** → `modules/M11-billing-and-checkout.md` (8 functional requirements, 2 business rules, 4 db tables (34 columns), 2 status transitions, 26 api endpoints, 5 ui screens, 8 acceptance criteria, 8 traceability)
- **M12 Payments and reconciliation** → `modules/M12-payments-and-reconciliation.md` (9 functional requirements, 3 business rules, 4 db tables (37 columns), 3 status transitions, 25 api endpoints, 4 ui screens, 9 acceptance criteria, 9 traceability)
- **M13 Fleet accounts** → `modules/M13-fleet-accounts.md` (8 functional requirements, 2 business rules, 4 db tables (26 columns), 1 status transitions, 28 api endpoints, 4 ui screens, 8 acceptance criteria, 8 traceability)
- **M14 Staff scheduling and incentives** → `modules/M14-staff-scheduling-and-incentives.md` (8 functional requirements, 3 business rules, 4 db tables (27 columns), 1 status transitions, 30 api endpoints, 4 ui screens, 8 acceptance criteria, 8 traceability)
- **M15 Reporting and integrations** → `modules/M15-reporting-and-integrations.md` (8 functional requirements, 2 business rules, 4 db tables (28 columns), 20 api endpoints, 5 ui screens, 8 acceptance criteria, 8 traceability)

- Roles: ADM=System administrator, DESK=Service adviser, MGR=Branch manager, LEAD=Production lead, QC=Quality inspector, STK=Inventory controller, CASH=Cashier, FIN=Finance officer, SYS=Service worker, TECH=Wash and detailing technician
- RBAC matrix rows: 10; column codes → modules: {"IAM": "M01", "CRM": "M02", "CAT": "M03", "BAY": "M04", "BKG": "M05", "INT": "M06", "JOB": "M07", "QAC": "M08", "INV": "M09", "MEM": "M10", "BIL": "M11", "PAY": "M12", "FLT": "M13", "HR": "M14", "GOV": "M15"}
- 227 rows in unrecognised tables (kind 'other') — see full.md