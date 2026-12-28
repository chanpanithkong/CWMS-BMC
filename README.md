# Car Wash & Detailing Management System (CWDS)

Implementation of **CWDS SRS**. Built from the SRS with the `srs-app-builder` skill; see
`docs/TRACEABILITY.md` for the requirement → code → test map and `docs/BUILD_PLAN.md` for delivery phases.
Phase 1 is built (M01–M09, M11, M12, M14, M15). M10 Memberships and M13 Fleet accounts are Phase 2 and switched off.

## Architecture
- **Frontend (`frontend/`)**: Next.js App Router, TypeScript, Tailwind CSS, Lucide icons, Recharts, EN/KM bilingual dictionary.
- **Backend (`backend/`)**: FastAPI, async SQLAlchemy 2.0, Pydantic v2, Alembic, Argon2id, JWT access + refresh tokens, role × module RBAC, PDF (fpdf2) & Excel (openpyxl) exports.
- **Database**: PostgreSQL 16 in Docker/production; SQLite for zero-config local development and tests.
- **Storage & edge**: MinIO (S3-compatible) object storage with local-disk fallback, Nginx reverse proxy with https and rate limits. Nginx is the only entrance; no other container is open to the network.
- **Staff alerts**: Telegram, webhook, SMS and email, set up in Settings > Messaging.

## Quick start (Docker Compose)
```powershell
powershell -ExecutionPolicy Bypass -File ops\setup.ps1
docker compose exec backend python -m app.set_password admin
```

The first command makes random secrets (`.env`), an https certificate and starts everything. It prints the addresses. Run it
again when the address of the computer changes. The second one sets the password of the first administrator.

- **On this computer:** http, on the printed port (8080 if it is free).
- **On other devices:** https only. Open `/certificate.crt` there once and install it as a trusted certificate authority.
- **Linux or macOS:** copy `.env.example` to `.env`, fill in the secrets, make the certificate with
  `docker compose run --rm --no-deps -v ./nginx/certs:/certs backend python -m app.make_certificate /certs <address>`, then
  `docker compose up -d --build`.

### Backups
The `pg_backup` container saves the database and the stored files every 10 minutes, keeps them for 14 days, copies them to
`BACKUP_FOLDER` (`backups/`, best on another disk) and practises a restore every day. When this fails, the staff get an alert.

```powershell
powershell -ExecutionPolicy Bypass -File ops\restore.ps1          # choose a backup from a list
powershell -ExecutionPolicy Bypass -File ops\restore.ps1 -Undo    # go back to the data from before the restore
```

## Local development
### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# ALLOW_DEMO_LOGINS=true in backend/.env lets the demo accounts below sign in
uvicorn app.main:app --reload --port 8000
pytest            # foundation + SRS acceptance tests, on SQLite
# The same tests on PostgreSQL: set TEST_DATABASE_URL to an EMPTY test database. All its tables are deleted first.
```

### Frontend
```bash
cd frontend
pnpm install      # or: npm install
pnpm dev          # http://localhost:3000 (proxies /api/v1 to the backend on :8000)
```

## Demo accounts
Published passwords: they work only with `ALLOW_DEMO_LOGINS=true`, for testing. The sign-in page lists them then.
- Super Admin: `admin` / `Admin@2026!`
- One account per role: `sysadmin`, `manager`, `srmanager`, `advisor`, `lead`, `inspector`, `stock`, `cashier`, `finance`, `tech1`, `tech2`. The password is the name with a capital letter and `@2026!`, for example `Cashier@2026!`
<!-- __SEED_ACCOUNTS__ -->
