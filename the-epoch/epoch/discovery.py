"""Federated MAST discovery with bounded result display."""

def search(target: str, mission: str = 'TESS', radius: str = '0.02 deg', limit: int = 30):
    if mission not in {'TESS','Kepler'}: raise ValueError('Unsupported mission')
    if not target.strip(): raise ValueError('Empty target')
    from astroquery.mast import Observations
    observations = Observations.query_object(target, radius=radius)
    if 'obs_collection' not in observations.colnames: raise ValueError('Missing archive mission column')
    observations = observations[observations['obs_collection'] == mission][:limit]
    fields = ['obs_id','target_name','obs_collection','dataproduct_type','t_min','t_max']
    return [{k: str(row[k]) for k in fields if k in observations.colnames} for row in observations]
