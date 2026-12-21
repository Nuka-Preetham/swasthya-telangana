import json
import re
from typing import Dict, List, Optional, Tuple
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.models.entities import (
    District,
    Hospital,
    HospitalScheme,
    HospitalSpecialty,
    HospitalType,
    Scheme,
    Specialty,
    VerificationStatus,
)
from app.schemas.api import (
    AIExtractedFilters,
    AISearchResponse,
    HospitalSchemeOut,
    HospitalSummaryOut,
    SpecialtyOut,
)
from app.config import get_settings
from app.services.deduplication import DISTRICT_ALIASES, normalize_text
from app.services.embeddings import embed_text
from app.services.gemini_client import gemini_client

# Multilingual keyword mappings (English, Telugu, Hindi) -> Canonical concepts
SCHEME_KEYWORDS: Dict[str, List[str]] = {
    "AAROGYASRI": ["aarogyasri", "arogyasri", "rajiv aarogyasri", "ఆరోగ్యశ్రీ", "రాజీవ్ ఆరోగ్యశ్రీ", "आरोग्यश्री"],
    "PMJAY": ["pmjay", "pm-jay", "pm jay", "ayushman", "ayushman bharat", "ఆయుష్మాన్", "ఆయుష్మాన్ భారత్", "आयुष्मान", "पीएमजेएवाई"],
    "CGHS": ["cghs", "central government health", "సిజిహెచ్ఎస్", "सीजीएचएस"],
    "EHS": ["ehs", "nehs", "ejhs", "employees health scheme", "employee health", "ఇహెచ్ఎస్", "ఉద్యోగుల ఆరోగ్య", "ईएचएस"],
    "BHADRATHA": ["bhadratha", "aarogya bhadratha", "police", "ఆరోగ్య భద్రత", "आरोग्य भद्रता"],
}

SPECIALTY_KEYWORDS: Dict[str, List[str]] = {
    "Cardiology": ["cardiac", "heart", "cardiology", "cardiothoracic", "గుండె", "కార్డియాలజీ", "हृदय", "दिल", "कार्डियोलॉजी"],
    "Orthopedic": ["ortho", "orthopedic", "orthopaedic", "bone", "fracture", "joint", "ఎముకల", "ఆర్థోపెడిక్", "हड्डी", "आर्थोपेडिक"],
    "Oncology": ["cancer", "oncology", "tumor", "chemotherapy", "radiation", "క్యాన్సర్", "ఆంకాలజీ", "कैंसर", "ऑन्कोलॉजी"],
    "Nephrology": ["kidney", "renal", "dialysis", "nephrology", "కిడ్నీ", "డయాలసిస్", "నెఫ్రాలజీ", "किडनी", "डायलिसिस", "नेफ्रोलॉजी"],
    "Neurosurgery": ["brain", "neuro", "neurosurgery", "neurology", "stroke", "మెదడు", "న్యూరో", "मस्तिष्क", "न्यूरो"],
    "Ophthalmology": ["eye", "ophthalmology", "cataract", "vision", "కంటి", "నేత్ర", "आंख", "नेत्र"],
    "Gynaecology": ["maternity", "gynaecology", "gynecology", "obstetrics", "pregnancy", "delivery", "ప్రసూతి", "గైనకాలజీ", "प्रसूति", "स्त्री रोग"],
    "Pediatrics": ["child", "pediatric", "paediatric", "neonatal", "పిల్లల", "పీడియాట్రిక్", "बच्चों", "बाल रोग"],
    "General Surgery": ["surgery", "general surgery", "appendicitis", "hernia", "శస్త్రచికిత్స", "सर्जरी"],
    "General Medicine": ["general medicine", "fever", "physician", "icu", "సాధారణ వైద్యం", "सामान्य चिकित्सा"],
    "Urology": ["urology", "genito urinary", "prostate", "stone", "మూత్రపిండ", "यूरोलॉजी"],
    "ENT": ["ent", "ear", "nose", "throat", "చెవి", "ముక్కు", "గొంతు", "कान", "नाक", "गला"],
}

