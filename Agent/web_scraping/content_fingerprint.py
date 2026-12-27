"""Optimized scraping utilities: URL canonicalization, 64-bit SimHash LSH, and PDF magic-byte validation."""
import hashlib
import re
from typing import Iterable, List, Optional, Tuple
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse


_TRACKING_PARAM_PREFIXES = ("utm_", "fbclid", "gclid", "mc_", "_ga", "_gl")
_TRACKING_PARAM_EXACT = {
    "phpsessid",
    "jsessionid",
    "sessionid",
    "sid",
    "ref",
    "source",
    "timestamp",
    "t",
    "_",
}
_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)


def canonicalize_url(url: str) -> str:
    """Canonicalize a URL to eliminate duplicate crawl permutations.

    - Lowercases scheme and host
    - Removes default ports (:80 / :443)
    - Drops fragments (#...)
    - Strips common session/tracking query parameters
    - Sorts remaining query parameters deterministically
    """
    if not url or not isinstance(url, str):
        return ""

    parsed = urlparse(url.strip())
    scheme = parsed.scheme.lower()
    host = (parsed.hostname or "").lower()
    if not host:
        return url.strip()

    port = parsed.port
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        port = None
    netloc = f"{host}:{port}" if port else host

    # Collapse redundant slashes in path while keeping root '/'
    path = re.sub(r"/{2,}", "/", parsed.path or "/")
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")

    # Strip tracking & session parameters, keep functional params sorted
    filtered_params = []
    for k, v in parse_qsl(parsed.query, keep_blank_values=False):
        kl = k.lower()
        if kl in _TRACKING_PARAM_EXACT or any(kl.startswith(p) for p in _TRACKING_PARAM_PREFIXES):
            continue
        filtered_params.append((k, v))
    filtered_params.sort()
    query = urlencode(filtered_params, doseq=True)

    return urlunparse((scheme, netloc, path, "", query, ""))


def compute_simhash(text: str, hash_bits: int = 64, shingle_size: int = 3) -> int:
    """Compute a 64-bit SimHash fingerprint for near-duplicate text detection.

    Uses word shingles weighted equally (Charikar / Manku et al. WWW 2007).
    """
    if not text:
        return 0

    tokens = [t.casefold() for t in _TOKEN_RE.findall(text)]
    if not tokens:
        return 0

    if len(tokens) < shingle_size:
        features: Iterable[str] = tokens
    else:
        features = (
            " ".join(tokens[i : i + shingle_size])
            for i in range(len(tokens) - shingle_size + 1)
        )

    bit_weights = [0] * hash_bits
    for feat in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=hash_bits // 8).digest()
        h = int.from_bytes(digest, "big")
        for i in range(hash_bits):
            if (h >> i) & 1:
                bit_weights[i] += 1
            else:
                bit_weights[i] -= 1

    fingerprint = 0
    for i, w in enumerate(bit_weights):
        if w > 0:
            fingerprint |= 1 << i
    return fingerprint


def hamming_distance(a: int, b: int) -> int:
    """Return Hamming distance between two integer fingerprints."""
    return (a ^ b).bit_count()


def is_near_duplicate(fp_a: int, fp_b: int, max_distance: int = 3) -> bool:
    """Check if two 64-bit SimHash fingerprints are near-duplicates (default: <= 3 bits)."""
    return hamming_distance(fp_a, fp_b) <= max_distance


def simhash_blocks(fingerprint: int, num_blocks: int = 4, total_bits: int = 64) -> List[int]:
    """Split a 64-bit SimHash into equal-width blocks for O(1) LSH DB/index lookup."""
    block_bits = total_bits // num_blocks
    mask = (1 << block_bits) - 1
    return [(fingerprint >> (i * block_bits)) & mask for i in range(num_blocks)]


def is_valid_pdf_bytes(header_bytes: bytes) -> bool:
    """Validate PDF magic bytes (%PDF-) allowing optional leading whitespace/BOM."""
    if not header_bytes:
        return False
    stripped = header_bytes.lstrip()
    if stripped.startswith(b"\xef\xbb\xbf"):
        stripped = stripped[3:].lstrip()
    return stripped.startswith(b"%PDF-")


def is_valid_pdf_file(filepath: str) -> Tuple[bool, str]:
    """Verify a downloaded file starts with valid PDF magic bytes."""
    try:
        with open(filepath, "rb") as f:
            header = f.read(1024)
        if not header:
            return False, "Downloaded file is empty"
        if not is_valid_pdf_bytes(header):
            return False, "File does not contain valid %PDF- magic header (likely an HTML error/login page)"
        return True, ""
    except OSError as e:
        return False, f"Could not read file for PDF validation: {e}"
