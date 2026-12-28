# Build plan â€” Car Wash & Detailing Management System (CWDS)

Order: platform foundation (done by the template) â†’ modules phase by phase, respecting `Depends on`.
Inside a phase build master-data modules before transactional ones.

## Phase 1
- [x] **M01 Branch administration** â€” depends on: Network setup; type: Core; brief: `docs/srs/modules/M01-*.md`
- [x] **M02 Customers and vehicles** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M02-*.md`
- [x] **M03 Services and pricing** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M03-*.md`
- [x] **M04 Bays and equipment** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M04-*.md`
- [x] **M05 Bookings and walk-in queue** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M05-*.md`
- [x] **M06 Intake and key custody** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M06-*.md`
- [x] **M07 Wash and detailing operations** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M07-*.md`
- [x] **M08 Quality and collection** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M08-*.md`
- [x] **M09 Consumables and purchasing** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M09-*.md`
- [x] **M11 Billing and checkout** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M11-*.md`
- [x] **M12 Payments and reconciliation** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M12-*.md`
- [x] **M14 Staff scheduling and incentives** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M14-*.md`
- [x] **M15 Reporting and integrations** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M15-*.md`

## Phase 2 (not started; the modules are switched off)
- [x] **M10 Memberships and rewards** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M10-*.md`
- [x] **M13 Fleet accounts** â€” depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M13-*.md`

