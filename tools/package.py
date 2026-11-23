"""Create a checked release-candidate ZIP, without local archives or incidental files."""
import hashlib,json,zipfile
from release_files import ROOT,release_files

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report=json.loads((ROOT/'validation/release-checks.json').read_text())
assert report['status']=='passed','Run tools/validate.py with FreeCAD Python first.'
paths=release_files();observed={str(p.relative_to(ROOT)):sha(p) for p in paths if p.name!='release-checks.json'}
assert report['verified_files']==observed,'Files changed after validation. Rerun tools/validate.py.'
manifest={'algorithm':'SHA-256','release':'2026-11-22-two-options','status':json.loads((ROOT/'project.json').read_text())['sharing_status'],'files':{str(p.relative_to(ROOT)):sha(p) for p in paths}}
mp=ROOT/'MANIFEST.json';mp.write_text(json.dumps(manifest,indent=2)+'\n')
out=ROOT/'releases/atlaski-two-options-candidate.zip';out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in paths+[mp]:
  info=zipfile.ZipInfo('atlaski/'+str(p.relative_to(ROOT)),date_time=(2026,11,22,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
  z.writestr(info,p.read_bytes())
with zipfile.ZipFile(out) as z:
 assert len(z.namelist())==len(paths)+1
 for rel,h in manifest['files'].items():assert hashlib.sha256(z.read('atlaski/'+rel)).hexdigest()==h
print(f'Packaged and verified {len(paths)} files: {out.name} ({out.stat().st_size/1048576:.1f} MiB)')
