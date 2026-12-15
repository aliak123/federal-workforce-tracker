"""Local source archive verification for the original report-month pipeline."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT.parent / 'manifest.csv'


def manifest_rows():
    with MANIFEST.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def verify_file(path, item):
    path = Path(path)
    if path.stat().st_size != int(item['bytes']):
        raise ValueError(f'Size mismatch: {path.name}')
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    if h.hexdigest() != item['sha256']:
        raise ValueError(f'Checksum mismatch: {path.name}')


def verify_flow_files(paths):
    expected = {x['file']: x for x in manifest_rows() if x['kind'] in ('accessions', 'separations')}
    paths = [Path(p) for p in paths]
    actual = {p.name: p for p in paths}
    if len(paths) != len(actual) or set(actual) != set(expected):
        raise ValueError(f'Source files do not match manifest. Missing: {sorted(set(expected)-set(actual))}; extra: {sorted(set(actual)-set(expected))}')
    for name, path in actual.items():
        verify_file(path, expected[name])


def snapshot_inputs():
    inputs = []
    for item in manifest_rows():
        if item['kind'] != 'employment':
            continue
        path = ROOT / 'raw' / item['file']
        if not path.is_file():
            raise FileNotFoundError(f'Place the archived employment snapshot in {path}')
        verify_file(path, item)
        inputs.append((item['month'], path, int(item['records'])))
    if len(inputs) != 3:
        raise ValueError('Expected three employment snapshots')
    return inputs
