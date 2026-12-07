# M4 controlled preview readiness

## Implemented
- Local FastAPI application, browser discovery/plotting, SQLite workspaces and background worker.
- Optional MAST download job with byte-limited HTTPS transfer and FITS structure check.
- Single-operator preview key for API endpoints; fails closed if no key configured.
- Opt-in real TESS integration test and manually triggered GitHub Actions workflow.

## Not yet completed
- Real MAST data were not retrieved or scientifically validated in this execution environment.
- Hardened v0.2 retrieval components were **not** merged into this local M3/M4 branch. The new retrieval adapter lacks their locking, retry, cancellation and quota controls.
- No individual user accounts, workspace ownership, session management or multi-tenant isolation. A shared preview key grants access to all stored workspaces.
- No durable lease/heartbeat, job retry/recovery, PostgreSQL, observability or distributed worker orchestration.
- No deployed preview site, DNS, TLS, monitoring or secrets-management integration.
- Science-specific time references, quality bits, calibration levels and validation benchmarks are pending.

## Local-only startup
1. `python -m pip install -e '.[dev]'`
2. Set a strong random `EPOCH_PREVIEW_KEY` in both API and browser preview access. Never commit it.
3. `uvicorn epoch.api:app --host 127.0.0.1 --port 8000`
4. In another terminal: `python -m epoch.worker`
5. Open `http://127.0.0.1:8000`, enter the preview key and create a workspace.

Do **not** bind this prototype to a public interface. For a real preview, implement identity-based access and workspace authorization first.
