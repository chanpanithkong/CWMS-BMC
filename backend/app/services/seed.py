"""Idempotent seed: roles, permissions, branch, settings, demo users.

Extend with the SRS "Sample dataset" appendix (master data + a few transactions) so that
the demo and the acceptance tests have realistic records. Every function must be safe
to run on every start-up (check before insert).
"""
import secrets

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.rbac import DEFAULT_RBAC_MATRIX, MODULES, ROLE_DEFINITIONS, parse_flags
from app.core.security import hash_password
from app.models.auth import Branch, Role, RolePermission, SystemSetting, User
from app.services.seed_demo import seed_demo

# (username, password, role_code, full_name_en, full_name_km, email)
# These passwords are published. They work only with ALLOW_DEMO_LOGINS=true, which also shows the list on the sign-in page.
SEED_USERS = [
    ("admin", "Admin@2026!", "SUPER_ADMIN", "System Administrator", "អ្នកគ្រប់គ្រងប្រព័ន្ធ", "admin@example.com"),
    ("sysadmin", "Sysadmin@2026!", "SYSTEM_ADMINISTRATOR", "Sok Dara", "សុខ ដារ៉ា", "sysadmin@example.com"),
    ("advisor", "Advisor@2026!", "SERVICE_ADVISER", "Kim Sreyneang", "គីម ស្រីនាង", "advisor@example.com"),
    ("manager", "Manager@2026!", "BRANCH_MANAGER", "Heng Vuthy", "ហេង វុទ្ធី", "manager@example.com"),
    ("lead", "Lead@2026!", "PRODUCTION_LEAD", "Chea Rithy", "ជា រិទ្ធី", "lead@example.com"),
    ("inspector", "Inspector@2026!", "QUALITY_INSPECTOR", "Nou Sophea", "នូ សុភា", "inspector@example.com"),
    ("stock", "Stock@2026!", "INVENTORY_CONTROLLER", "Prak Bopha", "ប្រាក់ បុប្ផា", "stock@example.com"),
    ("cashier", "Cashier@2026!", "CASHIER", "Ly Channary", "លី ចាន់ណារី", "cashier@example.com"),
    ("finance", "Finance@2026!", "FINANCE_OFFICER", "Tep Monika", "ទេព មុនីកា", "finance@example.com"),
    ("tech1", "Tech1@2026!", "WASH_AND_DETAILING_TECHNICIAN", "Keo Visal", "កែវ វិសាល", "tech1@example.com"),
    ("tech2", "Tech2@2026!", "WASH_AND_DETAILING_TECHNICIAN", "Mao Sovann", "ម៉ៅ សុវណ្ណ", "tech2@example.com"),
    ("srmanager", "Srmanager@2026!", "BRANCH_MANAGER", "Ros Kunthea", "រស់ គន្ធា", "srmanager@example.com"),
    ("gateway", "", "SERVICE_WORKER", "Integration service", "សេវាតភ្ជាប់", "gateway@example.com"),
    # __SEED_USERS__
]


async def sync_roles_and_permissions(db: AsyncSession) -> dict[str, Role]:
    roles: dict[str, Role] = {r.code: r for r in (await db.execute(select(Role))).scalars().all()}
    for code, (name_en, name_km, desc) in ROLE_DEFINITIONS.items():
        if code not in roles:
            role = Role(code=code, name_en=name_en, name_km=name_km, description=desc, is_system=True)
            db.add(role)
            await db.flush()
            roles[code] = role
    for code, role in roles.items():
        existing = {
            p.module for p in (await db.execute(select(RolePermission).where(RolePermission.role_id == role.id))).scalars().all()
        }
        matrix = DEFAULT_RBAC_MATRIX.get(code, {})
        for mod in MODULES:
            if mod not in existing:
                db.add(RolePermission(role_id=role.id, module=mod, **parse_flags(matrix.get(mod, ""))))
    await db.flush()
    return roles


async def seed_initial_data(db: AsyncSession) -> None:
    roles = await sync_roles_and_permissions(db)

    if (await db.execute(select(SystemSetting).limit(1))).scalar_one_or_none() is None:
        db.add(SystemSetting())

    branch = (await db.execute(select(Branch).limit(1))).scalar_one_or_none()
    if branch is None:
        branch = Branch(code="PP01", name_en="Phnom Penh", name_km="ភ្នំពេញ", address="Phnom Penh", phone="023880001")
        db.add(branch)
        await db.flush()

    existing_users = {u.username for u in (await db.execute(select(User))).scalars().all()}
    for username, password, role_code, name_en, name_km, email in SEED_USERS:
        if username in existing_users or role_code not in roles or (username != "admin" and not get_settings().ALLOW_DEMO_LOGINS):
            continue
        db.add(
            User(
                username=username,
                email=email,
                password_hash=hash_password(password or secrets.token_urlsafe(32)),
                full_name_en=name_en,
                full_name_km=name_km,
                phone="012000000",
                role_id=roles[role_code].id,
                branch_id=branch.id,
            )
        )

    await db.flush()
    if get_settings().ALLOW_DEMO_LOGINS:
        await seed_demo(db)
    # __SEED_MASTER_DATA__  (call module seed functions here, e.g. await seed_customers(db))
    await db.commit()
