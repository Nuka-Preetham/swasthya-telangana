import hashlib
import logging
import math
import re
from typing import List, Optional
from app.config import get_settings

logger = logging.getLogger(__name__)

_model = None
_model_failed = False


def _get_model():
    global _model, _model_failed
    if _model is not None:
        return _model
    if _model_failed:
        return None
    try:
        from sentence_transformers import SentenceTransformer

        settings = get_settings()
        logger.info("Loading local embedding model: %s", settings.EMBEDDING_MODEL)
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return _model
    except Exception as exc:
        logger.warning(
            "Local sentence-transformers model unavailable (%s); using deterministic local n-gram vector fallback.",
            exc,
        )
        _model_failed = True
        return None


def _hash_ngram_embedding(text: str, dim: int = 384) -> List[float]:
    """Deterministic zero-cost local embedding fallback using character/word n-grams."""
    vec = [0.0] * dim
    cleaned = re.sub(r"\s+", " ", (text or "").lower().strip())
    if not cleaned:
        return vec
    tokens = cleaned.split(" ")
    features = list(tokens)
    for tok in tokens:
        for i in range(max(1, len(tok) - 2)):
            features.append(tok[i : i + 3])
    for feat in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        idx = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def embed_text(text: str, allow_model_load: bool = True) -> List[float]:
    """Generate a 384-dim embedding locally without any paid API calls."""
    settings = get_settings()
    dim = settings.EMBEDDING_DIMENSION
    if allow_model_load:
        model = _get_model()
        if model is not None:
            vec = model.encode(text, normalize_embeddings=True)
            return [float(x) for x in vec[:dim]]
    return _hash_ngram_embedding(text, dim=dim)


def embed_batch(texts: List[str], allow_model_load: bool = True) -> List[List[float]]:
    if not texts:
        return []
    settings = get_settings()
    dim = settings.EMBEDDING_DIMENSION
    if allow_model_load:
        model = _get_model()
        if model is not None:
            vecs = model.encode(texts, normalize_embeddings=True, batch_size=64, show_progress_bar=False)
            return [[float(x) for x in v[:dim]] for v in vecs]
    return [_hash_ngram_embedding(t, dim=dim) for t in texts]
