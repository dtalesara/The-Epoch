from fastapi.testclient import TestClient
from epoch import storage, archive
from epoch.api import app
from epoch.worker import run_once

def test_archive_job_through_api(tmp_path, monkeypatch):
    monkeypatch.setenv('EPOCH_PREVIEW_KEY', 'test-secret')
    monkeypatch.setattr(storage, 'DB', tmp_path/'db.sqlite')
    monkeypatch.setattr(archive, 'retrieve', lambda target,mission,destination: {'product':{'archive':'MAST','sha256':'test'},'time':[1,2],'flux':[3,4]})
    client = TestClient(app, headers={'X-Epoch-Preview-Key': 'test-secret'})
    workspace = client.post('/v1/workspaces', json={'title':'Archive test'}).json()['id']
    response = client.post(f'/v1/workspaces/{workspace}/archive',json={'target':'TIC 25155310','mission':'TESS'})
    assert response.status_code == 202
    assert run_once()
    result = client.get('/v1/jobs/'+response.json()['id']).json()
    assert result['status']=='completed'
    assert result['result']['product']['archive']=='MAST'

def test_invalid_mission(tmp_path,monkeypatch):
    monkeypatch.setenv('EPOCH_PREVIEW_KEY', 'test-secret')
    monkeypatch.setattr(storage,'DB',tmp_path/'db.sqlite')
    client=TestClient(app, headers={'X-Epoch-Preview-Key': 'test-secret'})
    workspace=client.post('/v1/workspaces',json={'title':'x'}).json()['id']
    assert client.post(f'/v1/workspaces/{workspace}/archive',json={'target':'Vega','mission':'other'}).status_code==422
