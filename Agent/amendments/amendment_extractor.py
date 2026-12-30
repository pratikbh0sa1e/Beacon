"""Structured amendment instruction extractor for Indian government notifications & policies.

Combines:
1. Fast deterministic regex patterns for formulaic Indian e-Gazette / UGC / AICTE phrasing:
   - "In Regulation 4(2), for the words 'thirty days', substitute 'sixty days'."
   - "In clause 5(1), after 'research', insert 'and innovation'."
   - "Rule 3(a) is hereby omitted / repealed / deleted."
2. Optional Gemini 3.5 Flash Lite (temperature=0.0) JSON extraction with strict Pydantic validation.
3. Deterministic quote verification checking `old_text` against the matched parent clause.
"""
import json
import logging
import os
import re
from datetime import date
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

DocNature = Literal[
    "PRINCIPAL",
    "FULL_REVISION",
    "AMENDMENT",
    "CORRIGENDUM",
    "CLARIFICATION",
    "REPEAL_ORDER",
    "EXTENSION",
]

ActionType = Literal["INSERT", "SUBSTITUTE", "DELETE", "REPEAL", "PROVISO_ADD"]


class ClauseDelta(BaseModel):
    target_clause_ref: str
    action_type: ActionType
    old_text: Optional[str] = None
    new_text: Optional[str] = None
    impact_summary: Optional[str] = None
    old_text_verified: Optional[bool] = None


class AmendmentExtraction(BaseModel):
    doc_nature: DocNature = "PRINCIPAL"
    circular_number: Optional[str] = None
    issued_date: Optional[str] = None
    effective_from: Optional[str] = None
    target_references: List[str] = Field(default_factory=list)
    deltas: List[ClauseDelta] = Field(default_factory=list)
    confidence: float = 0.0


# Regex patterns for Indian Gazette / circular phrasing
_CIRCULAR_NO_RE = re.compile(
    r"\b(?:F\.?\s*No\.?|No\.?|Circular\s+No\.?|Notification\s+No\.?)\s*([A-Z0-9][A-Z0-9\-/().]{3,60})",
    re.IGNORECASE,
)
_EFFECTIVE_RE = re.compile(
    r"(?:come\s+into\s+force\s+(?:on|from|with\s+effect\s+from)|w\.e\.f\.?|effective\s+(?:from|date))\s*[:\-]?\s*(\d{1,2}[/-]\d{1,2}[/-](?:19|20)\d{2}|(?:19|20)\d{2}[/-]\d{1,2}[/-]\d{1,2})",
    re.IGNORECASE,
)
_SUBSTITUTE_RE = re.compile(
    r"[Ii]n\s+((?:section|sec\.?|regulation|reg\.?|rule|article|clause|para(?:graph)?)\s+[\dA-Za-z().\-]+)[^\n]{0,180}?"
    r"for\s+the\s+(?:words?|figures?|expression|entries)\s+[\"'‘“]([^\"'’”]+)[\"'’”]\s*,?\s*"
    r"(?:shall\s+be\s+)?substitut(?:e|ed)\s+(?:by|with|for)?\s*(?:the\s+(?:words?|figures?|expression)\s+)?[\"'‘“]([^\"'’”]+)[\"'’”]",
    re.IGNORECASE,
)
_INSERT_RE = re.compile(
    r"[Ii]n\s+((?:section|sec\.?|regulation|reg\.?|rule|article|clause|para(?:graph)?)\s+[\dA-Za-z().\-]+)[^\n]{0,180}?"
    r"after\s+(?:the\s+(?:words?|figures?)\s+)?[\"'‘“]([^\"'’”]+)[\"'’”]\s*,?\s*"
    r"(?:insert|add)(?:ed)?\s+(?:the\s+(?:words?|figures?)\s+)?[\"'‘“]([^\"'’”]+)[\"'’”]",
    re.IGNORECASE,
)
_REPEAL_RE = re.compile(
    r"((?:section|sec\.?|regulation|reg\.?|rule|article|clause|para(?:graph)?)\s+[\dA-Za-z().\-]+)\s+"
    r"(?:is|are|shall\s+be)\s+(?:hereby\s+)?(omitted|repealed|deleted)",
    re.IGNORECASE,
)


def _normalize_ws_lower(text: str) -> str:
    return " ".join((text or "").lower().split())


def _parse_date_str(raw: Optional[str]) -> Optional[date]:
    if not raw:
        return None
    m_ymd = re.match(r"^((?:19|20)\d{2})[/-](\d{1,2})[/-](\d{1,2})$", raw.strip())
    if m_ymd:
        try:
            return date(int(m_ymd.group(1)), int(m_ymd.group(2)), int(m_ymd.group(3)))
        except ValueError:
            return None
    m_dmy = re.match(r"^(\d{1,2})[/-](\d{1,2})[/-]((?:19|20)\d{2})$", raw.strip())
    if m_dmy:
        try:
            return date(int(m_dmy.group(3)), int(m_dmy.group(2)), int(m_dmy.group(1)))
        except ValueError:
            return None
    return None


