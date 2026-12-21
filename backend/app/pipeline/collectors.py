import hashlib
import http.cookiejar
import json
import logging
import re
import ssl
import time
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
from bs4 import BeautifulSoup
from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class RawHospitalRecord:
    hospital_name: str
    scheme_code: str
    district_name: str
    address: str
    city: Optional[str] = None
    mandal: Optional[str] = None
    hospital_type: str = "private"
    phone: Optional[str] = None
    aarogya_mithra_contact: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    nabh_accredited: bool = False
    empanelment_code: Optional[str] = None
    specialties: List[str] = field(default_factory=list)
    official_source_url: str = ""
    source_document_ref: str = ""
    evidence: str = ""
    verification_status: str = "officially_verified"
    is_delisted: bool = False


@dataclass
class CollectionResult:
    source_name: str
    scheme_code: str
    status: str  # success, partial, failed, blocked_captcha, unavailable
    records: List[RawHospitalRecord] = field(default_factory=list)
    snapshot_hash: Optional[str] = None
    error_message: Optional[str] = None
    retrieved_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


def _build_opener(referer: Optional[str] = None) -> urllib.request.OpenerDirector:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cj),
        urllib.request.HTTPSHandler(context=ctx),
    )
    headers = [
        ("User-Agent", "SwasthyaTelangana-DataCollector/1.0 (+https://github.com/Nuka-Preetham/swasthya-telangana)"),
    ]
    if referer:
        headers.append(("Referer", referer))
    opener.addheaders = headers
    return opener


def _parse_specialties_tilde_or_comma(raw: str) -> List[str]:
    if not raw:
        return []
    parts = re.split(r"[~|,;]", raw)
    cleaned: List[str] = []
    for p in parts:
        item = re.sub(r"\s+", " ", p).strip()
        # Strip leading code like "S5 - Orthopedic Surgery" -> keep readable name
        item = re.sub(r"^[SM]\d+\s*-\s*", "", item, flags=re.I).strip()
        if item and len(item) > 2 and item not in cleaned:
            cleaned.append(item)
    return cleaned


def _extract_lat_lng_from_maplink(map_link: str) -> Tuple[Optional[float], Optional[float]]:
    if not map_link:
        return None, None
    m = re.search(r"q=([-+]?\d+\.\d+)\s*,\s*([-+]?\d+\.\d+)", map_link)
    if m:
        try:
            lat, lng = float(m.group(1)), float(m.group(2))
            if 15.0 <= lat <= 20.5 and 76.5 <= lng <= 82.0:  # Telangana bounding box sanity check
                return lat, lng
        except ValueError:
            pass
    return None, None


def _extract_phone(text: str) -> Optional[str]:
    if not text:
        return None
    nums = re.findall(r"(?:\+91[\-\s]?)?[6-9]\d{9}|0\d{2,4}[\-\s]?\d{6,8}", text)
    if nums:
        return ", ".join(dict.fromkeys(nums[:3]))
    return None


