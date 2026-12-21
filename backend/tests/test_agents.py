from app.agents.discovery_agent import discovery_agent
from app.services.gemini_client import gemini_client


def test_multilingual_filter_extraction():
    f_en = discovery_agent.extract_filters("Find hospitals in Hyderabad accepting Aarogyasri for cardiac surgery")
    assert f_en.district == "Hyderabad"
    assert f_en.scheme_code == "AAROGYASRI"
    assert f_en.specialty == "Cardiology"

    f_te = discovery_agent.extract_filters("వరంగల్ లో ఆరోగ్యశ్రీ ఆసుపత్రులు చూపించు")
    assert f_te.district == "Warangal"
    assert f_te.scheme_code == "AAROGYASRI"

    f_hi = discovery_agent.extract_filters("हैदराबाद में सीजीएचएस अस्पताल दिखाओ")
    assert f_hi.district == "Hyderabad"
    assert f_hi.scheme_code == "CGHS"


def test_gemini_graceful_fallback_without_key():
    res = gemini_client.generate("system", "hello")
    assert res.mode in ("local_rag_fallback", "gemini_rag")
