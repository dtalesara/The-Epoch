"""Descriptive light-curve checks; no automatic filtering or correction."""
import numpy as np

def assess(payload):
    t = np.asarray(payload['time'], dtype=float)
    f = np.asarray(payload['flux'], dtype=float)
    if t.ndim != 1 or f.shape != t.shape or len(t) == 0:
        raise ValueError('Time and flux must be equal nonempty arrays')
    flags = payload.get('quality')
    err = payload.get('flux_err')
    if flags is not None and len(flags) != len(t): raise ValueError('Flag length mismatch')
    if err is not None and len(err) != len(t): raise ValueError('Uncertainty length mismatch')
    finite_time = t[np.isfinite(t)]
    return {'total_cadences': len(t), 'nonfinite_time': int((~np.isfinite(t)).sum()),
            'nonfinite_flux': int((~np.isfinite(f)).sum()),
            'flagged_cadences': None if flags is None else int(np.count_nonzero(flags)),
            'missing_uncertainty': err is None,
            'nonpositive_uncertainty': None if err is None else int(np.sum(np.asarray(err) <= 0)),
            'nonmonotonic_time_steps': int(np.sum(np.diff(finite_time) <= 0)),
            'scientific_validation': 'not established'}
