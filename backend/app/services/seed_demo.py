"""Test data of the SRS (Appendix I and M): two branches, one person per role, bays, services, prices and products.

Only on a system with ALLOW_DEMO_LOGINS=true. A real operator enters the own branches, services and prices.
"""
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import secrets

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth import Branch, User
from app.models.catalogue import Package, PriceRate, Promotion, Service
from app.models.fleet import FleetAccount
from app.models.memberships import Plan
from app.models.operations import Bay, Equipment
from app.models.platform import Grant, Terminal
from app.models.stock import Product, Standard

START = datetime(2025, 12, 31, 17, tzinfo=timezone.utc)  # 1 January 2026 in Phnom Penh
PROMOTION_END = datetime(2027, 12, 31, 17, tzinfo=timezone.utc)

GRANTS = [  # username, branch, role
    ("sysadmin", "PP01", "SYSTEM_ADMINISTRATOR"), ("sysadmin", "SR01", "SYSTEM_ADMINISTRATOR"), ("advisor", "PP01", "SERVICE_ADVISER"), ("manager", "PP01", "BRANCH_MANAGER"), ("lead", "PP01", "PRODUCTION_LEAD"),
    ("inspector", "PP01", "QUALITY_INSPECTOR"), ("stock", "PP01", "INVENTORY_CONTROLLER"), ("cashier", "PP01", "CASHIER"), ("finance", "PP01", "FINANCE_OFFICER"), ("finance", "SR01", "FINANCE_OFFICER"),
    ("tech1", "PP01", "WASH_AND_DETAILING_TECHNICIAN"), ("tech2", "PP01", "WASH_AND_DETAILING_TECHNICIAN"), ("srmanager", "SR01", "BRANCH_MANAGER"), ("srmanager", "SR01", "SERVICE_ADVISER"), ("gateway", "PP01", "SERVICE_WORKER"),
]
SKILLS = {"tech1": (["wash", "finishing"], "2.50"), "tech2": (["interior", "polish", "coating", "finishing"], "3.00"), "lead": (["wash", "interior", "polish", "coating", "finishing"], "4.00")}
SERVICES = [  # code, en, km, category, minutes, bay, cleanup, wait, equipment, premium, checks
    ("WASH", "Signature wash", "លាងរថយន្តពិសេស", "Wash", 30, "wash", 10, 0, None, False, [("body", "Body and glass clean", "តួ និងកញ្ចក់ស្អាត", True), ("wheels", "Wheels and arches clean", "កង់ និងជុំវិញកង់ស្អាត", True), ("dry", "No water marks", "គ្មានស្នាមទឹក", True)]),
    ("INTERIOR", "Interior detailing", "សម្អាតខាងក្នុង", "Interior", 45, "interior", 10, 0, None, False, [("seats", "Seats and carpets clean", "កៅអី និងព្រំស្អាត", True), ("dashboard", "Dashboard and trim clean", "ផ្ទាំងមុខ និងគ្រឿងតុបតែងស្អាត", True), ("belongings", "Belongings back in place", "របស់របរនៅកន្លែងដើម", True)]),
    ("PETHAIR", "Pet hair removal", "ដករោមសត្វ", "Interior", 15, "interior", 5, 0, None, False, [("hair", "No hair left", "គ្មានរោមនៅសល់", True)]),
    ("ENGINE", "Engine bay cleaning", "សម្អាតម៉ាស៊ីន", "Wash", 20, "wash", 10, 0, None, False, [("covers", "Covers back in place", "គម្របដាក់កន្លែងដើម", True)]),
    ("FINISH", "Tyre and trim finish", "បញ្ចប់កង់ និងគ្រឿងតុបតែង", "Finishing", 15, "finishing", 5, 0, None, False, [("shine", "Even shine on tyres", "កង់ភ្លឺស្មើ", True)]),
    ("POLISH", "Machine polishing", "ខាត់ដោយម៉ាស៊ីន", "Paint", 90, "polish", 15, 0, "polisher", True, [("swirls", "No swirl marks", "គ្មានស្នាមរង្វង់", True), ("edges", "Edges and trim protected", "គែម និងគ្រឿងតុបតែងត្រូវបានការពារ", True)]),
    ("COATING", "Ceramic coating", "ស្រោបសេរ៉ាមិច", "Paint", 120, "coating", 15, 60, None, True, [("even", "Even layer", "ស្រទាប់ស្មើ", True), ("cured", "Curing time kept", "គោរពពេលស្ងួត", True)]),
]
PACKAGES = [("PK-WASH", "Signature wash package", "កញ្ចប់លាងពិសេស", ["WASH"]), ("PK-FULL", "Full detail package", "កញ្ចប់សម្អាតពេញលេញ", ["WASH", "INTERIOR", "FINISH"]),
            ("PK-SHINE", "Shine and protect package", "កញ្ចប់ភ្លឺ និងការពារ", ["WASH", "POLISH", "COATING"])]
CLASSES = {"MOTO": "0.4", "SEDAN": "0.8", "SUV": "1", "PICKUP": "1.1", "VAN": "1.25"}
SUV_PRICES = {"PK-WASH": 18, "PK-FULL": 32, "PK-SHINE": 180, "WASH": 18, "INTERIOR": 12, "PETHAIR": 8, "ENGINE": 10, "FINISH": 6, "POLISH": 75, "COATING": 110}
BAYS = {"PP01": [("W1", "wash", "VAN"), ("W2", "wash", "SUV"), ("D1", "interior", "VAN"), ("D2", "interior", "SUV"), ("P1", "polish", "VAN"), ("C1", "coating", "VAN"), ("F1", "finishing", "VAN")],
        "SR01": [("W1", "wash", "VAN"), ("D1", "interior", "VAN"), ("F1", "finishing", "VAN")]}
