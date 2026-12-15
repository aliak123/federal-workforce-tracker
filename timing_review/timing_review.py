"""Check the timing sensitivity of Federal Workforce Recovery Tracker 1.2.1.
Retrospective implementation for review; not the original production pipeline.
Python 3.10+, standard library only. No network calls or row-level output.
"""
from collections import defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile

YEARS = (2024, 2025, 2026)


def recount(raw, ref):
    # Three pairs per cell: report dates, effective dates, effective with
    # the last report month restricted to October in the year examined.
    counts = defaultdict(lambda: [0] * 6)
    roster = set(ref['roster'])
    remaining = {(kind, 100*y+m) for kind in ('accessions','separations')
                 for y in YEARS for m in range(1, 13) if 100*y+m <= 202610}
    n = 0
    for item in ref['files']:
        month = int(item['month'])
        kind = item['kind']
        remaining.remove((kind, month))
        paths = [s for s in raw.namelist() if PurePosixPath(s).name == item['file']]
        if len(paths) != 1:
            raise ValueError('Need exactly one copy of ' + item['file'])
        b = raw.read(paths[0])
        if hashlib.sha256(b).hexdigest() != item['sha256']:
            raise ValueError('Different source version: ' + item['file'])
        rows = csv.reader(io.TextIOWrapper(io.BytesIO(b), encoding='utf-8-sig'), delimiter='|')
        head = next(rows)
        cat = head.index(kind[:-1]+'_category')
        occ = head.index('occupational_series_code')
        dept = head.index('department_code')
        action = head.index('personnel_action_effective_date_yyyymm')
        units = head.index('count')
        side = int(kind == 'separations')
        yr, mo = divmod(month, 100)
        for row in rows:
            n += 1
            if row[units] != '1':
                raise ValueError('Non-unit count in '+item['file'])
            if side == 0 and not row[cat].startswith('NEW HIRE'):
                continue
            if side == 1 and row[cat].startswith('TRANSFER OUT'):
                continue
            ey, em = divmod(int(row[action]), 100)
            if not 1 <= em <= 12 or int(row[action]) > month:
                raise ValueError('Unexpected action date in '+item['file'])
            code = row[occ]
            if code in ('0456', '0462'):
                code = 'WFIRE'
            keys = ['ALL']
            if code in roster:
                keys.append(code)
            if code == '0343' and row[dept] in ('TD','HE'):
                keys.append(code + '-' + row[dept])
            for key in keys:
                if mo <= 10:
                    counts[yr,key][side] += 1
                if ey in YEARS and em <= 10:
                    counts[ey,key][side+2] += 1
                    if month <= ey*100+10:
                        counts[ey,key][side+4] += 1
    if remaining:
        raise ValueError('Missing file metadata: '+str(remaining))
    print(f'{len(ref["files"])} verified source files; {n:,} rows before filtering.')
    return counts


def meets(pair):
    return pair[0] >= pair[1]


def report(counts, ref):
    groups = sorted(ref['roster'])
    if len(groups) != 236 or len(ref['counts']) != 711:
        raise ValueError('Wrong reference file')
    for y in YEARS:
        for k in groups+['ALL']:
            actual = counts[y,k][:4]
            expected = ref['counts'][f'{y}/{k}']
            if actual != expected:
                raise ValueError(f'{y} {k}: got {actual}, expected {expected}')
    print('Matched all four counts in 711 timing rows (236 groups + total, 3 years).')
    print('Threshold: recorded external hires >= recorded nontransfer exits, Jan-Oct.')
    for y in YEARS:
        v = {k: counts[y,k] for k in groups}
        changes = [k for k,c in v.items() if meets(c[:2]) != meets(c[2:4])]
        later = [k for k,c in v.items() if meets(c[4:]) != meets(c[2:4])]
        up = sum(meets(v[k][2:4]) for k in changes)
        print(f'{y} report to effective: {len(changes)} changes ({up} to >=, {len(changes)-up} to <).')
        print(f'{y} effective: adding later report months changes {len(later)} groups: '
              + (', '.join(later) or ('no later reports available' if y==2026 else 'none')))
    print('2026 changes and selected examples: report H/E -> provisional effective H/E')
    for k in groups + ['0343-TD','0343-HE']:
        h,e,a,b = counts[2026,k][:4]
        if meets((h,e)) != meets((a,b)) or k in ('0343','1530','0343-TD','0343-HE'):
            print(f'{k:8s} {h}/{e} -> {a}/{b}')
    print('The cutoff check uses one revised extract; it cannot recreate past releases.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python timing_review.py path/to/flows_2024_2026.zip')
    config = json.loads(Path(__file__).with_name('reference.json').read_text(encoding='utf-8'))
    with ZipFile(sys.argv[1]) as archive:
        report(recount(archive, config), config)

