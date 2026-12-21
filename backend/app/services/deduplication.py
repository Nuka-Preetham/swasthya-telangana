import re
from typing import Dict, Optional, Tuple
from rapidfuzz import fuzz

# Canonical 33 Districts of Telangana with common spelling variants from government portals
DISTRICT_ALIASES: Dict[str, str] = {
    "adilabad": "Adilabad",
    "bhadradri kothagudem": "Bhadradri Kothagudem",
    "bhadradri": "Bhadradri Kothagudem",
    "kothagudem": "Bhadradri Kothagudem",
    "hanumakonda": "Hanumakonda",
    "hanamkonda": "Hanumakonda",
    "warangal urban": "Hanumakonda",
    "hyderabad": "Hyderabad",
    "jagtial": "Jagtial",
    "jagitial": "Jagtial",
    "jangaon": "Jangaon",
    "jangoan": "Jangaon",
    "jayashankar bhupalpally": "Jayashankar Bhupalpally",
    "jayashankar bhupalapally": "Jayashankar Bhupalpally",
    "bhupalpally": "Jayashankar Bhupalpally",
    "bhupalapally": "Jayashankar Bhupalpally",
    "jogulamba gadwal": "Jogulamba Gadwal",
    "gadwal": "Jogulamba Gadwal",
    "kamareddy": "Kamareddy",
    "karimnagar": "Karimnagar",
    "khammam": "Khammam",
    "komaram bheem asifabad": "Komaram Bheem Asifabad",
    "kumuram bheem asifabad": "Komaram Bheem Asifabad",
    "asifabad": "Komaram Bheem Asifabad",
    "mahabubabad": "Mahabubabad",
    "mahabubnagar": "Mahabubnagar",
    "mahbubnagar": "Mahabubnagar",
    "mancherial": "Mancherial",
    "medak": "Medak",
    "medchal malkajgiri": "Medchal-Malkajgiri",
    "medchal-malkajgiri": "Medchal-Malkajgiri",
    "medchal": "Medchal-Malkajgiri",
    "malkajgiri": "Medchal-Malkajgiri",
    "mulugu": "Mulugu",
    "nagarkurnool": "Nagarkurnool",
    "nalgonda": "Nalgonda",
    "narayanpet": "Narayanpet",
    "nirmal": "Nirmal",
    "nizamabad": "Nizamabad",
    "peddapalli": "Peddapalli",
    "rajanna sircilla": "Rajanna Sircilla",
    "sircilla": "Rajanna Sircilla",
    "ranga reddy": "Ranga Reddy",
    "rangareddy": "Ranga Reddy",
    "sangareddy": "Sangareddy",
    "siddipet": "Siddipet",
    "suryapet": "Suryapet",
    "vikarabad": "Vikarabad",
    "wanaparthy": "Wanaparthy",
    "warangal": "Warangal",
    "warangal rural": "Warangal",
    "yadadri bhuvanagiri": "Yadadri Bhuvanagiri",
    "bhongir": "Yadadri Bhuvanagiri",
    "bhuvanagiri": "Yadadri Bhuvanagiri",
}

LEGAL_SUFFIXES = (
    "private limited",
    "pvt ltd",
    "pvt. ltd.",
    "limited",
    "ltd",
    "enterprise",
    "enterprises",
    "unit of",
    "a unit of",
    "multispeciality",
    "multi speciality",
    "multi-speciality",
    "multispecialty",
    "super speciality",
    "super-speciality",
    "superspeciality",
    "super specialty",
    "hospital and research institute",
    "hospital & research institute",
    "hospitals",
    "hospital",
    "medical centre",
    "medical center",
    "healthcare",
    "health care",
    "diagnostics",
    "diagnostic centre",
)


def normalize_text(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9\s]", " ", (value or "").lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def normalize_hospital_name(name: str) -> str:
    text = normalize_text(name)
    # Remove parenthetical branch markers for core comparison if trailing, or keep clean tokens
    for suffix in LEGAL_SUFFIXES:
        text = re.sub(rf"\b{re.escape(suffix)}\b", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_address(address: str) -> str:
    text = normalize_text(address)
    text = re.sub(r"\b(telangana|tg|ts|india|road|rd|street|st|lane|ln|near|opp|opposite)\b", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def canonicalize_district(raw_district: str) -> Optional[str]:
    norm = normalize_text(raw_district)
    if norm in DISTRICT_ALIASES:
        return DISTRICT_ALIASES[norm]
    # Fuzzy fallback against canonical names
    best_match = None
    best_score = 0
    for alias, canonical in DISTRICT_ALIASES.items():
        score = fuzz.ratio(norm, alias)
        if score > best_score and score >= 82:
            best_score = score
            best_match = canonical
    return best_match


def normalize_hospital_type(raw_type: str, hospital_name: str = "") -> str:
    val = (raw_type or "").lower()
    name_l = (hospital_name or "").lower()
    if any(k in val for k in ("govt", "government", "public", "state", "dh", "chc", "phc", "area hospital", "teaching")):
        return "government"
    if any(k in name_l for k in ("govt ", "government ", "area hospital", "district hospital", "osmania general", "gandhi hospital", "nims", "mnj ", "niloufer", "kakatiya medical", "mgm hospital")):
        return "government"
    if any(k in val for k in ("diag", "scan", "lab", "imaging", "pathology")):
        return "diagnostic"
    if any(k in val for k in ("trust", "charitable", "ngo", "mission")):
        return "trust"
    return "private"


def is_duplicate_hospital(
    name_a: str,
    addr_a: str,
    district_a: str,
    name_b: str,
    addr_b: str,
    district_b: str,
) -> Tuple[bool, float]:
    """
    Detect whether two hospital records from different schemes represent the same physical facility.
    Returns (is_duplicate, confidence_score).
    """
    da = canonicalize_district(district_a) or normalize_text(district_a)
    db = canonicalize_district(district_b) or normalize_text(district_b)
    # Hyderabad / Rangareddy / Medchal-Malkajgiri metro overlap is common in CGHS vs Aarogyasri
    metro_districts = {"Hyderabad", "Ranga Reddy", "Medchal-Malkajgiri"}
    same_region = da == db or (da in metro_districts and db in metro_districts)
    if not same_region:
        return False, 0.0

    na = normalize_hospital_name(name_a)
    nb = normalize_hospital_name(name_b)
    if not na or not nb:
        return False, 0.0

    if na == nb:
        # Exact normalized name match in same district/metro; check branch conflict if address differs wildly
        addr_score = fuzz.token_set_ratio(normalize_address(addr_a), normalize_address(addr_b))
        if da == db and addr_score >= 45:
            return True, 96.0
        if addr_score >= 65:
            return True, 92.0

    name_score = fuzz.token_set_ratio(na, nb)
    name_sort = fuzz.token_sort_ratio(na, nb)
    addr_score = fuzz.token_set_ratio(normalize_address(addr_a), normalize_address(addr_b))

    if name_sort >= 90 and (da == db or addr_score >= 55):
        return True, float(name_sort)
    if name_score >= 86 and addr_score >= 65:
        return True, round(0.6 * name_score + 0.4 * addr_score, 1)
    return False, round(0.7 * name_score + 0.3 * addr_score, 1)