PRODUCTS = [  # sku, en, km, unit, pack, reorder, cost per pack, category, {service: expected for an SUV}
    ("SHAMPOO", "Neutral shampoo", "សាប៊ូលាងអព្យាក្រឹត", "mL", 2000, 1000, "14.00", "Chemicals", {"WASH": 120}), ("INTCLEAN", "Interior cleaner", "ទឹកសម្អាតខាងក្នុង", "mL", 1000, 1000, "9.50", "Chemicals", {"INTERIOR": 80}),
    ("TYRESHINE", "Tyre dressing", "ទឹកលាបកង់", "mL", 1000, 500, "11.00", "Chemicals", {"FINISH": 40}), ("COMPOUND", "Polishing compound", "ថ្នាំខាត់", "g", 1000, 500, "28.00", "Paint care", {"POLISH": 60}),
    ("CERAMIC", "Ceramic coating 9H", "ថ្នាំស្រោបសេរ៉ាមិច 9H", "mL", 50, 100, "42.00", "Paint care", {"COATING": 45}), ("TOWEL", "Microfibre towel", "កន្សែងមីក្រូហ្វាយប័រ", "piece", 10, 20, "12.00", "Tools", {}),
]


async def seed_demo(db: AsyncSession) -> None:
    if (await db.execute(select(Service.id).limit(1))).scalar() is not None:
        return
    branches = {b.code: b for b in (await db.execute(select(Branch))).scalars()}
    if "SR01" not in branches:
        branches["SR01"] = Branch(code="SR01", name_en="Siem Reap", name_km="សៀមរាប", address="Siem Reap", phone="063760001")
        db.add(branches["SR01"])
    await db.flush()
    users = {u.username: u for u in (await db.execute(select(User))).scalars()}
    for name, code, role in GRANTS:
        db.add(Grant(user_id=users[name].id, branch_id=branches[code].id, role_code=role, starts_at=START, status="active"))
        users[name].branch_id = branches[code].id if name != "finance" else branches["PP01"].id
    for name, (skills, cost) in SKILLS.items():
        users[name].specializations, users[name].hourly_cost_usd, users[name].job_title = skills, Decimal(cost), "Technician"
    for code, branch in branches.items():
        for bay, kind, size in BAYS.get(code, []):
            db.add(Bay(branch_id=branch.id, code=bay, capability=kind, max_class=size))
        if code in BAYS:
            # Paired with a token nobody knows: an administrator pairs the real device on its own screen
            db.add(Terminal(branch_id=branch.id, device_ref=f"{code}-FRONT", status="paired", paired_at=START, token_hash=hashlib.sha256(secrets.token_bytes(32)).hexdigest()))
    db.add(Equipment(branch_id=branches["PP01"].id, asset_tag="POL-01", kind="polisher", service_due=date(2027, 12, 31)))
    db.add(Equipment(branch_id=branches["PP01"].id, asset_tag="EXT-01", kind="extractor", service_due=date(2027, 12, 31)))

    services: dict[str, Service] = {}
    for code, en, km, category, minutes, bay, cleanup, wait, machine, premium, checks in SERVICES:
        services[code] = Service(code=code, name_en=en, name_km=km, category=category, duration_min=minutes, bay_type=bay, cleanup_min=cleanup, wait_min=wait, equipment_kind=machine, premium_review=premium, status="published",
                                 checklist=[{"key": k, "label": e, "label_km": m, "mandatory": must} for k, e, m, must in checks])
    db.add_all(services.values())
    await db.flush()
    packages = {code: Package(code=code, title=en, title_km=km, contents=[{"service_id": str(services[s].id)} for s in parts], valid_from=START, status="published") for code, en, km, parts in PACKAGES}
    db.add_all(packages.values())
    await db.flush()
    for branch in (branches["PP01"], branches["SR01"]):
        for code, price in SUV_PRICES.items():
            for size, factor in CLASSES.items():
                item = {"package_id": packages[code].id} if code in packages else {"service_id": services[code].id}
                db.add(PriceRate(branch_id=branch.id, class_code=size, price=(price * Decimal(factor)).quantize(Decimal("0.5")), starts_at=START, status="published", **item))
    db.add(Promotion(code="WELCOME10", title="Welcome 10%", starts_at=START, ends_at=PROMOTION_END, percent=Decimal("10"), maximum=Decimal("0"), status="active",
                     eligible={"service_ids": [str(services["INTERIOR"].id), str(services["WASH"].id)], "package_ids": [str(p.id) for p in packages.values()]}))
    for sku, en, km, unit, pack, reorder, cost, category, uses in PRODUCTS:
        product = Product(sku=sku, label=en, label_km=km, base_unit=unit, pack_qty=pack, reorder_at=reorder, standard_cost=Decimal(cost), category=category)
        db.add(product)
        await db.flush()
        for service, expected in uses.items():
            for size, factor in CLASSES.items():
                db.add(Standard(product_id=product.id, service_id=services[service].id, class_code=size, expected=(expected * Decimal(factor)).quantize(Decimal("1")), status="published"))
    # Phase 2 sample master data: 5-wash prepaid plan (SRS Section 8.2 / Appendix I) & sample fleet account
    db.add(Plan(code="WASH5", revision=1, name="Five-Wash Prepaid Plan", name_km="គម្រោងលាងរថយន្ត ៥ ដង", benefit_service_id=services["WASH"].id,
                included_count=5, valid_days=180, price=Decimal("40.00"), currency="USD", terms={"vehicle_specific": False}, status="published"))
    db.add(FleetAccount(name="Mekong Express Fleet", credit_limit=Decimal("500.00"), currency="USD", terms_days=30, active=True, status="active",
                        approved_by=users["finance"].id, approved_at=START))
    await db.flush()
