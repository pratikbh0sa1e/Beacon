"""4-Tier Production PostgreSQL Deduplication Pipeline for BEACON.

Tier 0: Raw binary SHA-256 (fastest — rejects identical PDFs before OCR/LLM/embedding)
Tier 1: NFC-normalized text SHA-256 (catches identical text across re-encoded PDFs)
Tier 2: 64-bit SimHash + 4x16-bit LSH buckets (O(1) near-duplicate candidates, Hamming <= 3)
Tier 3: Duplicate vs. Amendment Gate (never swallows a new circular/date as a duplicate!)
"""
import hashlib
import logging
import unicodedata
from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import text
from sqlalchemy.orm import Session

from Agent.web_scraping.content_fingerprint import (
    compute_simhash,
    hamming_distance,
    simhash_blocks,
)

logger = logging.getLogger(__name__)

# Map unsigned 64-bit fingerprint to signed BIGINT range for PostgreSQL storage
_MASK64 = (1 << 64) - 1
_SIGN64 = 1 << 63


def to_pg_bigint(fp: int) -> int:
    fp &= _MASK64
    return fp - (1 << 64) if fp >= _SIGN64 else fp


def from_pg_bigint(val: int) -> int:
    return val & _MASK64


def compute_binary_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize_text_for_hash(content: str) -> str:
    if not content:
        return ""
    norm = unicodedata.normalize("NFC", content).casefold()
    return " ".join(norm.split())


def compute_normalized_text_hash(content: str) -> str:
    return hashlib.sha256(normalize_text_for_hash(content).encode("utf-8")).hexdigest()


def classify_duplicate_or_amendment(
    incoming_meta: Dict[str, Any],
    existing_meta: Dict[str, Any],
    simhash_dist: int,
    max_duplicate_distance: int = 3,
) -> Tuple[str, str]:
    """Tier 3 Gate: distinguish a true duplicate from a policy amendment/revision.

    Returns:
        (classification, reason) where classification is one of:
        'duplicate' | 'amendment_candidate' | 'unique'
    """
    if simhash_dist > max_duplicate_distance:
        return "unique", f"simhash_distance_{simhash_dist}_exceeds_{max_duplicate_distance}"

    inc_circ = (incoming_meta.get("circular_number") or "").strip().lower()
    ext_circ = (existing_meta.get("circular_number") or "").strip().lower()
    if inc_circ and ext_circ and inc_circ != ext_circ:
        return "amendment_candidate", f"different_circular_number ({inc_circ} vs {ext_circ})"

    inc_date = incoming_meta.get("effective_from") or incoming_meta.get("issued_date")
    ext_date = existing_meta.get("effective_from") or existing_meta.get("issued_date")
    if inc_date and ext_date and str(inc_date) != str(ext_date):
        return "amendment_candidate", f"different_effective_or_issued_date ({inc_date} vs {ext_date})"

    return "duplicate", f"near_identical_simhash_distance_{simhash_dist}"


def acquire_advisory_lock_for_bands(db: Session, simhash_fp: int) -> None:
    """Serialize concurrent near-duplicate writes sharing the primary LSH band in Postgres."""
    primary_block = simhash_blocks(simhash_fp)[0]
    try:
        db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": int(primary_block)})
    except Exception as e:
        logger.debug(f"Advisory lock skipped (non-Postgres or unsupported): {e}")


def check_document_duplicate(
    db: Session,
    *,
    binary_bytes: Optional[bytes] = None,
    extracted_text: Optional[str] = None,
    circular_number: Optional[str] = None,
    issued_date: Optional[date] = None,
    effective_from: Optional[date] = None,
    max_hamming_distance: int = 3,
) -> Dict[str, Any]:
    """Run all 4 deduplication tiers against PostgreSQL."""
    from backend.database import Document, DocumentLSHBucket

    result: Dict[str, Any] = {
        "status": "unique",
        "tier": None,
        "matched_document_id": None,
        "reason": "no_match",
        "binary_sha256": None,
        "content_hash": None,
        "simhash": None,
    }

    # Tier 0: Raw binary SHA-256
    if binary_bytes:
        bin_hash = compute_binary_sha256(binary_bytes)
        result["binary_sha256"] = bin_hash
        existing = db.query(Document.id).filter(Document.binary_sha256 == bin_hash).first()
        if existing:
            result.update(
                status="duplicate",
                tier="tier0_binary_sha256",
                matched_document_id=existing.id,
                reason="exact_binary_match",
            )
            return result

    if not extracted_text or not extracted_text.strip():
        return result

    # Tier 1: Normalized text SHA-256
    text_hash = compute_normalized_text_hash(extracted_text)
    result["content_hash"] = text_hash
    existing = db.query(Document.id).filter(Document.content_hash == text_hash).first()
    if existing:
        result.update(
            status="duplicate",
            tier="tier1_text_sha256",
            matched_document_id=existing.id,
            reason="exact_normalized_text_match",
        )
        return result

    # Tier 2: 64-bit SimHash + 4x16-bit LSH bucket lookup
    fp = compute_simhash(extracted_text)
    result["simhash"] = to_pg_bigint(fp)
    blocks = simhash_blocks(fp)

    candidate_ids = set()
    for band_id, bucket_hash in enumerate(blocks):
        rows = (
            db.query(DocumentLSHBucket.document_id)
            .filter(
                DocumentLSHBucket.band_id == band_id,
                DocumentLSHBucket.bucket_hash == bucket_hash,
            )
            .limit(50)
            .all()
        )
        candidate_ids.update(r.document_id for r in rows)

    if not candidate_ids:
        return result

    candidates = (
        db.query(
            Document.id,
            Document.simhash,
            Document.circular_number,
            Document.issued_date,
            Document.effective_from,
        )
        .filter(Document.id.in_(list(candidate_ids)), Document.simhash.isnot(None))
        .all()
    )

    incoming_meta = {
        "circular_number": circular_number,
        "issued_date": issued_date,
        "effective_from": effective_from,
    }

    best_match: Optional[Tuple[int, Any, str, str]] = None
    for cand in candidates:
        dist = hamming_distance(fp, from_pg_bigint(cand.simhash))
        if dist <= max_hamming_distance:
            cls, reason = classify_duplicate_or_amendment(
                incoming_meta,
                {
                    "circular_number": cand.circular_number,
                    "issued_date": cand.issued_date,
                    "effective_from": cand.effective_from,
                },
                dist,
                max_hamming_distance,
            )
            if best_match is None or dist < best_match[0]:
                best_match = (dist, cand, cls, reason)

    if best_match:
        dist, cand, cls, reason = best_match
        result.update(
            status=cls,
            tier="tier2_simhash_lsh_tier3_gate",
            matched_document_id=cand.id,
            hamming_distance=dist,
            reason=reason,
        )

    return result


def index_document_lsh_buckets(db: Session, document_id: int, simhash_pg_int: int) -> None:
    """Persist 4x16-bit LSH bucket entries for a newly stored document."""
    from backend.database import DocumentLSHBucket

    fp = from_pg_bigint(simhash_pg_int)
    db.query(DocumentLSHBucket).filter(DocumentLSHBucket.document_id == document_id).delete()
    for band_id, bucket_hash in enumerate(simhash_blocks(fp)):
        db.add(
            DocumentLSHBucket(
                band_id=band_id,
                bucket_hash=bucket_hash,
                document_id=document_id,
            )
        )
