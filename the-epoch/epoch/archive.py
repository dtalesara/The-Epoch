"""Bounded single-product MAST retrieval, for trusted local development only."""
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
import requests

MAX_BYTES = 100 * 1024 * 1024
MAST_DOWNLOAD = 'https://mast.stsci.edu/api/v0.1/Download/file?uri='

def retrieve(target: str, mission: str, destination: str | Path):
    from astroquery.mast import Observations
    from astropy.io import fits
    if mission not in ('TESS', 'Kepler'):
        raise ValueError('Unsupported mission')
    # Restrict selection to a small target-scoped observation set.
    observations = Observations.query_object(target, radius='0.02 deg')
    observations = observations[observations['obs_collection'] == mission][:20]
    if not len(observations): raise ValueError('No matching observations')
    products = Observations.get_product_list(observations)
    candidates = [row for row in products if str(row['productFilename']).lower().endswith('_lc.fits')
                  and str(row['dataURI']).startswith('mast:')]
    if not candidates: raise ValueError('No light-curve FITS product')
    row = sorted(candidates, key=lambda x: str(x['productFilename']))[0]
    name = str(row['productFilename']); uri = str(row['dataURI'])
    if Path(name).name != name or not name.endswith('_lc.fits'):
        raise ValueError('Invalid product filename')
    dest = Path(destination).resolve(); dest.mkdir(parents=True, exist_ok=True)
    output = dest / name; provenance = dest / (name + '.epoch.json')
    if output.exists() or provenance.exists(): raise FileExistsError('Product already exists')
    with TemporaryDirectory(dir=dest, prefix='.epoch-stage-') as stage:
        staged = Path(stage) / name
        url = MAST_DOWNLOAD + quote(uri, safe=':/')
        with requests.get(url, stream=True, timeout=(8, 25), allow_redirects=False) as response:
            if response.status_code != 200: raise RuntimeError(f'MAST HTTP {response.status_code}')
            length = response.headers.get('Content-Length')
            if length and int(length) > MAX_BYTES: raise ValueError('Product too large')
            size = 0
            with staged.open('xb') as out:
                for chunk in response.iter_content(chunk_size=65536):
                    size += len(chunk)
                    if size > MAX_BYTES: raise ValueError('Product too large')
                    out.write(chunk)
        with fits.open(staged, memmap=False) as hdus:
            table = next((h for h in hdus[1:] if isinstance(h, fits.BinTableHDU)
                          and h.data is not None and 'TIME' in h.columns.names), None)
            if table is None: raise ValueError('Invalid light curve FITS')
            names = table.columns.names
            flux = 'PDCSAP_FLUX' if 'PDCSAP_FLUX' in names else 'SAP_FLUX'
            if flux not in names: raise ValueError('No supported flux')
            # Limit API plot payload, retain complete original FITS on disk.
            step = max(1, (len(table.data) + 1999) // 2000)
            time = [float(x) if x == x else None for x in table.data['TIME'][::step]]
            values = [float(x) if x == x else None for x in table.data[flux][::step]]
            quality = [int(x) for x in table.data['QUALITY'][::step]] if 'QUALITY' in names else None
        with staged.open('rb') as inp: checksum = hashlib.file_digest(inp, 'sha256').hexdigest()
        meta = {'archive':'MAST','mission':mission,'uri':uri,'sha256':checksum,'bytes':size,'filename':name}
        # Write metadata before publishing; local-only prototype, not transactional.
        staged_meta = Path(stage) / (name + '.epoch.json')
        staged_meta.write_text(json.dumps(meta, indent=2))
        os.replace(staged, output)
        os.replace(staged_meta, provenance)
    return {'product':meta,'time':time,'flux':values,'quality':quality,
            'warning':'Plot samples are downsampled; preserve full FITS for scientific work.'}
