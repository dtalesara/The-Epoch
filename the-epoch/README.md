# THE EPOCH: M3 scientific platform prototype

Free, open-source astronomical infrastructure. This is an **early local prototype**, not a public service or a scientifically validated pipeline.

## Install

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
```

## Run locally

In one terminal:

```bash
uvicorn epoch.api:app --host 127.0.0.1 --port 8000
```

In another terminal:

```bash
python -m epoch.worker
```

Open http://127.0.0.1:8000 to search MAST, plot supplied light-curve values, create a workspace and submit a quality assessment.

## What exists

1. Searchable TESS/Kepler observation metadata via Astroquery MAST (network required; not tested live here).
2. Interactive light-curve plot for pasted values (not downloaded observations).
3. Descriptive scientific quality reports with no data modification.
4. SQLite-backed workspace and job provenance records.
5. Separate background worker with persistent queued jobs and polling API.

## Boundaries

- Not a multi-user public service: no authentication, ownership enforcement, rate limiting or tenant isolation.
- Jobs are durable in SQLite but jobs interrupted while `running` require manual recovery; no leases, heartbeats or retries.
- The web plot is a lightweight demonstration, not Plotly or a validated scientific visualisation.
- The archive search is online and may be unavailable in restricted networks; automatic real-data retrieval is not yet wired into the web UI.
- Do not claim scientifically validated processing or millions-of-user scale.

## License
MIT. See LICENSE.

## M3.1 integrated archive workflow

Create a workspace, search TESS/Kepler, and choose **Retrieve selected target into workspace**. The background worker will attempt a bounded MAST FITS download, write a source URI and SHA-256 sidecar, and return up to 2,000 preview samples to the browser. The full original FITS remains on disk. Live MAST access was not verified in this sandbox.

**Limitations:** This is a new minimal local integration, not the complete previously hardened Retrieval Manager. There is no multi-process locking, crash-safe publication, global quota, archive checksum verification, scientific time interpretation, authentication, or tenant isolation. Do not expose it publicly. Product selection is a deterministic filename choice, not scientific ranking.

## M4 preview preparation

Protected endpoints now require `EPOCH_PREVIEW_KEY`, supplied as `X-Epoch-Preview-Key` from the local browser session. This is **single-operator preview gating, not user authentication or workspace isolation**. The live MAST integration test is opt-in and has not passed in this environment. See `docs/M4-readiness.md`.
