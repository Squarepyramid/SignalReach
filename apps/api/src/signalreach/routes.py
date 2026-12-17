from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from signalreach.database import get_db
from signalreach.models import ProspectRecord, WorkspaceRecord
from signalreach.schemas import (
    DecisionResult,
    Prospect,
    ProspectCreate,
    ProspectDecision,
    ProspectStatus,
    Workspace,
    WorkspaceCreate,
    utc_now,
)

router = APIRouter(prefix="/api/v1")


@router.post("/workspaces", response_model=Workspace, status_code=status.HTTP_201_CREATED)
def create_workspace(payload: WorkspaceCreate, db: Session = Depends(get_db)) -> Workspace:
    values = payload.model_dump()
    values["website"] = str(payload.website) if payload.website else None
    workspace = WorkspaceRecord(id=str(uuid4()), created_at=utc_now(), **values)
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    return Workspace.model_validate(workspace)


@router.get("/workspaces/{workspace_id}", response_model=Workspace)
def get_workspace(workspace_id: str, db: Session = Depends(get_db)) -> Workspace:
    workspace = db.get(WorkspaceRecord, workspace_id)
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return Workspace.model_validate(workspace)


@router.post(
    "/workspaces/{workspace_id}/prospects",
    response_model=Prospect,
    status_code=status.HTTP_201_CREATED,
)
def create_prospect(
    workspace_id: str, payload: ProspectCreate, db: Session = Depends(get_db)
) -> Prospect:
    if not db.get(WorkspaceRecord, workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")
    values = payload.model_dump()
    values["source_url"] = str(payload.source_url)
    prospect = ProspectRecord(
        id=str(uuid4()), workspace_id=workspace_id, created_at=utc_now(), **values
    )
    db.add(prospect)
    db.commit()
    db.refresh(prospect)
    return Prospect.model_validate(prospect)


@router.get("/workspaces/{workspace_id}/prospects", response_model=list[Prospect])
def list_prospects(workspace_id: str, db: Session = Depends(get_db)) -> list[Prospect]:
    if not db.get(WorkspaceRecord, workspace_id):
        raise HTTPException(status_code=404, detail="Workspace not found")
    records = db.scalars(
        select(ProspectRecord)
        .where(ProspectRecord.workspace_id == workspace_id)
        .order_by(ProspectRecord.created_at.desc())
    ).all()
    return [Prospect.model_validate(record) for record in records]


@router.post(
    "/workspaces/{workspace_id}/prospects/{prospect_id}/decision",
    response_model=DecisionResult,
)
def decide_prospect(
    workspace_id: str,
    prospect_id: str,
    payload: ProspectDecision,
    db: Session = Depends(get_db),
) -> DecisionResult:
    prospect = db.scalar(
        select(ProspectRecord).where(
            ProspectRecord.id == prospect_id,
            ProspectRecord.workspace_id == workspace_id,
        )
    )
    if not prospect:
        raise HTTPException(status_code=404, detail="Prospect not found")
    if prospect.status != ProspectStatus.pending.value:
        raise HTTPException(status_code=409, detail="Prospect already has a decision")

    prospect.status = payload.decision.value
    if payload.edited_draft is not None:
        prospect.outreach_draft = payload.edited_draft
    prospect.decision_at = utc_now()
    db.commit()
    db.refresh(prospect)
    return DecisionResult(prospect=Prospect.model_validate(prospect))
