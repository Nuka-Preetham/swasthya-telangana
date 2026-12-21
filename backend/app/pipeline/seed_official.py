import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.entities import (
    AdminRole,
    AdminUser,
    DataSource,
    District,
    Hospital,
    Scheme,
    Specialty,
    Treatment,
    TreatmentPackage,
)
from app.services.auth import hash_password
from app.services.deduplication import normalize_text

logger = logging.getLogger(__name__)

# Official 33 Districts of Telangana with Headquarters & District HQ Coordinates
TELANGANA_DISTRICTS = [
    ("Adilabad", "ADB", "Adilabad", 19.6641, 78.5320),
    ("Bhadradri Kothagudem", "BDK", "Kothagudem", 17.5513, 80.6197),
    ("Hanumakonda", "HMK", "Hanumakonda", 18.0001, 79.5582),
    ("Hyderabad", "HYD", "Hyderabad", 17.3850, 78.4867),
    ("Jagtial", "JGT", "Jagtial", 18.7895, 78.9120),
    ("Jangaon", "JGN", "Jangaon", 17.7261, 79.1604),
    ("Jayashankar Bhupalpally", "JSB", "Bhupalpally", 18.4366, 79.8606),
    ("Jogulamba Gadwal", "JGW", "Gadwal", 16.2339, 77.8047),
    ("Kamareddy", "KMR", "Kamareddy", 18.3202, 78.3422),
    ("Karimnagar", "KRM", "Karimnagar", 18.4386, 79.1288),
    ("Khammam", "KHM", "Khammam", 17.2473, 80.1514),
    ("Komaram Bheem Asifabad", "KBA", "Asifabad", 19.3585, 79.2836),
    ("Mahabubabad", "MBB", "Mahabubabad", 17.5981, 80.0021),
    ("Mahabubnagar", "MBN", "Mahabubnagar", 16.7488, 78.0035),
    ("Mancherial", "MCL", "Mancherial", 18.8679, 79.4639),
    ("Medak", "MDK", "Medak", 18.0453, 78.2608),
    ("Medchal-Malkajgiri", "MDL", "Shamirpet", 17.5579, 78.5675),
    ("Mulugu", "MLG", "Mulugu", 18.1912, 79.9436),
    ("Nagarkurnool", "NGK", "Nagarkurnool", 16.4831, 78.3228),
    ("Nalgonda", "NLG", "Nalgonda", 17.0575, 79.2684),
    ("Narayanpet", "NRP", "Narayanpet", 16.7450, 77.4960),
    ("Nirmal", "NRM", "Nirmal", 19.0964, 78.3430),
    ("Nizamabad", "NZB", "Nizamabad", 18.6725, 78.0941),
    ("Peddapalli", "PDP", "Peddapalli", 18.6152, 79.3739),
    ("Rajanna Sircilla", "RJS", "Sircilla", 18.3887, 78.8091),
    ("Ranga Reddy", "RRD", "Kongara Kalan", 17.2248, 78.5540),
    ("Sangareddy", "SRD", "Sangareddy", 17.6194, 78.0816),
    ("Siddipet", "SDP", "Siddipet", 18.1019, 78.8521),
    ("Suryapet", "SRP", "Suryapet", 17.1405, 79.6239),
    ("Vikarabad", "VKB", "Vikarabad", 17.3364, 77.9048),
    ("Wanaparthy", "WNP", "Wanaparthy", 16.3612, 78.0627),
    ("Warangal", "WGL", "Warangal", 17.9689, 79.5941),
    ("Yadadri Bhuvanagiri", "YBG", "Bhongir", 17.5105, 78.8886),
]

