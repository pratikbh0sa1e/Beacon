"""Hierarchical clause parser for Indian government policies, acts, and regulations.

Generates persistent Akoma Ntoso-style element IDs (`clause_key`), e.g.:
  - `ch-2`
  - `reg-4`
  - `reg-4.2`
  - `reg-4.2.a`
  - `sec-12.1.proviso-1`
"""
import re
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

_CHAPTER_RE = re.compile(r"^\s*(chapter|part)\s+([IVXLCDM]+|\d+)\b[:.\-\s]*(.*)$", re.IGNORECASE)
_TOP_UNIT_RE = re.compile(
    r"^\s*(section|sec\.?|regulation|reg\.?|rule|article|clause|para(?:graph)?)\s+(\d+(?:\.\d+)*)\b[:.\-\s]*(.*)$",
    re.IGNORECASE,
)
_NUMBERED_RE = re.compile(r"^\s*(\d+(?:\.\d+){0,3})\.\s+([A-Z\"'].*)$")
_SUB_NUM_RE = re.compile(r"^\s*\((\d+)\)\s+(.*)$")
_SUB_ALPHA_RE = re.compile(r"^\s*\(([a-z])\)\s+(.*)$")
_PROVISO_RE = re.compile(r"^\s*(provided\s+that|provided\s+further\s+that)\b", re.IGNORECASE)

_PREFIX_MAP = {
    "section": "sec",
    "sec": "sec",
    "sec.": "sec",
    "regulation": "reg",
    "reg": "reg",
    "reg.": "reg",
    "rule": "rule",
    "article": "art",
    "clause": "cl",
    "para": "para",
    "paragraph": "para",
}


@dataclass
class ParsedClause:
    clause_key: str
    parent_clause_key: Optional[str]
    clause_order: int
    heading: Optional[str]
    content: str

    def to_dict(self) -> Dict:
        return asdict(self)


def parse_clauses(text: str) -> List[ParsedClause]:
    """Parse raw policy text into a flat ordered list of hierarchical clause nodes."""
    if not text or not text.strip():
        return []

    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")

    clauses: List[ParsedClause] = []
    current_chapter: Optional[str] = None
    current_top: Optional[str] = None
    current_sub: Optional[str] = None
    proviso_counter = 0

    buf_key: Optional[str] = None
    buf_parent: Optional[str] = None
    buf_heading: Optional[str] = None
    buf_lines: List[str] = []
    order = 0

    def flush():
        nonlocal buf_key, buf_parent, buf_heading, buf_lines, order
        content = "\n".join(buf_lines).strip()
        if buf_key and content:
            clauses.append(
                ParsedClause(
                    clause_key=buf_key,
                    parent_clause_key=buf_parent,
                    clause_order=order,
                    heading=buf_heading,
                    content=content,
                )
            )
            order += 1
        buf_key = None
        buf_parent = None
        buf_heading = None
        buf_lines = []

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            if buf_lines:
                buf_lines.append("")
            continue

        # 1. Chapter / Part
        m_ch = _CHAPTER_RE.match(line)
        if m_ch:
            flush()
            kind = "ch" if m_ch.group(1).lower() == "chapter" else "part"
            num = m_ch.group(2).lower()
            current_chapter = f"{kind}-{num}"
            current_top = None
            current_sub = None
            proviso_counter = 0
            buf_key = current_chapter
            buf_parent = None
            buf_heading = line[:500]
            buf_lines = [line]
            continue

        # 2. Named unit: Section / Regulation / Rule / Article / Clause
        m_top = _TOP_UNIT_RE.match(line)
        if m_top:
            flush()
            prefix = _PREFIX_MAP.get(m_top.group(1).lower(), "sec")
            num = m_top.group(2)
            current_top = f"{prefix}-{num}"
            current_sub = None
            proviso_counter = 0
            buf_key = current_top
            buf_parent = current_chapter
            buf_heading = (m_top.group(3) or line)[:500]
            buf_lines = [line]
            continue

        # 3. Numeric top-level clause like "4. Eligibility" or "4.2. Attendance"
        m_num = _NUMBERED_RE.match(line)
        if m_num:
            flush()
            num = m_num.group(1)
            current_top = f"cl-{num}"
            current_sub = None
            proviso_counter = 0
            buf_key = current_top
            buf_parent = current_chapter
            buf_heading = line[:500]
            buf_lines = [line]
            continue

        # 4. Sub-clause numeric: (1), (2)
        m_sub = _SUB_NUM_RE.match(line)
        if m_sub and current_top:
            flush()
            sub_num = m_sub.group(1)
            current_sub = f"{current_top}.{sub_num}"
            proviso_counter = 0
            buf_key = current_sub
            buf_parent = current_top
            buf_heading = None
            buf_lines = [line]
            continue

        # 5. Sub-clause alpha: (a), (b)
        m_alpha = _SUB_ALPHA_RE.match(line)
        if m_alpha and (current_sub or current_top):
            flush()
            base = current_sub or current_top
            buf_key = f"{base}.{m_alpha.group(1)}"
            buf_parent = base
            buf_heading = None
            buf_lines = [line]
            continue

        # 6. Proviso: "Provided that ..."
        if _PROVISO_RE.match(line) and (current_sub or current_top):
            flush()
            base = current_sub or current_top
            proviso_counter += 1
            buf_key = f"{base}.proviso-{proviso_counter}"
            buf_parent = base
            buf_heading = "Proviso"
            buf_lines = [line]
            continue

        # Continuation line
        if buf_key is None:
            buf_key = "preamble"
            buf_parent = None
            buf_heading = "Preamble"
        buf_lines.append(line)

    flush()
    return clauses
