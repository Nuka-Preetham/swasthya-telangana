from app.services.deduplication import (
    canonicalize_district,
    is_duplicate_hospital,
    normalize_hospital_name,
    normalize_hospital_type,
)
from app.pipeline.extractors import (
    extract_from_csv_bytes,
    extract_from_json_bytes,
    extract_tables_from_html,
)


def test_district_canonicalization():
    assert canonicalize_district("Jangoan") == "Jangaon"
    assert canonicalize_district("Jagitial") == "Jagtial"
    assert canonicalize_district("Kumuram Bheem Asifabad") == "Komaram Bheem Asifabad"
    assert canonicalize_district("Rangareddy") == "Ranga Reddy"
    assert canonicalize_district("Warangal Urban") == "Hanumakonda"


def test_duplicate_detection_cross_scheme():
    dup, score = is_duplicate_hospital(
        "Yashoda Hospitals Pvt Ltd",
        "Raj Bhavan Road, Somajiguda, Hyderabad",
        "Hyderabad",
        "Yashoda Super Speciality Hospital",
        "Somajiguda, Hyderabad, Telangana",
        "Hyderabad",
    )
    assert dup is True
    assert score >= 80.0

    not_dup, _ = is_duplicate_hospital(
        "KIMS Hospital",
        "Minister Road, Secunderabad",
        "Hyderabad",
        "Care Hospital",
        "Banjara Hills, Hyderabad",
        "Hyderabad",
    )
    assert not_dup is False


def test_normalization_helpers():
    assert normalize_hospital_name("Apollo Hospitals Enterprise Ltd.") == "apollo"
    assert normalize_hospital_type("Government", "Area Hospital") == "government"
    assert normalize_hospital_type("Corporate", "NIMS Hyderabad") == "government"


def test_multi_format_extractors():
    csv_rows = extract_from_csv_bytes(b"name,district\nGandhi Hospital,Hyderabad\n")
    assert len(csv_rows) == 1
    assert csv_rows[0]["name"] == "Gandhi Hospital"

    json_rows = extract_from_json_bytes(b'{"hospitalList": [{"hospitalName": "NIMS"}]}')
    assert len(json_rows) == 1
    assert json_rows[0]["hospitalName"] == "NIMS"

    html_rows = extract_tables_from_html("<table><tr><td>1</td><td>MGM Hospital</td></tr></table>")
    assert html_rows == [["1", "MGM Hospital"]]
