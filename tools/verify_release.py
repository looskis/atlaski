"""Verify an extracted release using only standard Python; no CAD install needed."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'MANIFEST.json').read_text());failures=[]
for rel,expected in manifest['files'].items():
 p=ROOT/rel
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:failures.append(rel)
if failures:raise SystemExit('Missing or modified release files: '+', '.join(failures))
print(f'All {len(manifest["files"])} release files match SHA-256 checksums.')
