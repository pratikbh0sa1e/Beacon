"""Amendment, version lineage, point-in-time consolidation, and 4-tier dedup API router."""
from datetime import date, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from backend.constants.roles import DEVELOPER, MINISTRY_ADMIN, UNIVERSITY_ADMIN
from backend.database import (
    ClauseAmendment,
    Document,
    DocumentClause,
    DocumentFamily,
    DocumentRelation,
    User,
    get_db,
)
from backend.routers.auth_router import get_current_user

router = APIRouter(prefix="/api/amendments", tags=["amendments"])

REVIEWER_ROLES = (DEVELOPER, MINISTRY_ADMIN, UNIVERSITY_ADMIN)


def _require_reviewer(user: User):
    if user.role not in REVIEWER_ROLES:
        raise HTTPException(status_code=403, detail="Admin or reviewer access required")


class ReviewRelationRequest(BaseModel):
    decision: str  # "verified" | "rejected"
    notes: Optional[str] = None


class DuplicateCheckRequest(BaseModel):
    extracted_text: str
    circular_number: Optional[str] = None
    issued_date: Optional[date] = None
    effective_from: Optional[date] = None


@router.get("/family/{family_id}/timeline")
def get_family_timeline(
    family_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return chronological version timeline and typed normative relations for a document family."""
    family = db.query(DocumentFamily).filter(DocumentFamily.id == family_id).first()
    if not family:
        raise HTTPException(status_code=404, detail="Document family not found")

    docs = (
        db.query(Document)
        .filter(Document.document_family_id == family_id)
        .order_by(
            Document.effective_from.asc().nulls_last(),
            Document.major_version.asc(),
            Document.minor_version.asc(),
            Document.uploaded_at.asc(),
        )
        .all()
    )
    doc_ids = [d.id for d in docs]
    relations = (
        db.query(DocumentRelation)
        .filter(
            or_(
                DocumentRelation.source_doc_id.in_(doc_ids),
                DocumentRelation.target_doc_id.in_(doc_ids),
            )
        )
        .all()
        if doc_ids
        else []
    )

    return {
        "family": {
            "id": family.id,
            "canonical_title": family.canonical_title,
            "category": family.category,
            "ministry": family.ministry,
        },
        "documents": [
            {
                "id": d.id,
                "filename": d.filename,
                "version_number": d.version_number,
                "major_version": d.major_version,
                "minor_version": d.minor_version,
                "doc_nature": d.doc_nature,
                "circular_number": d.circular_number,
                "issued_date": d.issued_date.isoformat() if d.issued_date else None,
                "effective_from": d.effective_from.isoformat() if d.effective_from else None,
                "effective_to": d.effective_to.isoformat() if d.effective_to else None,
                "is_latest_version": d.is_latest_version,
                "approval_status": d.approval_status,
                "source_url": d.source_url,
            }
            for d in docs
        ],
        "relations": [
            {
                "id": r.id,
                "source_doc_id": r.source_doc_id,
                "target_doc_id": r.target_doc_id,
                "relation_type": r.relation_type,
                "effective_from": r.effective_from.isoformat() if r.effective_from else None,
                "effective_to": r.effective_to.isoformat() if r.effective_to else None,
                "confidence": r.confidence,
                "status": r.status,
                "notes": r.notes,
            }
            for r in relations
        ],
    }


@router.get("/family/{family_id}/consolidated")
def get_consolidated_policy(
    family_id: int,
    as_of_date: Optional[date] = Query(None, description="Point-in-time date (YYYY-MM-DD), defaults to today"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Point-in-time bitemporal consolidation of active clauses for a family."""
    target_date = as_of_date or date.today()
    family = db.query(DocumentFamily).filter(DocumentFamily.id == family_id).first()
    if not family:
        raise HTTPException(status_code=404, detail="Document family not found")

    clauses = (
        db.query(DocumentClause)
        .filter(
            DocumentClause.family_id == family_id,
            DocumentClause.tx_to.is_(None),
            or_(DocumentClause.valid_from.is_(None), DocumentClause.valid_from <= target_date),
            or_(DocumentClause.valid_to.is_(None), DocumentClause.valid_to > target_date),
        )
        .order_by(DocumentClause.clause_order.asc(), DocumentClause.id.asc())
        .all()
    )

    return {
        "family_id": family_id,
        "canonical_title": family.canonical_title,
        "as_of_date": target_date.isoformat(),
        "clause_count": len(clauses),
        "clauses": [
            {
                "id": c.id,
                "document_id": c.document_id,
                "clause_key": c.clause_key,
                "parent_clause_key": c.parent_clause_key,
                "heading": c.heading,
                "content": c.content,
                "status": c.status,
                "valid_from": c.valid_from.isoformat() if c.valid_from else None,
                "valid_to": c.valid_to.isoformat() if c.valid_to else None,
                "amended_by_doc_id": c.amended_by_doc_id,
            }
            for c in clauses
        ],
    }


@router.get("/document/{document_id}/diff")
def get_document_amendment_diff(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return structured clause-level diffs for an amending document (incoming or outgoing)."""
    relations = (
        db.query(DocumentRelation)
        .filter(
            or_(
                DocumentRelation.source_doc_id == document_id,
                DocumentRelation.target_doc_id == document_id,
            )
        )
        .all()
    )
    rel_ids = [r.id for r in relations]
    deltas = (
        db.query(ClauseAmendment)
        .filter(ClauseAmendment.relation_id.in_(rel_ids))
        .all()
        if rel_ids
        else []
    )

    deltas_by_rel = {}
    for d in deltas:
        deltas_by_rel.setdefault(d.relation_id, []).append(
            {
                "id": d.id,
                "target_clause_id": d.target_clause_id,
                "target_clause_ref": d.target_clause_ref,
                "action_type": d.action_type,
                "old_text": d.old_text,
                "new_text": d.new_text,
                "impact_summary": d.impact_summary,
                "old_text_verified": d.old_text_verified,
            }
        )

    return {
        "document_id": document_id,
        "relations": [
            {
                "id": r.id,
                "source_doc_id": r.source_doc_id,
                "target_doc_id": r.target_doc_id,
                "relation_type": r.relation_type,
                "effective_from": r.effective_from.isoformat() if r.effective_from else None,
                "confidence": r.confidence,
                "status": r.status,
                "deltas": deltas_by_rel.get(r.id, []),
            }
            for r in relations
        ],
    }


@router.get("/pending")
def list_pending_amendments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Human-in-the-loop officer queue for AI-suggested amendment links awaiting review."""
    _require_reviewer(current_user)
    rows = (
        db.query(DocumentRelation)
        .filter(DocumentRelation.status == "auto_pending")
        .order_by(DocumentRelation.created_at.desc())
        .limit(100)
        .all()
    )
    return {
        "count": len(rows),
        "items": [
            {
                "id": r.id,
                "source_doc_id": r.source_doc_id,
                "target_doc_id": r.target_doc_id,
                "relation_type": r.relation_type,
                "effective_from": r.effective_from.isoformat() if r.effective_from else None,
                "confidence": r.confidence,
                "status": r.status,
                "notes": r.notes,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.post("/relations/{relation_id}/review")
def review_amendment_relation(
    relation_id: int,
    body: ReviewRelationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Approve ('verified') or reject ('rejected') a suggested amendment relation."""
    _require_reviewer(current_user)
    if body.decision not in ("verified", "rejected"):
        raise HTTPException(status_code=400, detail="decision must be 'verified' or 'rejected'")

    rel = db.query(DocumentRelation).filter(DocumentRelation.id == relation_id).first()
    if not rel:
        raise HTTPException(status_code=404, detail="Relation not found")

    rel.status = body.decision
    rel.notes = body.notes if body.notes is not None else rel.notes
    rel.verified_by = current_user.id
    rel.verified_at = datetime.utcnow()
    db.commit()
    return {"id": rel.id, "status": rel.status, "verified_by": rel.verified_by}


@router.post("/check-duplicate")
def check_duplicate_endpoint(
    body: DuplicateCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Run the 4-tier PostgreSQL duplicate vs. amendment check on candidate document text."""
    from Agent.dedup.deduplicator import check_document_duplicate

    return check_document_duplicate(
        db,
        extracted_text=body.extracted_text,
        circular_number=body.circular_number,
        issued_date=body.issued_date,
        effective_from=body.effective_from,
    )