def verify_delta_against_parent(delta: ClauseDelta, parent_text: str) -> bool:
    """Deterministically verify that `old_text` actually appears in the parent policy text."""
    if not delta.old_text or not parent_text:
        return False
    return _normalize_ws_lower(delta.old_text) in _normalize_ws_lower(parent_text)


def extract_amendment_regex(text: str) -> AmendmentExtraction:
    """Deterministic zero-cost extraction for Indian Gazette / circular amendments."""
    if not text:
        return AmendmentExtraction()

    lower = text.lower()
    if "corrigendum" in lower:
        nature: DocNature = "CORRIGENDUM"
    elif "amendment" in lower or "hereby amended" in lower or "substitute" in lower:
        nature = "AMENDMENT"
    elif "clarification" in lower or "clarifies" in lower:
        nature = "CLARIFICATION"
    elif "repeal" in lower and ("regulation" in lower or "act" in lower or "order" in lower):
        nature = "REPEAL_ORDER"
    elif "extension" in lower or "extended upto" in lower or "extended up to" in lower:
        nature = "EXTENSION"
    else:
        nature = "PRINCIPAL"

    circ_m = _CIRCULAR_NO_RE.search(text[:2000])
    circ_no = circ_m.group(1).strip().rstrip(".,;") if circ_m else None

    eff_m = _EFFECTIVE_RE.search(text[:3000])
    eff_dt = _parse_date_str(eff_m.group(1)) if eff_m else None

    deltas: List[ClauseDelta] = []
    targets: List[str] = []

    for m in _SUBSTITUTE_RE.finditer(text):
        ref = m.group(1).strip()
        targets.append(ref)
        deltas.append(
            ClauseDelta(
                target_clause_ref=ref,
                action_type="SUBSTITUTE",
                old_text=m.group(2).strip(),
                new_text=m.group(3).strip(),
            )
        )

    for m in _INSERT_RE.finditer(text):
        ref = m.group(1).strip()
        targets.append(ref)
        deltas.append(
            ClauseDelta(
                target_clause_ref=ref,
                action_type="INSERT",
                old_text=m.group(2).strip(),
                new_text=m.group(3).strip(),
            )
        )

    for m in _REPEAL_RE.finditer(text):
        ref = m.group(1).strip()
        targets.append(ref)
        deltas.append(
            ClauseDelta(
                target_clause_ref=ref,
                action_type="REPEAL" if m.group(2).lower() == "repealed" else "DELETE",
            )
        )

    unique_targets = list(dict.fromkeys(targets))
    confidence = 0.9 if deltas else (0.6 if nature != "PRINCIPAL" else 0.5)

    return AmendmentExtraction(
        doc_nature=nature,
        circular_number=circ_no,
        effective_from=eff_dt.isoformat() if eff_dt else None,
        target_references=unique_targets,
        deltas=deltas,
        confidence=confidence,
    )


def extract_amendment_with_llm(text: str, use_llm_fallback: bool = True) -> AmendmentExtraction:
    """Run regex fast-path first, then enrich with Gemini 3.5 Flash Lite (temperature=0.0) if needed."""
    result = extract_amendment_regex(text)
    if result.deltas or not use_llm_fallback:
        return result

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return result

    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        model = genai.GenerativeModel(model_name)
        prompt = f"""Extract structured amendment metadata from this government policy/circular as STRICT JSON ONLY:
{{
  "doc_nature": "PRINCIPAL|FULL_REVISION|AMENDMENT|CORRIGENDUM|CLARIFICATION|REPEAL_ORDER|EXTENSION",
  "circular_number": string or null,
  "issued_date": "YYYY-MM-DD" or null,
  "effective_from": "YYYY-MM-DD" or null,
  "target_references": [string],
  "deltas": [
    {{
      "target_clause_ref": string,
      "action_type": "INSERT|SUBSTITUTE|DELETE|REPEAL|PROVISO_ADD",
      "old_text": string or null,
      "new_text": string or null,
      "impact_summary": string or null
    }}
  ],
  "confidence": number between 0 and 1
}}

TEXT:
{text[:6000]}"""
        resp = model.generate_content(prompt, generation_config={"temperature": 0.0})
        raw = resp.text.strip()
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if not m:
            return result
        parsed = json.loads(m.group(0))
        return AmendmentExtraction.model_validate(parsed)
    except Exception as e:
        logger.warning(f"LLM amendment extraction failed, keeping regex result: {e}")
        return result
