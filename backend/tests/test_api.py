from app.config import get_settings


def test_health_and_stats(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    st = client.get("/api/stats")
    assert st.status_code == 200
    stats = st.json()
    assert stats["real_hospitals"] >= 1
    assert stats["verified_associations"] >= 1
    assert stats["total_schemes"] >= 5


def test_districts_and_schemes(client):
    d_res = client.get("/api/districts")
    assert d_res.status_code == 200
    districts = d_res.json()
    assert len(districts) == 33

    s_res = client.get("/api/schemes")
    assert s_res.status_code == 200
    codes = {s["code"] for s in s_res.json()}
    assert {"AAROGYASRI", "PMJAY", "CGHS", "EHS", "BHADRATHA"}.issubset(codes)

    sd = client.get("/api/schemes/aarogyasri")
    assert sd.status_code == 200
    assert sd.json()["code"] == "AAROGYASRI"


def test_hospitals_filters_detail_and_compare(client):
    r = client.get("/api/hospitals?district=Hyderabad&scheme=AAROGYASRI&page_size=5")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert data["total"] >= 1
    first_id = data["items"][0]["id"]

    # Detail endpoint
    det = client.get(f"/api/hospitals/{first_id}")
    assert det.status_code == 200
    assert det.json()["id"] == first_id
    assert len(det.json()["schemes"]) >= 1

    # Nearby geospatial filter around Hyderabad center
    near = client.get("/api/hospitals?lat=17.385&lng=78.4867&radius_km=25&sort_by=distance&page_size=5")
    assert near.status_code == 200
    assert len(near.json()["items"]) >= 1
    assert near.json()["items"][0]["distance_km"] is not None

    # Compare endpoint
    if len(data["items"]) >= 2:
        id_a, id_b = data["items"][0]["id"], data["items"][1]["id"]
        cmp_r = client.get(f"/api/hospitals/compare?ids={id_a},{id_b}")
        assert cmp_r.status_code == 200
        assert len(cmp_r.json()) == 2


def test_ai_search_multilingual(client):
    for lang, q in [
        ("en", "Find hospitals in Hyderabad accepting Aarogyasri"),
        ("te", "హైదరాబాద్‌లో ఆరోగ్యశ్రీ ఆసుపత్రులను చూపించు"),
        ("hi", "हैदराबाद में आरोग्यश्री अस्पताल दिखाओ"),
    ]:
        ai_r = client.post("/api/ai/search", json={"query": q, "language": lang, "limit": 5})
        assert ai_r.status_code == 200
        ai_data = ai_r.json()
        assert ai_data["language"] == lang
        assert ai_data["extracted_filters"]["district"] == "Hyderabad"
        assert ai_data["extracted_filters"]["scheme_code"] == "AAROGYASRI"
        assert len(ai_data["hospitals"]) >= 1


def test_verification_centre_and_admin_rbac(client):
    src_r = client.get("/api/verification/sources")
    assert src_r.status_code == 200
    assert len(src_r.json()) >= 5

    # Unauthenticated admin route must fail with 401
    unauth = client.get("/api/admin/outdated")
    assert unauth.status_code == 401

    # Submit citizen feedback
    fb = client.post(
        "/api/feedback",
        json={
            "feedback_type": "general",
            "reporter_name": "Automated Test",
            "message": "Testing citizen feedback submission.",
        },
    )
    assert fb.status_code == 201
    fb_id = fb.json()["id"]

    # Admin login
    settings = get_settings()
    login = client.post(
        "/api/admin/login",
        json={"email": settings.ADMIN_DEFAULT_EMAIL, "password": settings.ADMIN_DEFAULT_PASSWORD},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/admin/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "super_admin"

    # Admin review feedback
    rev = client.patch(
        f"/api/admin/feedback/{fb_id}",
        headers=headers,
        json={"status": "resolved", "admin_notes": "Verified by pytest"},
    )
    assert rev.status_code == 200
    assert rev.json()["status"] == "resolved"
