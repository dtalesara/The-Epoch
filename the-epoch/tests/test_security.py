from fastapi.testclient import TestClient
from epoch.api import app

def test_preview_access_denied_without_key(monkeypatch):
    monkeypatch.setenv('EPOCH_PREVIEW_KEY','secret')
    client = TestClient(app)
    assert client.post('/v1/workspaces',json={'title':'x'}).status_code == 401
    assert client.get('/v1/jobs/example').status_code == 401
    assert client.get('/health').status_code == 200

def test_preview_disabled_without_configuration(monkeypatch):
    monkeypatch.delenv('EPOCH_PREVIEW_KEY', raising=False)
    assert TestClient(app).get('/v1/discover?target=Vega').status_code == 503