TELUGU_HINDI_DISTRICTS: Dict[str, str] = {
    "హైదరాబాద్": "Hyderabad",
    "వరంగల్": "Warangal",
    "హనుమకొండ": "Hanumakonda",
    "కరీంనగర్": "Karimnagar",
    "ఖమ్మం": "Khammam",
    "నిజామాబాద్": "Nizamabad",
    "నల్గొండ": "Nalgonda",
    "మహబూబ్ నగర్": "Mahabubnagar",
    "రంగారెడ్డి": "Ranga Reddy",
    "మేడ్చల్": "Medchal-Malkajgiri",
    "సంగారెడ్డి": "Sangareddy",
    "సిద్దిపేట": "Siddipet",
    "ఆదిలాబాద్": "Adilabad",
    "సూర్యాపేట": "Suryapet",
    "మెదక్": "Medak",
    "మంచిర్యాల": "Mancherial",
    "నిర్మల్": "Nirmal",
    "జగిత్యాల": "Jagtial",
    "हैदराबाद": "Hyderabad",
    "वारंगल": "Warangal",
    "हनुमकोंडा": "Hanumakonda",
    "करीमनगर": "Karimnagar",
    "खम्मम": "Khammam",
    "निजामाबाद": "Nizamabad",
    "नलगोंडा": "Nalgonda",
    "महबूबनगर": "Mahabubnagar",
    "रंगारेड्डी": "Ranga Reddy",
    "सूर्यापेट": "Suryapet",
}

DISCLAIMER_TEXT = {
    "en": (
        "Important Notice: Hospital empanelment does not guarantee cashless coverage for every medical procedure. "
        "Eligibility depends on your active scheme card, family income/service category, and specific treatment package pre-authorization. "
        "Always confirm at the hospital's Aarogya Mithra / helpdesk or official state helpline (104 / 14555) before admission. "
        "This assistant does not provide medical diagnoses."
    ),
    "te": (
        "ముఖ్య గమనిక: ఆసుపత్రి ఎంప్యానెల్‌మెంట్ ప్రతి చికిత్సకు ఉచిత కవరేజీని హామీ ఇవ్వదు. "
        "అర్హత మీ పథకం కార్డు మరియు ప్యాకేజీ అనుమతిపై ఆధారపడి ఉంటుంది. అడ్మిషన్‌కు ముందు ఆసుపత్రి ఆరోగ్య మిత్ర లేదా 104 / 14555 హెల్ప్‌లైన్‌లో నిర్ధారించుకోండి."
    ),
    "hi": (
        "महत्वपूर्ण सूचना: अस्पताल का पैनल में होना हर चिकित्सा प्रक्रिया के कैशलेस कवर की गारंटी नहीं देता है। "
        "पात्रता आपके सक्रिय योजना कार्ड और पैकेज पूर्व-अनुमोदन पर निर्भर करती है। भर्ती से पहले अस्पताल के आरोग्य मित्र या हेल्पलाइन (104 / 14555) से पुष्टि करें।"
    ),
}