OFFICIAL_SCHEMES = [
    {
        "slug": "aarogyasri",
        "code": "AAROGYASRI",
        "name": "Rajiv Aarogyasri",
        "full_name": "Rajiv Aarogyasri Health Care Scheme (Telangana)",
        "administering_body": "Rajiv Aarogyasri Health Care Trust, Government of Telangana",
        "coverage_limit": "Up to Rs. 10,00,000 per family per year (floater basis)",
        "description": (
            "Telangana's flagship state health protection scheme providing cashless secondary and tertiary "
            "hospitalization, surgeries, therapies, and post-operative follow-up care to eligible Below Poverty Line (BPL) families."
        ),
        "eligibility_summary": (
            "Families residing in Telangana holding a valid White Ration Card / Food Security Card (FSC) "
            "or Annapurna/Antyodaya card issued by the Government of Telangana."
        ),
        "benefits_summary": (
            "Cashless inpatient surgeries and medical therapies across 1,800+ listed packages, pre-hospitalization "
            "evaluation, food, transport allowance where applicable, and up to 1 year of follow-up medicines/diagnostics."
        ),
        "coverage_details": (
            "Covers Cardiology, Cardiothoracic Surgery, Oncology, Neurosurgery, Orthopaedics, Nephrology/Dialysis, "
            "Pediatrics, Gynaecology, Ophthalmology, Polytrauma, and specified organ transplantation packages."
        ),
        "exclusions": (
            "Outpatient consultations unrelated to approved packages, cosmetic/aesthetic procedures, experimental therapies "
            "outside approved package schedules, and non-empanelled elective admissions."
        ),
        "required_documents": [
            "Telangana Food Security (White Ration) Card or Aarogyasri Health Card",
            "Aadhaar Card / Government Photo ID",
            "Referral note or clinical diagnostic reports (for planned surgeries)",
        ],
        "application_process": [
            "Visit any empanelled government or private network hospital with your White Ration Card / Aadhaar.",
            "Meet the Aarogya Mithra helpdesk at the hospital for identity and eligibility verification.",
            "Doctor evaluates the condition and submits a digital pre-authorization request to the Trust.",
            "Upon Trust approval, receive cashless treatment under the approved medical/surgical package.",
        ],
        "official_url": "https://www.rajivaarogyasri.telangana.gov.in/",
        "helpline": "104 (24x7 State Health Helpline)",
    },
    {
        "slug": "pm-jay",
        "code": "PMJAY",
        "name": "Ayushman Bharat PM-JAY",
        "full_name": "Ayushman Bharat Pradhan Mantri Jan Arogya Yojana",
        "administering_body": "National Health Authority (NHA) & State Health Agency Telangana",
        "coverage_limit": "Up to Rs. 5,00,000 per family per year (plus Vaya Vandana senior citizen cover)",
        "description": (
            "India's national health assurance mission offering portable cashless secondary and tertiary care "
            "hospitalization across empanelled public and private hospitals nationwide, converged in Telangana with Aarogyasri."
        ),
        "eligibility_summary": (
            "Eligible families identified under SECC-2011 deprivation criteria, converged Telangana ration-card beneficiaries, "
            "and senior citizens aged 70+ under Ayushman Vaya Vandana."
        ),
        "benefits_summary": (
            "Portable cashless hospitalization across India, pre-existing disease coverage from day one, "
            "3 days pre-hospitalization and 15 days post-hospitalization diagnostics and medicines."
        ),
        "coverage_details": (
            "Covers over 1,900 medical and surgical procedures across 27 clinical specialties under the NHA Health Benefit Package."
        ),
        "exclusions": (
            "Standalone OPD visits, drug rehabilitation, fertility procedures, cosmetic surgery, and non-approved implants."
        ),
        "required_documents": [
            "Ayushman Card / PM-JAY e-Card",
            "Aadhaar Card for e-KYC verification",
            "Ration Card / SECC Family ID",
        ],
        "application_process": [
            "Check eligibility on beneficiary.nha.gov.in or via Ayushman App.",
            "Complete Aadhaar e-KYC to generate your Ayushman Card.",
            "Visit an empanelled hospital PM-JAY / Aarogya Mithra desk for cashless pre-authorization.",
        ],
        "official_url": "https://pmjay.gov.in/",
        "helpline": "14555 (24x7 National Toll-Free)",
    },
    {
        "slug": "cghs",
        "code": "CGHS",
        "name": "CGHS",
        "full_name": "Central Government Health Scheme",
        "administering_body": "Ministry of Health & Family Welfare, Government of India",
        "coverage_limit": "Comprehensive coverage as per CGHS approved package rates (no fixed annual cap for eligible beneficiaries)",
        "description": (
            "Comprehensive healthcare scheme for Central Government employees, pensioners, Members of Parliament, "
            "freedom fighters, and eligible dependents, with a major network zone in Hyderabad and Telangana."
        ),
        "eligibility_summary": (
            "Serving and retired Central Government employees, pensioners, and their eligible family dependents "
            "residing in CGHS-covered areas holding a valid CGHS plastic/digital beneficiary card."
        ),
        "benefits_summary": (
            "OPD care through CGHS Wellness Centres, cashless/credit inpatient & diagnostic services for pensioners "
            "and emergency admissions at empanelled NABH/Non-NABH hospitals and diagnostic centres."
        ),
        "coverage_details": (
            "Covers general medicine, multi-specialty surgeries, cardiac, oncology, ophthalmology, dental, "
            "radiology, and laboratory diagnostics at official CGHS tariff rates."
        ),
        "exclusions": (
            "Treatment above CGHS ceiling rates unless permitted, cosmetic procedures, and non-empanelled planned treatments without prior permission."
        ),
        "required_documents": [
            "Valid CGHS Beneficiary Card (Main & Dependent)",
            "Referral memo from CGHS Wellness Centre (for planned non-emergency specialist care)",
            "Emergency certificate (for direct emergency admissions)",
        ],
        "application_process": [
            "Consult your designated CGHS Wellness Centre for primary care and specialist referral.",
            "For planned procedures, carry the Wellness Centre referral to an empanelled hospital.",
            "In medical emergencies, go directly to any CGHS-empanelled hospital with your CGHS card.",
        ],
        "official_url": "https://cghs.mohfw.gov.in/",
        "helpline": "1800-208-8900 (24x7 CGHS Helpline)",
    },
    {
        "slug": "ehs",
        "code": "EHS",
        "name": "Telangana EHS / NEHS",
        "full_name": "Telangana Employees & Journalists Health Scheme (EHS / EJHS)",
        "administering_body": "Employees Health Care Trust / Rajiv Aarogyasri Health Care Trust, Govt. of Telangana",
        "coverage_limit": "Cashless inpatient & chronic outpatient coverage as per Telangana EHS package tariffs",
        "description": (
            "Dedicated cashless medical protection scheme for Telangana State Government employees, pensioners, "
            "and accredited journalists along with their eligible family dependents."
        ),
        "eligibility_summary": (
            "Regular Telangana State Government employees, service pensioners, family pensioners, and accredited "
            "journalists enrolled with a valid EHS / JHS Health Card."
        ),
        "benefits_summary": (
            "Cashless inpatient surgical and medical therapies, chronic outpatient medication packages, "
            "dental procedures, and organ transplantation coverage across network hospitals."
        ),
        "coverage_details": (
            "Covers secondary and tertiary specialties, chronic OPD follow-up drugs (diabetes, hypertension, "
            "cardiac, renal), and dedicated EHS Wellness Centres in Telangana."
        ),
        "exclusions": (
            "Unauthorized room-category upgrades beyond entitlement, non-medical consumables, and non-approved cosmetic procedures."
        ),
        "required_documents": [
            "EHS / JHS Employee or Pensioner Health Card",
            "Employee ID / PPO Number & Aadhaar verification",
        ],
        "application_process": [
            "Present your EHS Health Card at the hospital's EHS / Aarogya Mithra counter.",
            "Hospital Medco & Mitra submit online pre-authorization on the EHF portal.",
            "Avail cashless treatment per entitled ward category and approved package.",
        ],
        "official_url": "https://ehf.telangana.gov.in/HomePage/",
        "helpline": "104 / 040-23547107 / +91 8333817470",
    },
    {
        "slug": "aarogya-bhadratha",
        "code": "BHADRATHA",
        "name": "Aarogya Bhadratha",
        "full_name": "Aarogya Bhadratha (Telangana Police Medical Welfare Scheme)",
        "administering_body": "Telangana Police Department Welfare Wing & Employees Health Care Framework",
        "coverage_limit": "Cashless & reimbursement benefits per Telangana Police Aarogya Bhadratha norms",
        "description": (
            "Specialized health welfare scheme dedicated to serving and retired Telangana Police personnel "
            "and their dependent family members, operating alongside state network hospital arrangements."
        ),
        "eligibility_summary": (
            "Serving Telangana Police personnel, ministerial staff, retired police personnel, and eligible "
            "dependents holding a valid Aarogya Bhadratha card."
        ),
        "benefits_summary": (
            "Cashless inpatient treatment, emergency stabilization, critical surgeries, and diagnostic support "
            "at Bhadratha-recognized corporate and government hospitals."
        ),
        "coverage_details": (
            "Covers emergency trauma, cardiac care, oncology, orthopaedics, maternity, and specialized surgeries "
            "subject to Bhadratha Welfare Cell guidelines."
        ),
        "exclusions": (
            "Hospital-specific exclusions apply; public machine-readable directory is not published centrally and must be verified with the Police Welfare Unit."
        ),
        "required_documents": [
            "Aarogya Bhadratha Card",
            "Police Department ID / Pensioner ID",
            "Unit Welfare Referral / Emergency Intimation",
        ],
        "application_process": [
            "Contact your Police Unit Welfare Cell / Aarogya Bhadratha desk for hospital confirmation.",
            "Present Bhadratha ID at the empanelled hospital helpdesk upon admission.",
        ],
        "official_url": "https://nehs.telangana.gov.in/",
        "helpline": "104 / Police Welfare Cell",
    },
]