def collect_aarogyasri_hospitals() -> CollectionResult:
    """
    Collect official Rajiv Aarogyasri empanelled hospitals in Telangana from
    https://www.rajivaarogyasri.telangana.gov.in/ASRI2.0/
    """
    base = "https://www.rajivaarogyasri.telangana.gov.in/ASRI2.0/"
    near_me_url = base + "publicViewsAction.do?actionVal=hospitalsNearMe"
    settings = get_settings()

    try:
        opener = _build_opener(referer=base)
        opener.open(base, timeout=20).read()
        time.sleep(settings.REQUEST_RATE_LIMIT_SECONDS)

        raw_bytes = opener.open(near_me_url, timeout=35).read()
        html = raw_bytes.decode("utf-8", errors="ignore")
        if "captcha" in html.lower() and "hospitalListorg" not in html:
            return CollectionResult(
                source_name="Rajiv Aarogyasri Official Network Directory",
                scheme_code="AAROGYASRI",
                status="blocked_captcha",
                error_message="Portal presented a CAPTCHA gate.",
            )

        m = re.search(r"var\s+hospitalListorg\s*=\s*JSON\.parse\('(.*?)'\);", html, re.S)
        if not m:
            return CollectionResult(
                source_name="Rajiv Aarogyasri Official Network Directory",
                scheme_code="AAROGYASRI",
                status="failed",
                error_message="Expected hospitalListorg JSON payload not found in official ASRI2.0 page.",
            )

        json_str = m.group(1).encode("utf-8").decode("unicode_escape", errors="ignore")
        # Fallback if direct json.loads works on raw group
        try:
            items = json.loads(m.group(1))
        except json.JSONDecodeError:
            items = json.loads(json_str)

        records: List[RawHospitalRecord] = []
        for item in items:
            name = (item.get("HOSPITALNAME") or "").strip()
            dist = (item.get("DISTRICTNAME") or "").strip()
            if not name or not dist:
                continue

            lat_raw = item.get("LATITUDE")
            lng_raw = item.get("LONGTITUDE")
            lat = float(lat_raw) if lat_raw not in (None, "", 0, "0") else None
            lng = float(lng_raw) if lng_raw not in (None, "", 0, "0") else None
            if lat is not None and not (15.0 <= lat <= 20.5):
                lat = None
            if lng is not None and not (76.5 <= lng <= 82.0):
                lng = None

            mitra = (item.get("MITRA") or "").strip() or None
            phone = _extract_phone(mitra or "")
            addr = (item.get("HOSPADDR") or "").strip()
            mandal = (item.get("MANDALNAME") or "").strip() or None
            muni = (item.get("MUNICIPALNAME") or "").strip() or None
            if not addr:
                addr = ", ".join(p for p in [mandal, muni, dist, "Telangana"] if p)

            specs = _parse_specialties_tilde_or_comma(item.get("SPECIALITY") or "")
            hosp_id = (item.get("HOSPITALID") or "").strip() or None
            htype = (item.get("HOSPITALTYPE") or "Corporate").strip()

            records.append(
                RawHospitalRecord(
                    hospital_name=name,
                    scheme_code="AAROGYASRI",
                    district_name=dist,
                    address=addr,
                    city=muni or mandal or dist,
                    mandal=mandal,
                    hospital_type=htype,
                    phone=phone,
                    aarogya_mithra_contact=mitra,
                    latitude=lat,
                    longitude=lng,
                    empanelment_code=hosp_id,
                    specialties=specs,
                    official_source_url=near_me_url,
                    source_document_ref=f"ASRI2.0 Network Directory ({hosp_id or 'live'})",
                    evidence=f"Listed as active {htype} network hospital under Rajiv Aarogyasri Health Care Trust (ID: {hosp_id}, District: {dist}).",
                    verification_status="officially_verified",
                )
            )

        snap_hash = hashlib.sha256(raw_bytes).hexdigest()
        return CollectionResult(
            source_name="Rajiv Aarogyasri Official Network Directory",
            scheme_code="AAROGYASRI",
            status="success",
            records=records,
            snapshot_hash=snap_hash,
        )
    except Exception as exc:
        logger.warning("Aarogyasri collection failed: %s", exc)
        return CollectionResult(
            source_name="Rajiv Aarogyasri Official Network Directory",
            scheme_code="AAROGYASRI",
            status="failed",
            error_message=str(exc),
        )


