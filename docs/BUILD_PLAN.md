# Build plan — Car Wash & Detailing Management System (CWDS)

Order: platform foundation (done by the template) → modules phase by phase, respecting `Depends on`.
Inside a phase build master-data modules before transactional ones.

## Phase 1
- [x] **M01 Branch administration** — depends on: Network setup; type: Core; brief: `docs/srs/modules/M01-*.md`
- [x] **M02 Customers and vehicles** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M02-*.md`
- [x] **M03 Services and pricing** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M03-*.md`
- [x] **M04 Bays and equipment** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M04-*.md`
- [x] **M05 Bookings and walk-in queue** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M05-*.md`
- [x] **M06 Intake and key custody** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M06-*.md`
- [x] **M07 Wash and detailing operations** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M07-*.md`
- [x] **M08 Quality and collection** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M08-*.md`
- [x] **M09 Consumables and purchasing** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M09-*.md`
- [x] **M11 Billing and checkout** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M11-*.md`
- [x] **M12 Payments and reconciliation** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M12-*.md`
- [x] **M14 Staff scheduling and incentives** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M14-*.md`
- [x] **M15 Reporting and integrations** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M15-*.md`

## Phase 2 (not started; the modules are switched off)
- [ ] **M10 Memberships and rewards** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M10-*.md`
- [ ] **M13 Fleet accounts** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M13-*.md`

