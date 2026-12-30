"""Detect user intent, temporal anchors, and filters from queries.

Handles: "latest rule", "amendments", "as of 2022", "NEP 1986", etc.
Uses word-boundary regexes to prevent substring false positives.
"""
import logging
import re
from datetime import date
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def _matches_any(query: str, keywords: List[str]) -> List[str]:
    matched = []
    for kw in keywords:
        if re.search(rf"\b{re.escape(kw)}\b", query):
            matched.append(kw)
    return matched


class IntentDetector:
    """Detect user intent, temporal point-in-time filters, and ministry/category hints."""

    def __init__(self):
        self.latest_keywords = ["latest", "current", "recent", "new", "newest", "updated", "present", "active"]
        self.amendment_keywords = ["amendment", "amendments", "change", "changes", "update", "revision", "modified", "amended", "corrigendum"]
        self.history_keywords = ["all versions", "history", "previous", "old", "past", "superseded", "earlier"]
        self.rule_keywords = ["rule", "regulation", "policy", "guideline", "directive", "circular", "act", "notification"]

        self.ministry_patterns = {
            "moe": ["ministry of education", "moe", "education ministry"],
            "ugc": ["ugc", "university grants commission"],
            "aicte": ["aicte", "all india council for technical education", "technical education"],
            "ncert": ["ncert", "national council of educational research"],
        }

        self.category_patterns = {
            "policy": ["policy", "policies"],
            "circular": ["circular", "circulars"],
            "notification": ["notification", "notice"],
            "regulation": ["regulation", "regulations"],
            "guideline": ["guideline", "guidelines"],
        }

    def detect_intent(self, query: str) -> Dict:
        query_lower = (query or "").lower()
        result: Dict = {
            "intent": "general",
            "filters": {},
            "query_type": "general_query",
            "detected_keywords": [],
        }

        rule_hits = _matches_any(query_lower, self.rule_keywords)
        if rule_hits:
            result["query_type"] = "rule_query"
            result["detected_keywords"].extend(rule_hits)

        latest_hits = _matches_any(query_lower, self.latest_keywords)
        amendment_hits = _matches_any(query_lower, self.amendment_keywords)
        history_hits = _matches_any(query_lower, self.history_keywords)

        if latest_hits:
            result["intent"] = "latest_version"
            result["filters"]["is_latest_version"] = True
            result["detected_keywords"].extend(latest_hits)
        elif amendment_hits:
            result["intent"] = "amendments"
            result["filters"]["version_filter"] = "amendments_only"
            result["detected_keywords"].extend(amendment_hits)
        elif history_hits:
            result["intent"] = "all_versions"
            result["filters"]["version_filter"] = "all_versions"
            result["detected_keywords"].extend(history_hits)
        elif result["query_type"] == "rule_query":
            result["intent"] = "latest_version"
            result["filters"]["is_latest_version"] = True

        ministry = self._detect_ministry(query_lower)
        if ministry:
            result["filters"]["ministry"] = ministry

        category = self._detect_category(query_lower)
        if category:
            result["filters"]["category"] = category

        years = self._extract_years(query)
        if years:
            result["filters"]["years"] = years

        as_of = self._extract_as_of_date(query)
        if as_of:
            result["filters"]["as_of_date"] = as_of.isoformat()
            result["intent"] = "point_in_time"

        return result

    def _extract_years(self, query: str) -> List[int]:
        """Extract 4-digit years covering both 19xx acts (e.g., NEP 1986) and 20xx policies."""
        years = re.findall(r"\b(?:19|20)\d{2}\b", query or "")
        return [int(y) for y in years]

    def _extract_as_of_date(self, query: str) -> Optional[date]:
        """Extract explicit point-in-time dates like 'as of 2022', 'as of 2024-06-01', or 'in 2021'."""
        if not query:
            return None
        iso_match = re.search(r"\bas\s+of\s+(\d{4})-(\d{1,2})-(\d{1,2})\b", query, re.IGNORECASE)
        if iso_match:
            try:
                return date(int(iso_match.group(1)), int(iso_match.group(2)), int(iso_match.group(3)))
            except ValueError:
                pass
        dmy_match = re.search(r"\bas\s+of\s+(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", query, re.IGNORECASE)
        if dmy_match:
            try:
                return date(int(dmy_match.group(3)), int(dmy_match.group(2)), int(dmy_match.group(1)))
            except ValueError:
                pass
        year_match = re.search(r"\b(?:as\s+of|prior\s+to|before)\s+((?:19|20)\d{2})\b", query, re.IGNORECASE)
        if year_match:
            return date(int(year_match.group(1)), 12, 31)
        return None

    def _detect_ministry(self, query: str) -> Optional[str]:
        for ministry, patterns in self.ministry_patterns.items():
            if _matches_any(query, patterns):
                return ministry
        return None

    def _detect_category(self, query: str) -> Optional[str]:
        for category, patterns in self.category_patterns.items():
            if _matches_any(query, patterns):
                return category
        return None

    def expand_query_with_synonyms(self, query: str) -> List[str]:
        synonyms = {
            "rule": ["regulation", "guideline", "policy", "directive"],
            "latest": ["recent", "new", "current", "updated"],
            "amendment": ["modification", "change", "revision", "update"],
            "university": ["institution", "college", "educational institution"],
            "approval": ["permission", "authorization", "clearance", "sanction"],
        }
        queries = [query]
        query_lower = (query or "").lower()
        for term, term_synonyms in synonyms.items():
            pattern = re.compile(rf"\b{re.escape(term)}\b")
            if pattern.search(query_lower):
                for synonym in term_synonyms[:2]:
                    expanded = pattern.sub(synonym, query_lower)
                    if expanded not in queries:
                        queries.append(expanded)
        return queries[:5]

    def should_prioritize_latest(self, query: str) -> bool:
        query_lower = (query or "").lower()
        return bool(_matches_any(query_lower, self.latest_keywords) or _matches_any(query_lower, self.rule_keywords))

    def extract_topic(self, query: str) -> Optional[str]:
        stop = {"what", "is", "are", "the", "show", "me", "give", "tell", "about", "on", "for", "of", "in"}
        drop = set(self.latest_keywords + self.rule_keywords) | stop
        tokens = re.findall(r"[A-Za-z0-9\-]+", (query or "").lower())
        kept = [t for t in tokens if t not in drop]
        return " ".join(kept) if kept else None


_intent_detector: Optional[IntentDetector] = None


def get_intent_detector() -> IntentDetector:
    global _intent_detector
    if _intent_detector is None:
        _intent_detector = IntentDetector()
    return _intent_detector