DATA_SOURCES = [
    {
        "name": "Rajiv Aarogyasri Official Network Directory",
        "scheme_code": "AAROGYASRI",
        "source_type": "html_json_embed",
        "source_url": "https://www.rajivaarogyasri.telangana.gov.in/ASRI2.0/publicViewsAction.do?actionVal=hospitalsNearMe",
        "access_status": "accessible",
        "robots_policy": "Public citizen finder; rate-limited respectful access",
        "notes": "Official Telangana Aarogyasri network hospitals directory with district, mandal, address, Mithra contact, specialties, and GPS coordinates.",
    },
    {
        "name": "Telangana Employees Health Scheme (EHS) Directory",
        "scheme_code": "EHS",
        "source_type": "html_directory",
        "source_url": "https://ehf.telangana.gov.in/HomePage/hospitalSearch.do?actionFlag=AarogyasriHospitals&ajaxCall=N",
        "access_status": "accessible",
        "robots_policy": "Public citizen finder; rate-limited respectful access",
        "notes": "Official Employees & Journalists Health Scheme network hospitals list hosted by Rajiv Aarogyasri Health Care Trust.",
    },
    {
        "name": "CGHS Ministry of Health & Family Welfare Portal",
        "scheme_code": "CGHS",
        "source_type": "api",
        "source_url": "https://cghs.mohfw.gov.in/AHIMSG5/hislogin/getEmpanelledHospitalsLgnFtr?stateCode=36",
        "access_status": "accessible",
        "robots_policy": "Public JSON endpoint used by official CGHS portal",
        "notes": "Official MoHFW CGHS directory for Telangana (stateCode=36) with HFR IDs, NABH status, validity dates, and coordinates.",
    },
    {
        "name": "NHA Ayushman Bharat PM-JAY Hospital Portal",
        "scheme_code": "PMJAY",
        "source_type": "html_directory",
        "source_url": "https://hospitals.pmjay.gov.in/Search/empnlWorkFlow.htm?actionFlag=ViewRegisteredHosptlsNew",
        "access_status": "captcha_gated",
        "robots_policy": "CAPTCHA protected search form; automated bypass prohibited",
        "notes": "Live HEM search requires human CAPTCHA verification. Citizens should verify PM-JAY empanelment directly on hospitals.pmjay.gov.in or helpline 14555.",
    },
    {
        "name": "Telangana Police Aarogya Bhadratha Circulars",
        "scheme_code": "BHADRATHA",
        "source_type": "pdf",
        "source_url": "https://nehs.telangana.gov.in/",
        "access_status": "unavailable",
        "robots_policy": "Internal police welfare circulars; no public open hospital dataset API",
        "notes": "Aarogya Bhadratha operates through internal Telangana Police Welfare unit circulars rather than a public machine-readable hospital API.",
    },
]

