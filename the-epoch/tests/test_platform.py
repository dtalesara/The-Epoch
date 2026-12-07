import pytest
from fastapi.testclient import TestClient
from epoch import storage
from epoch.api import app
from epoch.worker import run_once

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, 'DB', tmp_path / 'test.sqlite3')
    monkeypatch.setenv('EPOCH_PREVIEW_KEY', 'test-secret')
    return TestClient(app, headers={'X-Epoch-Preview-Key': 'test-secret'})

def test_web_and_workspace(client):
    assert 'THE EPOCH' in client.get('/').text
    r=client.post('/v1/workspaces',json={'title':'Transit study'})
    assert r.status_code==201
    assert client.get('/v1/workspaces/'+r.json()['id']).json()['title']=='Transit study'

def test_persistent_job(client):
    w=client.post('/v1/workspaces',json={'title':'Test'}).json()['id']
    r=client.post(f'/v1/workspaces/{w}/jobs',json={'time':[1,2,3],'flux':[1,0.9,1],'quality':[0,1,0]})
    assert r.status_code==202
    identifier=r.json()['id']
    assert run_once() is True
    result=client.get('/v1/jobs/'+identifier).json()
    assert result['status']=='completed'
    assert result['result']['flagged_cadences']==1
    with storage.connect() as db:
        assert db.execute('SELECT status FROM jobs WHERE id=?',(identifier,)).fetchone()[0]=='completed'

def test_validation(client):
    w=client.post('/v1/workspaces',json={'title':'Test'}).json()['id']
    assert client.post(f'/v1/workspaces/{w}/jobs',json={'time':[1,2],'flux':[1]}).status_code==422
    assert client.get('/v1/jobs/unknown').status_code==404

def test_discovery_mock(client,monkeypatch):
    from epoch import discovery
    monkeypatch.setattr(discovery,'search',lambda target,mission:[{'obs_id':'123'}])
    assert client.get('/v1/discover?target=Vega').json()['results'][0]['obs_id']=='123'
