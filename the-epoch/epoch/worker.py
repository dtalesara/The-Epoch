"""Run separately: python -m epoch.worker. Durable queue, at-least-once recovery pending."""
import time
from . import storage
from .science import assess
import json

def run_once():
    job = storage.claim()
    if not job: return False
    try:
        payload = json.loads(job['payload'])
        if payload.get('kind') == 'archive':
            from .archive import retrieve
            result = retrieve(payload['target'], payload['mission'], payload['destination'])
        else:
            result = assess(payload)
        storage.complete(job['id'], result)
    except Exception as exc:
        storage.complete(job['id'], error=str(exc)[:300])
    return True

if __name__ == '__main__':
    while True:
        if not run_once(): time.sleep(1)