SAMPLE_PACKAGES = [
    ("AAROGYASRI", "Cardiology", "S7.1.1", "Coronary Artery Bypass Grafting (CABG)", "Open-heart surgical revascularization including ICU stay and implants", 180000),
    ("AAROGYASRI", "Cardiology", "M5.1.2", "PTCA with Drug Eluting Stent", "Coronary angioplasty with approved drug-eluting stent", 95000),
    ("AAROGYASRI", "Nephrology", "M6.1.1", "Maintenance Hemodialysis Package", "Recurring renal replacement hemodialysis session under Aarogyasri dialysis network", 1500),
    ("AAROGYASRI", "Orthopedic Surgery And Procedures", "S5.2.1", "Total Knee Replacement / Hip Arthroplasty", "Joint replacement surgery including approved prosthesis", 120000),
    ("AAROGYASRI", "Surgical Oncology", "S11.1.1", "Radical Mastectomy / Oncology Resection", "Surgical tumor resection with histopathology and post-op care", 85000),
    ("EHS", "Cardiology", "EHS-CARD-01", "EHS Interventional Cardiology Package", "Cashless angioplasty / cardiac intervention per Telangana EHS tariff", 110000),
    ("EHS", "General Medicine", "EHS-CHRONIC-OP", "Chronic Outpatient Medication Package", "Monthly chronic OP drugs for diabetes, hypertension, and cardiac maintenance", 5000),
    ("CGHS", "Cardiology", "CGHS-HYD-101", "CGHS Coronary Angiography & Stenting", "CGHS Hyderabad NABH/Non-NABH approved tariff package", 80000),
    ("PMJAY", "General Surgery", "PMJAY-GS-01", "HBP 2.2 Laparoscopic Cholecystectomy", "Standard NHA Health Benefit Package rate", 22000),
]


