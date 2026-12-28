from pathlib import Path
import gzip
import shutil

root = Path(__file__).resolve().parents[1]
for source in root.rglob('*.csv.gz'):
    target = source.with_suffix('')
    if target.exists():
        print('Keeping', target.relative_to(root))
        continue
    with gzip.open(source, 'rb') as src, target.open('xb') as dst:
        shutil.copyfileobj(src, dst)
    print('Restored', target.relative_to(root))
