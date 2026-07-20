from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_process_ticket_returns_all_three_stages():
    response = client.post("/process-ticket", json={
        "ticket_text": "My package never arrived and I need a refund."
    })
    assert response.status_code == 200
    data = response.json()
    assert "classification" in data
    assert "summary" in data
    assert "draft_reply" in data
    assert len(data["draft_reply"]["result"]) > 0