def bootstrap_reference_data(db: Session, run_live_collection: bool = False) -> None:
    """Idempotently seed 33 Telangana districts, 5 schemes, data sources, admin user, and optional live collection."""
    now = datetime.now(timezone.utc)

    # 1. Districts
    existing_dists = {d.name: d for d in db.query(District).all()}
    for name, code, hq, lat, lng in TELANGANA_DISTRICTS:
        if name not in existing_dists:
            db.add(
                District(
                    name=name,
                    normalized_name=normalize_text(name),
                    code=code,
                    headquarters=hq,
                    latitude=lat,
                    longitude=lng,
                )
            )
    db.flush()

    # 2. Schemes
    schemes_map = {s.code: s for s in db.query(Scheme).all()}
    for sc in OFFICIAL_SCHEMES:
        if sc["code"] not in schemes_map:
            obj = Scheme(**sc)
            db.add(obj)
            db.flush()
            schemes_map[sc["code"]] = obj

    # 3. Data Sources
    existing_sources = {ds.name: ds for ds in db.query(DataSource).all()}
    for ds_data in DATA_SOURCES:
        if ds_data["name"] not in existing_sources:
            scheme = schemes_map.get(ds_data["scheme_code"])
            db.add(
                DataSource(
                    name=ds_data["name"],
                    scheme_id=scheme.id if scheme else None,
                    source_type=ds_data["source_type"],
                    source_url=ds_data["source_url"],
                    access_status=ds_data["access_status"],
                    robots_policy=ds_data["robots_policy"],
                    notes=ds_data["notes"],
                    is_active=True,
                )
            )
    db.flush()

    # 4. Specialties & Treatment Packages
    specs_map = {s.normalized_name: s for s in db.query(Specialty).all()}
    for scheme_code, spec_name, pkg_code, pkg_name, proc_details, max_cov in SAMPLE_PACKAGES:
        s_norm = normalize_text(spec_name)
        spec = specs_map.get(s_norm)
        if not spec:
            spec = Specialty(name=spec_name, normalized_name=s_norm, category="Clinical")
            db.add(spec)
            db.flush()
            specs_map[s_norm] = spec

        scheme = schemes_map.get(scheme_code)
        if not scheme:
            continue
        exists_pkg = (
            db.query(TreatmentPackage)
            .filter(TreatmentPackage.scheme_id == scheme.id, TreatmentPackage.package_code == pkg_code)
            .first()
        )
        if not exists_pkg:
            tr = Treatment(specialty_id=spec.id, code=pkg_code, name=pkg_name, description=proc_details)
            db.add(tr)
            db.flush()
            db.add(
                TreatmentPackage(
                    scheme_id=scheme.id,
                    specialty_id=spec.id,
                    treatment_id=tr.id,
                    package_code=pkg_code,
                    package_name=pkg_name,
                    procedure_details=proc_details,
                    max_coverage_inr=max_cov,
                    official_source_url=scheme.official_url,
                    last_verified_at=now,
                )
            )

    # 5. Default Admin User
    settings = get_settings()
    if not db.query(AdminUser).filter(AdminUser.email == settings.ADMIN_DEFAULT_EMAIL).first():
        db.add(
            AdminUser(
                email=settings.ADMIN_DEFAULT_EMAIL,
                full_name="Swasthya Telangana Administrator",
                hashed_password=hash_password(settings.ADMIN_DEFAULT_PASSWORD),
                role=AdminRole.SUPER_ADMIN,
                is_active=True,
            )
        )

    db.commit()

    # 6. Run live official collection if hospital table is empty
    if run_live_collection and db.query(Hospital).count() == 0:
        from app.agents.research_agent import research_agent

        logger.info("Hospital database empty; launching Agent 1 live official government collection...")
        summary = research_agent.run_full_refresh(db, compute_embeddings=True)
        logger.info("Initial official data collection summary: %s", summary)
