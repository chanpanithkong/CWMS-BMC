# M01 Branch administration — build brief

- **Required Capabilities:** branches, users, grants, terminals
- **Depends on:** Network setup
- **Phase:** 1
- **Type:** Core
- **FRs:** 8

## Functional requirements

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

## Business rules

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-IAM-01 | Branches | Keep branch codes unique per operator. A second PP01 under one operator fails. | Preserve historical receipt details after closure. Retiring PP01 leaves its prior receipts readable. |
| BR-IAM-02 | Users | End active access when a staff account is disabled. The next request after suspension fails. | Require a second factor for privileged staff. A password alone cannot change branch permissions. |

## Database tables

### `branches`
_Branches for branch administration. Module: M01 Branch administration. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| name_en | TEXT | - | N | - | Name en. |
| name_km | TEXT | - | N | - | Name km. |
| zone | TEXT | - | N | - | Zone. |
| currency | TEXT | - | N | - | Currency. |
| hours | JSONB | - | N | - | Hours. |

### `users`
_Users for branch administration. Module: M01 Branch administration. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| login | TEXT | - | N | - | Login. |
| display_name | TEXT | - | N | - | Display name. |
| active | BOOLEAN | - | N | - | Active. |
| mfa | BOOLEAN | - | N | - | Mfa. |

### `grants`
_Grants for branch administration. Module: M01 Branch administration. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| user_id | UUID | FK→users; IDX | N | - | Reference to users in this network. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| role_code | TEXT | IDX | N | - | Role code. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | Y | - | Ends at. UTC instant. |

### `terminals`
_Terminals for branch administration. Module: M01 Branch administration. Kind: master._

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, branch scope as applicable; updated_at, updated_by, row_version. |
| branch_id | UUID | FK→branches; IDX | N | - | Reference to branches in this network. |
| device_ref | TEXT | IDX | N | - | Device ref. |
| printer_profile | TEXT | - | N | - | Printer profile. |
| paired_at | TIMESTAMPTZ | IDX | N | - | Paired at. UTC instant. |

## API endpoints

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
| API-IAM-026 | POST | /api/v1/terminals/{id}/pair | Pair action on terminals. | iam.terminals:M | PairRequest (source ID, version where applicable, parameters) → 200 TerminalRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-IAM-027 | POST | /api/v1/terminals/{id}/revoke | Revoke action on terminals. | iam.terminals:M | RevokeRequest (source ID, version where applicable, reason) → 200 TerminalRead; 409 INVALID_STATE, 422. |
| API-IAM-028 | GET | /api/v1/terminals/{id}/history | Read-only view "history" of terminals. | iam.terminals:V | Query parameters → 200 HistoryResponse. |
| API-IAM-029 | POST | /api/v1/auth/login | Login action on staff session. | Public (credential challenge) | LoginRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-030 | POST | /api/v1/auth/challenge | Challenge action on staff session. | Public (credential challenge) | ChallengeRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-031 | POST | /api/v1/auth/refresh | Refresh action on staff session. | Public (credential challenge) | RefreshRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-032 | POST | /api/v1/auth/logout | Logout action on staff session. | Authenticated user (own data) | LogoutRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |

## UI screens

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-IAM-01 | Branch administration > Branches | /iam/branches | Keep branch codes unique per operator. | List and record detail. Show code, name en, name km, zone, currency, hours. | Filter, Inspect, activate, retire | iam.branches: API-IAM-001–007 |
| UI-IAM-02 | Branch administration > Users | /iam/users | End active access when a staff account is disabled. | List and record detail. Show login, display name, active, mfa. | Filter, Inspect, disable, verify | iam.users: API-IAM-008–014 |
| UI-IAM-03 | Branch administration > Grants | /iam/grants | Restrict assignments by branch and effective date. | List and record detail. Show user id, branch id, role code, starts at, ends at. | Filter, Inspect, assign, revoke | iam.grants: API-IAM-015–021 |
| UI-IAM-04 | Branch administration > Terminals | /iam/terminals | Bind a reception terminal to one branch. | List and record detail. Show branch id, device ref, printer profile, paired at. | Filter, Inspect, pair, revoke | iam.terminals: API-IAM-022–028 |

## Acceptance criteria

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

## Traceability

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
