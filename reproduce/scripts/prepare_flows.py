"""Extract only manifest-listed source files from the two local personnel-action ZIPs."""
import argparse
import shutil
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from source_inputs import ROOT, manifest_rows, verify_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('monthly_zip', type=Path)
    parser.add_argument('historical_zip', type=Path)
    args = parser.parse_args()
    items = [x for x in manifest_rows() if x['kind'] in ('accessions', 'separations')]
    for source, sub, selected in (
        (args.monthly_zip, 'new', [x for x in items if int(x['month']) >= 202401]),
        (args.historical_zip, 'old', [x for x in items if int(x['month']) < 202401]),
    ):
        dest = ROOT / 'flows' / sub
        dest.mkdir(parents=True, exist_ok=True)
        with ZipFile(source) as z:
            for item in selected:
                matches = [x for x in z.infolist() if PurePosixPath(x.filename).name == item['file'] and not x.is_dir()]
                if len(matches) != 1 or matches[0].file_size != int(item['bytes']):
                    raise ValueError(f'Wrong file/version in {source}: {item["file"]}')
                out = dest / item['file']
                temp = out.with_suffix('.tmp')
                try:
                    with z.open(matches[0]) as f, temp.open('wb') as target:
                        shutil.copyfileobj(f, target)
                    verify_file(temp, item)
                    temp.replace(out)
                finally:
                    if temp.exists():
                        temp.unlink()
        print(f'{len(selected)} files verified and extracted to {dest}')


if __name__ == '__main__':
    main()
