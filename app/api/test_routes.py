from fastapi.testclient import TestClient
import json
from app.api.deps import anthropic_service
from app.services.anthropic.mock_anthropic import MockAnthropicService
from app.main import app

async def override_anthropic_service() -> MockAnthropicService:
    return MockAnthropicService()

def test_successful_anthropic_request():
    app.dependency_overrides[anthropic_service] = override_anthropic_service
    sample_request_body = json.loads('{"question": "test"}')

    try:
        with TestClient(app) as client:
            response = client.post(url="/research/ask", json=sample_request_body)
            assert response.json() == {"answer": "test_answer"}
    finally:
        del app.dependency_overrides[anthropic_service]