class HealthcareDiscoveryAgent:
    """
    Agent 2: Citizen Healthcare Discovery Agent.
    Uses a strictly READ-ONLY database session. Extracts structured intent from
    English, Telugu, or Hindi queries, performs hybrid PostgreSQL + pgvector RAG,
    and returns strictly source-backed hospital records without fabricating data.
    """

    def extract_filters(self, query: str) -> AIExtractedFilters:
        q_lower = query.lower()

        # 1. Detect scheme
        detected_scheme: Optional[str] = None
        for code, kws in SCHEME_KEYWORDS.items():
            if any(k in q_lower or k in query for k in kws):
                detected_scheme = code
                break

        # 2. Detect district (English aliases + Telugu/Hindi scripts)
        detected_district: Optional[str] = None
        for token, canon in TELUGU_HINDI_DISTRICTS.items():
            if token in query:
                detected_district = canon
                break
        if not detected_district:
            norm_q = normalize_text(query)
            # Match longest district alias first
            for alias in sorted(DISTRICT_ALIASES.keys(), key=len, reverse=True):
                if re.search(rf"\b{re.escape(alias)}\b", norm_q):
                    detected_district = DISTRICT_ALIASES[alias]
                    break

        # 3. Detect specialty
        detected_specialty: Optional[str] = None
        for spec_name, kws in SPECIALTY_KEYWORDS.items():
            if any(k in q_lower or k in query for k in kws):
                detected_specialty = spec_name
                break

        # 4. Detect hospital type
        detected_type: Optional[str] = None
        if any(k in q_lower or k in query for k in ("government hospital", "govt hospital", "public hospital", "ప్రభుత్వ ఆసుపత్రి", "सरकारी अस्पताल")):
            detected_type = "government"
        elif any(k in q_lower or k in query for k in ("private hospital", "corporate hospital", "ప్రైవేట్", "निजी अस्पताल")):
            detected_type = "private"

        # 5. Intent
        intent = "hospital_discovery"
        if any(k in q_lower for k in ("multiple", "more than one", "both", "all schemes")):
            intent = "multi_scheme_hospitals"
        elif any(k in q_lower for k in ("eligible", "eligibility", "documents", "how to apply", "coverage")):
            intent = "scheme_information"

        return AIExtractedFilters(
            district=detected_district,
            scheme_code=detected_scheme,
            specialty=detected_specialty,
            hospital_type=detected_type,
            intent=intent,
        )

    def retrieve_hospitals(
        self,
        db: Session,
        query: str,
        filters: AIExtractedFilters,
        limit: int = 8,
        include_pending: bool = True,
    ) -> List[Tuple[Hospital, str]]:
        q = (
            db.query(Hospital)
            .options(
                joinedload(Hospital.district),
                joinedload(Hospital.hospital_schemes).joinedload(HospitalScheme.scheme),
                joinedload(Hospital.hospital_specialties).joinedload(HospitalSpecialty.specialty),
            )
            .filter(Hospital.is_demo.is_(False))
        )

        if filters.district:
            q = q.join(District, Hospital.district_id == District.id).filter(
                District.name == filters.district
            )

        if filters.hospital_type:
            q = q.filter(Hospital.hospital_type == HospitalType(filters.hospital_type))

        if filters.scheme_code:
            allowed_statuses = [VerificationStatus.OFFICIALLY_VERIFIED]
            if include_pending:
                allowed_statuses.append(VerificationStatus.VERIFICATION_PENDING)
            q = (
                q.join(HospitalScheme, Hospital.id == HospitalScheme.hospital_id)
                .join(Scheme, HospitalScheme.scheme_id == Scheme.id)
                .filter(
                    Scheme.code == filters.scheme_code,
                    HospitalScheme.verification_status.in_(allowed_statuses),
                    HospitalScheme.is_delisted.is_(False),
                )
            )

        if filters.specialty:
            q = (
                q.join(HospitalSpecialty, Hospital.id == HospitalSpecialty.hospital_id)
                .join(Specialty, HospitalSpecialty.specialty_id == Specialty.id)
                .filter(Specialty.name.ilike(f"%{filters.specialty}%"))
            )

        if filters.intent == "multi_scheme_hospitals":
            multi_subq = (
                db.query(HospitalScheme.hospital_id)
                .filter(HospitalScheme.verification_status == VerificationStatus.OFFICIALLY_VERIFIED)
                .group_by(HospitalScheme.hospital_id)
                .having(func.count(HospitalScheme.scheme_id) >= 2)
                .subquery()
            )
            q = q.filter(Hospital.id.in_(multi_subq))

        candidates = q.distinct().limit(80).all()

        # If strict filters yielded nothing, try broader vector/text search only when query has meaningful terms
        if not candidates and not (filters.district and filters.scheme_code):
            allow_load = get_settings().APP_ENV != "test"
            q_vec = embed_text(query, allow_model_load=allow_load)
            candidates = (
                db.query(Hospital)
                .options(
                    joinedload(Hospital.district),
                    joinedload(Hospital.hospital_schemes).joinedload(HospitalScheme.scheme),
                    joinedload(Hospital.hospital_specialties).joinedload(HospitalSpecialty.specialty),
                )
                .filter(Hospital.is_demo.is_(False), Hospital.embedding.isnot(None))
                .order_by(Hospital.embedding.cosine_distance(q_vec))
                .limit(limit)
                .all()
            )

        # Rank candidates by verified scheme count + NABH + semantic relevance
        q_tokens = set(normalize_text(query).split())
        scored: List[Tuple[float, Hospital, str]] = []
        for h in candidates:
            verified_count = sum(
                1 for hs in h.hospital_schemes if hs.verification_status == VerificationStatus.OFFICIALLY_VERIFIED
            )
            score = verified_count * 3.0 + (1.5 if h.nabh_accredited else 0.0)
            h_text = normalize_text(f"{h.canonical_name} {h.address} {h.city or ''}")
            overlap = sum(1 for t in q_tokens if len(t) > 2 and t in h_text)
            score += overlap * 1.2

            reasons = []
            if filters.district and h.district and h.district.name == filters.district:
                reasons.append(f"Located in {h.district.name}")
            if filters.scheme_code:
                matched_hs = next((hs for hs in h.hospital_schemes if hs.scheme.code == filters.scheme_code), None)
                if matched_hs:
                    reasons.append(
                        f"{matched_hs.scheme.name} ({matched_hs.verification_status.value.replace('_', ' ')})"
                    )
            elif verified_count:
                reasons.append(f"{verified_count} officially verified scheme(s)")
            if filters.specialty:
                reasons.append(f"Lists {filters.specialty} specialty")
            if h.nabh_accredited:
                reasons.append("NABH accredited")

            scored.append((score, h, "; ".join(reasons) or "Matched query context"))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [(h, reason) for _, h, reason in scored[:limit]]

    def serialize_hospital(self, h: Hospital, match_reason: Optional[str] = None) -> HospitalSummaryOut:
        return HospitalSummaryOut(
            id=h.id,
            canonical_name=h.canonical_name,
            hospital_type=h.hospital_type.value,
            address=h.address,
            city=h.city,
            mandal=h.mandal,
            pincode=h.pincode,
            district_id=h.district_id,
            district_name=h.district.name if h.district else "",
            phone=h.phone,
            aarogya_mithra_contact=h.aarogya_mithra_contact,
            latitude=h.latitude,
            longitude=h.longitude,
            nabh_accredited=h.nabh_accredited,
            is_demo=h.is_demo,
            match_reason=match_reason,
            schemes=[
                HospitalSchemeOut(
                    id=hs.id,
                    scheme_id=hs.scheme_id,
                    scheme_code=hs.scheme.code,
                    scheme_name=hs.scheme.name,
                    scheme_slug=hs.scheme.slug,
                    empanelment_code=hs.empanelment_code,
                    official_source_url=hs.official_source_url,
                    source_document_ref=hs.source_document_ref,
                    retrieved_at=hs.retrieved_at,
                    last_verified_at=hs.last_verified_at,
                    verification_status=hs.verification_status.value,
                    evidence=hs.evidence,
                    is_delisted=hs.is_delisted,
                )
                for hs in h.hospital_schemes
            ],
            specialties=[
                SpecialtyOut(
                    id=hspec.specialty.id,
                    code=hspec.specialty.code,
                    name=hspec.specialty.name,
                    category=hspec.specialty.category,
                )
                for hspec in h.hospital_specialties[:12]
                if hspec.specialty
            ],
        )

    def answer_query(
        self,
        db: Session,
        query: str,
        language: str = "en",
        limit: int = 8,
        include_pending: bool = True,
    ) -> AISearchResponse:
        filters = self.extract_filters(query)
        matched = self.retrieve_hospitals(
            db=db,
            query=query,
            filters=filters,
            limit=limit,
            include_pending=include_pending,
        )
        hospital_cards = [self.serialize_hospital(h, reason) for h, reason in matched]

        sources = sorted(
            {
                hs.official_source_url
                for card in hospital_cards
                for hs in card.schemes
                if hs.official_source_url
            }
        )

        # Build strictly grounded RAG context
        lang_label = {"en": "English", "te": "Telugu (తెలుగు)", "hi": "Hindi (हिन्दी)"}.get(language, "English")

        if not hospital_cards:
            fallback_msg = {
                "en": (
                    f"No officially verified hospital records matched your exact filters "
                    f"(District: {filters.district or 'Any'}, Scheme: {filters.scheme_code or 'Any'}, "
                    f"Specialty: {filters.specialty or 'Any'}). Try broadening your district or scheme filter, "
                    f"or verify directly on the official portal / state helpline 104."
                ),
                "te": (
                    f"మీరు అడిగిన వివరాలకు సరిపోయే ధృవీకరించబడిన ఆసుపత్రులు ప్రస్తుతం డేటాబేస్‌లో కనుగొనబడలేదు "
                    f"(జిల్లా: {filters.district or 'అన్నీ'}, పథకం: {filters.scheme_code or 'అన్నీ'}). దయచేసి ఫిల్టర్లను మార్చి ప్రయత్నించండి లేదా 104కు కాల్ చేయండి."
                ),
                "hi": (
                    f"आपके फ़िल्टर के अनुरूप कोई आधिकारिक रूप से सत्यापित अस्पताल रिकॉर्ड नहीं मिला "
                    f"(जिला: {filters.district or 'कोई भी'}, योजना: {filters.scheme_code or 'कोई भी'})। कृपया फ़िल्टर बदलकर पुनः प्रयास करें या 104 पर कॉल करें।"
                ),
            }[language]
            return AISearchResponse(
                query=query,
                language=language,
                answer=fallback_msg,
                ai_mode="local_rag_fallback",
                quota_notice=None,
                disclaimer=DISCLAIMER_TEXT[language],
                extracted_filters=filters,
                hospitals=[],
                follow_up_suggestions=[
                    "Find hospitals in Hyderabad accepting Aarogyasri",
                    "Which hospitals in Telangana accept multiple government schemes?",
                    "Show government hospitals accepting EHS",
                ],
                sources=[],
            )

        rag_context = [
            {
                "name": c.canonical_name,
                "type": c.hospital_type,
                "district": c.district_name,
                "address": c.address,
                "phone": c.phone,
                "schemes": [
                    {
                        "code": s.scheme_code,
                        "status": s.verification_status,
                        "source": s.official_source_url,
                    }
                    for s in c.schemes
                ],
                "specialties": [sp.name for sp in c.specialties[:6]],
            }
            for c in hospital_cards
        ]

        system_prompt = (
            "You are the Swasthya Telangana Healthcare Discovery Assistant. "
            "RULES: "
            "1. Only mention hospitals, schemes, specialties, and verification statuses explicitly present in the provided JSON context. "
            "2. NEVER invent hospitals, phone numbers, or scheme acceptances. "
            "3. NEVER provide medical diagnoses or clinical advice. "
            "4. Distinguish scheme empanelment from individual treatment package approval. "
            "5. If a record has verification_pending or outdated status, explicitly note the uncertainty. "
            f"6. Respond concisely and clearly in {lang_label}."
        )
        user_prompt = (
            f"Citizen Query: {query}\n"
            f"Extracted Filters: {filters.model_dump_json()}\n"
            f"Verified Database Context:\n{json.dumps(rag_context, ensure_ascii=False)}"
        )

        gemini_res = gemini_client.generate(system_prompt=system_prompt, user_prompt=user_prompt)

        if gemini_res.text:
            answer = gemini_res.text
        else:
            # Deterministic multilingual structured summary when Gemini key is absent or quota exhausted
            names_preview = ", ".join(c.canonical_name for c in hospital_cards[:4])
            if language == "te":
                answer = (
                    f"మీ శోధనకు సంబంధించి {len(hospital_cards)} ఆసుపత్రులు ధృవీకరించబడిన రికార్డులలో కనుగొనబడ్డాయి: {names_preview}. "
                    f"ప్రతి ఆసుపత్రి కార్డులో ఆమోదించబడిన పథకాలు, ధృవీకరణ స్థితి మరియు అధికారిక మూల లింకులు ఇవ్వబడ్డాయి."
                )
            elif language == "hi":
                answer = (
                    f"आपकी खोज के आधार पर सत्यापित डेटाबेस में {len(hospital_cards)} अस्पताल मिले: {names_preview}। "
                    f"प्रत्येक कार्ड में स्वीकृत सरकारी योजनाएं, सत्यापन स्थिति और आधिकारिक स्रोत संदर्भ दिए गए हैं।"
                )
            else:
                parts = []
                if filters.district:
                    parts.append(f"in {filters.district} district")
                if filters.scheme_code:
                    parts.append(f"under {filters.scheme_code}")
                if filters.specialty:
                    parts.append(f"listing {filters.specialty}")
                scope = " ".join(parts) if parts else "matching your query"
                answer = (
                    f"Found {len(hospital_cards)} hospital(s) {scope} in the Swasthya Telangana database, "
                    f"including {names_preview}. Review each hospital card below for exact verification status, "
                    f"accepted schemes, Aarogya Mithra / contact details, and official government source references."
                )

        follow_ups = [
            f"Show government hospitals in {filters.district or 'Hyderabad'}",
            "Which hospitals in Telangana accept multiple government schemes?",
            "Find hospitals in Warangal accepting Aarogyasri",
        ]

        return AISearchResponse(
            query=query,
            language=language,
            answer=answer,
            ai_mode=gemini_res.mode,
            quota_notice=gemini_res.quota_notice,
            disclaimer=DISCLAIMER_TEXT[language],
            extracted_filters=filters,
            hospitals=hospital_cards,
            follow_up_suggestions=follow_ups,
            sources=sources,
        )


discovery_agent = HealthcareDiscoveryAgent()
