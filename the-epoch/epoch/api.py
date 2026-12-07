from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from pathlib import Path
from . import storage
from .science import assess
from .security import require_preview

app = FastAPI(title='THE EPOCH', version='0.3.0')
class WorkspaceRequest(BaseModel):
    title: str = Field(min_length=1, max_length=120)
class QualityRequest(BaseModel):
    time: list[float] = Field(min_length=1, max_length=10000)
    flux: list[float] = Field(min_length=1, max_length=10000)
    quality: list[int] | None = None
    flux_err: list[float] | None = None

@app.get('/', response_class=HTMLResponse)
def home():
    return (Path(__file__).parent / 'index.html').read_text()

@app.get('/health')
def health(): return {'status':'ok','version':'0.3.0'}

@app.get('/v1/discover', dependencies=[Depends(require_preview)])
def discover(target: str = Query(min_length=1, max_length=100), mission: str = 'TESS'):
    from .discovery import search
    try: return {'results':search(target,mission)}
    except ValueError as exc: raise HTTPException(422, str(exc))
    except Exception: raise HTTPException(503, 'Archive currently unavailable')

@app.post('/v1/workspaces', status_code=201, dependencies=[Depends(require_preview)])
def create_workspace(request: WorkspaceRequest): return storage.workspace(request.title)

@app.get('/v1/workspaces/{identifier}', dependencies=[Depends(require_preview)])
def get_workspace(identifier: str):
    with storage.connect() as db:
        row = db.execute('SELECT * FROM workspaces WHERE id=?',(identifier,)).fetchone()
    if row is None: raise HTTPException(404, 'Workspace not found')
    return dict(row)

@app.post('/v1/workspaces/{identifier}/jobs', status_code=202, dependencies=[Depends(require_preview)])
def create_job(identifier: str, request: QualityRequest):
    payload = request.model_dump()
    try: assess(payload)
    except ValueError as exc: raise HTTPException(422, str(exc))
    try: job_id = storage.submit(identifier, payload)
    except KeyError: raise HTTPException(404, 'Workspace not found')
    return {'id':job_id,'status':'queued'}

class ArchiveRequest(BaseModel):
    target: str = Field(min_length=1, max_length=100)
    mission: str = 'TESS'

@app.post('/v1/workspaces/{identifier}/archive', status_code=202, dependencies=[Depends(require_preview)])
def submit_archive(identifier: str, request: ArchiveRequest):
    if request.mission not in {'TESS','Kepler'}:
        raise HTTPException(422, 'Unsupported mission')
    # Local development only: fixed storage root, not a caller-controlled path.
    from os import environ
    root = Path(environ.get('EPOCH_ARCHIVE_ROOT', 'epoch-archive-cache')).resolve()
    try:
        job_id = storage.submit(identifier, {'kind':'archive', 'target':request.target,
                                              'mission':request.mission, 'destination':str(root)})
    except KeyError:
        raise HTTPException(404, 'Workspace not found')
    return {'id':job_id, 'status':'queued'}

@app.get('/v1/jobs/{identifier}', dependencies=[Depends(require_preview)])
def get_job(identifier: str):
    with storage.connect() as db:
        row = db.execute('SELECT * FROM jobs WHERE id=?',(identifier,)).fetchone()
    if row is None: raise HTTPException(404, 'Job not found')
    result = dict(row)
    import json
    result['payload'] = json.loads(result['payload'])
    result['result'] = json.loads(result['result']) if result['result'] else None
    return result