def collect_ehs_hospitals() -> CollectionResult:
    """
    Collect official Telangana Employees Health Scheme (EHS / EJHS) hospitals from
    https://ehf.telangana.gov.in/HomePage/
    """
    base = "https://ehf.telangana.gov.in/HomePage/"
    url = base + "hospitalSearch.do?actionFlag=AarogyasriHospitals&ajaxCall=N"
    settings = get_settings()

    try:
        opener = _build_opener(referer=base)
        opener.open(base, timeout=20).read()
        time.sleep(settings.REQUEST_RATE_LIMIT_SECONDS)

        raw_bytes = opener.open(url, timeout=35).read()
        html = raw_bytes.decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "lxml")

        records: List[RawHospitalRecord] = []
        for tr in soup.find_all("tr"):
            tds = tr.find_all("td")
            if len(tds) < 6:
                continue
            cells = [re.sub(r"\s+", " ", td.get_text(" ", strip=True)) for td in tds]
            # Expected: Sl.No | Hospital Name | Hospital Type | District | Mandal | Municipality | Mithra | Specialties
            if not cells[0].isdigit():
                continue
            name = cells[1].strip()
            htype = cells[2].strip() if len(cells) > 2 else "Corporate"
            dist = cells[3].strip() if len(cells) > 3 else ""
            mandal = cells[4].strip() if len(cells) > 4 else ""
            muni = cells[5].strip() if len(cells) > 5 else ""
            mitra = cells[6].strip() if len(cells) > 6 else ""
            specs_raw = cells[7].strip() if len(cells) > 7 else ""
            if not name or not dist:
                continue

            addr = ", ".join(p for p in [mandal, muni, dist, "Telangana"] if p)
            specs = _parse_specialties_tilde_or_comma(specs_raw)
            phone = _extract_phone(mitra)

            records.append(
                RawHospitalRecord(
                    hospital_name=name,
                    scheme_code="EHS",
                    district_name=dist,
                    address=addr,
                    city=muni or mandal or dist,
                    mandal=mandal or None,
                    hospital_type=htype,
                    phone=phone,
                    aarogya_mithra_contact=mitra or None,
                    specialties=specs,
                    official_source_url=url,
                    source_document_ref="EHF Telangana EHS Empanelled Hospitals Directory",
                    evidence=f"Listed in official Telangana Employees & Journalists Health Scheme (EHS) directory (District: {dist}, Type: {htype}).",
                    verification_status="officially_verified",
                )
            )

        snap_hash = hashlib.sha256(raw_bytes).hexdigest()
        return CollectionResult(
            source_name="Telangana Employees Health Scheme (EHS) Directory",
            scheme_code="EHS",
            status="success" if records else "failed",
            records=records,
            snapshot_hash=snap_hash,
            error_message=None if records else "No EHS table rows parsed.",
        )
    except Exception as exc:
        logger.warning("EHS collection failed: %s", exc)
        return CollectionResult(
            source_name="Telangana Employees Health Scheme (EHS) Directory",
            scheme_code="EHS",
            status="failed",
            error_message=str(exc),
        )


def collect_cghs_telangana_hospitals() -> CollectionResult:
    """
    Collect official CGHS empanelled hospitals in Telangana (stateCode=36) from
    https://cghs.mohfw.gov.in/
    """
    url = (
        "https://cghs.mohfw.gov.in/AHIMSG5/hislogin/getEmpanelledHospitalsLgnFtr"
        "?stateCode=36&cityCode=&status=&tier=&category="
    )
    try:
        opener = _build_opener(referer="https://cghs.mohfw.gov.in/AHIMSG5/hissso/Login")
        raw_bytes = opener.open(url, timeout=30).read()
        payload = json.loads(raw_bytes.decode("utf-8", errors="ignore"))
        items = payload.get("hospitalList") or []

        records: List[RawHospitalRecord] = []
        for item in items:
            name = (item.get("hospitalName") or "").strip()
            if not name:
                continue
            city_state = (item.get("cityState") or "Hyderabad, Telangana").strip()
            city = city_state.split(",")[0].strip()
            address = (item.get("address") or f"{city}, Telangana").strip()
            lat, lng = _extract_lat_lng_from_maplink(item.get("mapLink") or "")
            specs = _parse_specialties_tilde_or_comma(item.get("specialities") or "")
            status_name = (item.get("statusName") or "").strip()
            is_delisted = "de-empanel" in status_name.lower() or "suspend" in status_name.lower()
            v_status = "outdated" if is_delisted else "officially_verified"
            nabh = "nabh" in (item.get("hospCategory") or "").lower()
            hfr_id = (item.get("hfrId") or "").strip() or None

            records.append(
                RawHospitalRecord(
                    hospital_name=name,
                    scheme_code="CGHS",
                    district_name=city,
                    address=address,
                    city=city,
                    hospital_type="diagnostic" if "scan" in name.lower() or "lab" in name.lower() or "diagnostic" in name.lower() else "private",
                    phone=(item.get("contactNo") or "").strip() or None,
                    latitude=lat,
                    longitude=lng,
                    nabh_accredited=nabh,
                    empanelment_code=hfr_id,
                    specialties=specs,
                    official_source_url="https://cghs.mohfw.gov.in/",
                    source_document_ref=f"CGHS MoHFW Empanelled Directory (HFR: {hfr_id or 'N/A'})",
                    evidence=f"CGHS official JSON feed status='{status_name}', category='{item.get('hospCategory')}', validity='{item.get('validityStart')}' to '{item.get('validityEnd')}'.",
                    verification_status=v_status,
                    is_delisted=is_delisted,
                )
            )

        snap_hash = hashlib.sha256(raw_bytes).hexdigest()
        return CollectionResult(
            source_name="CGHS Ministry of Health & Family Welfare Portal",
            scheme_code="CGHS",
            status="success",
            records=records,
            snapshot_hash=snap_hash,
        )
    except Exception as exc:
        logger.warning("CGHS collection failed: %s", exc)
        return CollectionResult(
            source_name="CGHS Ministry of Health & Family Welfare Portal",
            scheme_code="CGHS",
            status="failed",
            error_message=str(exc),
        )


