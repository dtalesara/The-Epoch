"""Single-operator preview gate, NOT multi-user authentication."""
import os
import secrets
from fastapi import Header, HTTPException

def require_preview(x_epoch_preview_key: str | None = Header(default=None)):
    expected = os.environ.get('EPOCH_PREVIEW_KEY')
    if not expected:
        raise HTTPException(503, 'Preview key not configured')
    if not x_epoch_preview_key or not secrets.compare_digest(x_epoch_preview_key, expected):
        raise HTTPException(401, 'Preview access required')
