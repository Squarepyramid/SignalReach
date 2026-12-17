from uuid import uuid4

from fastapi import APIRouter, HTTPException, status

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
from signalreach.store import store

router = APIRouter(prefix="/api/v1")


@router.post("/workspaces", response_model=Workspace, status_code=status.HTTP_201_CREATED)
def create_workspace(payload: WorkspaceCreate) -> Workspace:
    workspace = Workspace(id=str(uuid4()), created_at=utc_now(), **payload.model_dump())
    store.workspaces[workspace.id] = workspace
    return workspace


@router.get("/workspaces/{workspace_id}", response_model=Workspace)
def get_workspace(workspace_id: str) -> Workspace:
    workspace = store.workspaces.get(workspace_id)
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace


@router.post(
    "/workspaces/{workspace_id}/prospects",
    response_model=Prospect,
    status_code=status.HTTP_201_CREATED,
)
def create_prospect(workspace_id: str, payload: ProspectCreate) -> Prospect:
    if workspace_id not in store.workspaces:
        raise HTTPException(status_code=404, detail="Workspace not found")
    prospect = Prospect(id=str(uuid4()), created_at=utc_now(), **payload.model_dump())
    store.prospects[prospect.id] = prospect
    return prospect


@router.get("/workspaces/{workspace_id}/prospects", response_model=list[Prospect])
def list_prospects(workspace_id: str) -> list[Prospect]:
    if workspace_id not in store.workspaces:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return [
        prospect for prospect in store.prospects.values()
        if prospect.id and _prospect_workspace.get(prospect.id) == workspace_id
    ]


_prospect_workspace: dict[str, str] = {}


@router.post(
    "/workspaces/{workspace_id}/prospects/{prospect_id}/decision",
    response_model=DecisionResult,
)
def decide_prospect(
    workspace_id: str, prospect_id: str, payload: ProspectDecision
) -> DecisionResult:
    prospect = store.prospects.get(prospect_id)
    if not prospect or _prospect_workspace.get(prospect_id) != workspace_id:
        raise HTTPException(status_code=404, detail="Prospect not found")
    if prospect.status != ProspectStatus.pending:
        raise HTTPException(status_code=409, detail="Prospect already has a decision")
    if payload.decision not in (ProspectStatus.approved, ProspectStatus.rejected):
        raise HTTPException(status_code=422, detail="Decision must be approved or rejected")
    updated = prospect.model_copy(update={
        "status": payload.decision,
        "outreach_draft": payload.edited_draft or prospect.outreach_draft,
        "decision_at": utc_now(),
    })
    store.prospects[prospect_id] = updated
    return DecisionResult(prospect=updated)


# Attach workspace ownership at creation; the mapping is deliberately server-side.
_original_create_prospect = create_prospect


def _create_prospect_with_workspace(workspace_id: str, payload: ProspectCreate) -> Prospect:
    prospect = _original_create_prospect(workspace_id, payload)
    _prospect_workspace[prospect.id] = workspace_id
    return prospect


router.routes = [
    route for route in router.routes
    if not (getattr(route, "path", "") == "/workspaces/{workspace_id}/prospects"
            and "POST" in getattr(route, "methods", set()))
]
router.add_api_route(
    "/workspaces/{workspace_id}/prospects",
    _create_prospect_with_workspace,
    methods=["POST"],
    response_model=Prospect,
    status_code=status.HTTP_201_CREATED,
)
