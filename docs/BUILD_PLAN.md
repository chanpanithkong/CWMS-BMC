# Build plan — Car Wash & Detailing Management System (CWDS)

Order: platform foundation (done by the template) → modules phase by phase, respecting `Depends on`.
Inside a phase build master-data modules before transactional ones.

## Phase 1
- [ ] **M01 Branch administration** — depends on: Network setup; type: Core; brief: `docs/srs/modules/M01-*.md`
- [ ] **M02 Customers and vehicles** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M02-*.md`
- [ ] **M03 Services and pricing** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M03-*.md`
- [ ] **M04 Bays and equipment** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M04-*.md`
- [ ] **M05 Bookings and walk-in queue** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M05-*.md`
- [ ] **M06 Intake and key custody** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M06-*.md`
- [ ] **M07 Wash and detailing operations** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M07-*.md`
- [ ] **M08 Quality and collection** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M08-*.md`
- [ ] **M09 Consumables and purchasing** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M09-*.md`
- [ ] **M11 Billing and checkout** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M11-*.md`
- [ ] **M12 Payments and reconciliation** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M12-*.md`
- [ ] **M14 Staff scheduling and incentives** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M14-*.md`
- [ ] **M15 Reporting and integrations** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M15-*.md`

## Phase 2
- [ ] **M10 Memberships and rewards** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M10-*.md`
- [ ] **M13 Fleet accounts** — depends on: IAM and branch scope; type: Core; brief: `docs/srs/modules/M13-*.md`

