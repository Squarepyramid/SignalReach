import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from signalreach.database import Base, get_db
from signalreach.main import app
from signalreach import models  # noqa: F401

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def isolated_database():
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_workspace_and_prospect_approval_flow() -> None:
    workspace_response = client.post("/api/v1/workspaces", json={
        "name": "Northstar Industrial",
        "website": "https://example.com",
        "description": "Industrial maintenance services",
        "offerings": "Preventive maintenance optimization and reliability engineering",
        "ideal_customer": "Manufacturing plants with recurring equipment downtime",
        "value_proposition": "Reduce recurring downtime through better maintenance systems",
        "geography": "Ontario",
    })
    assert workspace_response.status_code == 201
    workspace_id = workspace_response.json()["id"]
    assert workspace_response.json()["ideal_customer"] == (
        "Manufacturing plants with recurring equipment downtime"
    )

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

    listed = client.get(f"/api/v1/workspaces/{workspace_id}/prospects")
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["id"] == prospect_id

    decision_response = client.post(
        f"/api/v1/workspaces/{workspace_id}/prospects/{prospect_id}/decision",
        json={
            "decision": "approved",
            "edited_draft": "Hello, I saw your request and can help.",
        },
    )
    assert decision_response.status_code == 200
    assert decision_response.json()["message_delivery"] == "not_configured"
    assert decision_response.json()["prospect"]["outreach_draft"] == (
        "Hello, I saw your request and can help."
    )

    second_decision = client.post(
        f"/api/v1/workspaces/{workspace_id}/prospects/{prospect_id}/decision",
        json={"decision": "approved"},
    )
    assert second_decision.status_code == 409


def test_workspace_data_is_scoped_to_workspace() -> None:
    first = client.post("/api/v1/workspaces", json={"name": "First workspace"}).json()
    second = client.post("/api/v1/workspaces", json={"name": "Second workspace"}).json()

    response = client.post(
        f"/api/v1/workspaces/{first['id']}/prospects",
        json={
            "company_name": "First prospect",
            "source_name": "Public tender",
            "source_url": "https://example.com/tender",
            "evidence": "A public tender describes a matching service requirement.",
            "observed_at": "2026-12-17T12:00:00Z",
            "fit_rationale": "The request matches the first workspace's service.",
            "intent_score": 70,
            "outreach_draft": "Hello, I noticed your published service requirement.",
        },
    )
    assert response.status_code == 201
    assert client.get(f"/api/v1/workspaces/{second['id']}/prospects").json() == []
