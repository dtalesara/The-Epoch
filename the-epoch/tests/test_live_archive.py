"""Opt-in real-data smoke test. Never runs in default CI."""
import os
import pytest
from epoch.archive import retrieve

@pytest.mark.skipif(os.environ.get('EPOCH_LIVE_MAST') != '1', reason='Requires external MAST network access')
def test_real_tess_product(tmp_path):
    result = retrieve('TIC 25155310', 'TESS', tmp_path)
    assert result['product']['bytes'] > 0
    assert len(result['product']['sha256']) == 64
    assert len(result['time']) > 0