def check_pmjay_portal_status() -> CollectionResult:
    """
    Respectful check of NHA PM-JAY portal. Never bypasses CAPTCHA.
    """
    url = "https://hospitals.pmjay.gov.in/Search/empnlWorkFlow.htm?actionFlag=ViewRegisteredHosptlsNew"
    try:
        opener = _build_opener()
        html = opener.open(url, timeout=20).read().decode("utf-8", errors="ignore")
        if "captcha" in html.lower():
            return CollectionResult(
                source_name="NHA Ayushman Bharat PM-JAY Hospital Portal",
                scheme_code="PMJAY",
                status="blocked_captcha",
                error_message=(
                    "Official PM-JAY HEM search portal is protected by a CAPTCHA challenge. "
                    "Automated scraping skipped per compliance policy; use official portal directly or admin-verified imports."
                ),
            )
        return CollectionResult(
            source_name="NHA Ayushman Bharat PM-JAY Hospital Portal",
            scheme_code="PMJAY",
            status="unavailable",
            error_message="No machine-readable open dataset exposed without interactive search.",
        )
    except Exception as exc:
        return CollectionResult(
            source_name="NHA Ayushman Bharat PM-JAY Hospital Portal",
            scheme_code="PMJAY",
            status="failed",
            error_message=str(exc),
        )


@dataclass
class RawPackageRecord:
    scheme_code: str
    package_code: str
    package_name: str
    procedure_details: str
    max_coverage_inr: Optional[int]
    official_source_url: str


def collect_ehs_package_pdf(max_pages: int = 12) -> List[RawPackageRecord]:
    """
    Download and locally extract official Telangana EHS package tariffs from
    EHS-20-12-14.pdf using pypdf (zero paid APIs).
    """
    from app.pipeline.extractors import extract_text_from_pdf_bytes, save_raw_snapshot

    base = "https://ehf.telangana.gov.in/HomePage/"
    pdf_url = (
        base
        + "reportsAction.do?actionFlag=openAttachHome&fromPage=HomePage&attachMode=inline&filepath=EHS-20-12-14.pdf"
    )
    records: List[RawPackageRecord] = []
    try:
        opener = _build_opener(referer=base)
        opener.open(base, timeout=20).read()
        raw_bytes = opener.open(pdf_url, timeout=30).read()
        if not raw_bytes.startswith(b"%PDF"):
            return []
        save_raw_snapshot("EHS-20-12-14.pdf", raw_bytes)
        pages = extract_text_from_pdf_bytes(raw_bytes, max_pages=max_pages)
        seen_codes = set()
        for page_text in pages:
            for line in page_text.splitlines():
                clean = re.sub(r"\s+", " ", line).strip()
                # Match typical Telangana Aarogyasri/EHS package lines e.g. "S1.1.1  Appendicectomy  15000" or "M2.1 ..."
                m = re.match(r"^([SM]\d+(?:\.\d+){1,3})\s+(.{6,140}?)\s+(\d{3,7})(?:\.\d+)?$", clean)
                if m:
                    code, name, amount_str = m.group(1), m.group(2).strip(" -:"), int(m.group(3))
                    if code not in seen_codes and 500 <= amount_str <= 5000000:
                        seen_codes.add(code)
                        records.append(
                            RawPackageRecord(
                                scheme_code="EHS",
                                package_code=code,
                                package_name=name[:280],
                                procedure_details=f"Extracted from official EHS Package Prices PDF ({code})",
                                max_coverage_inr=amount_str,
                                official_source_url=pdf_url,
                            )
                        )
        logger.info("Extracted %d treatment packages from official EHS PDF.", len(records))
    except Exception as exc:
        logger.warning("EHS PDF package extraction skipped/failed: %s", exc)
    return records[:80]

