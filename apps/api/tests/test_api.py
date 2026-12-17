from fastapi.testclient import TestClient

from signalreach.main import app
from signalreach.store import store

client = TestClient(app)


def setup_function() -> None:
    store.workspaces.clear()
    store.prospects.clear()
    from signalreach.routes import _prospect_workspace
    _prospect_workspace.clear()


def test_workspace_and_prospect_approval_flow() -> None:
    workspace_response = client.post("/api/v1/workspaces", json={
        "name": "Northstar Industrial",
        "website": "https://example.com",
        "description": "Industrial maintenance services",
        "geography": "Ontario",
    })
    assert workspace_response.status_code == 201
    workspace_id = workspace_response.json()["id"]

    prospect_response = client.post(f"/api/v1/workspaces/{workspace_id}/prospects", json={
        "company_name": "Example Manufacturing",
        "source_name": "Public procurement notice",
        "source_url": "https://example.com/opportunity",
        "evidence": "The company publicly requested industrial maintenance support.",
        "observed_at": "2026-12-17T12:00:00Z",
        "fit_rationale": "The stated requirement matches the workspace service offering.",
        "intent_score": 85,
        "outreach_draft": "Hello, I noticed your public request for maintenance support.",
    })
    assert prospect_response.status_code == 201
    prospect_id = prospect_response.json()["id"]

    decision_response = client.post(
        f"/api/v1/workspaces/{workspace_id}/prospects/{prospect_id}/decision",
        json={"decision": "approved"},
    )
    assert decision_response.status_code == 200
    assert decision_response.json()["message_delivery"] == "not_configured"

    second_decision = client.post(
        f"/api/v1/workspaces/{workspace_id}/prospects/{prospect_id}/decision",
        json={"decision": "approved"},
    )
    assert second_decision.status_code == 409
