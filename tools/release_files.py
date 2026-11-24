"""Explicit public-package allowlist; archives and unrelated files never enter."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ROOT_FILES=['README.md','.gitignore','project.json','LICENSE.md','.gitattributes']
EXTENSIONS={
 'LICENSES':{'.txt'},
 'docs':{'.md','.png'},
 'shared':{'.md','.stl','.step','.FCStd','.3mf'},
 'options':{'.md','.json','.png','.stl','.step','.FCStd','.3mf','.brep','.py'},
 'source':{'.md','.json','.brep'},
 'tools':{'.py','.FCMacro'},
 'validation':{'.json'},
}
def release_files(root=ROOT):
 paths=[root/p for p in ROOT_FILES]
 for folder,exts in EXTENSIONS.items():
  paths.extend(p for p in (root/folder).rglob('*') if p.is_file() and p.suffix in exts and not any(s.startswith('.') or s=='__pycache__' for s in p.relative_to(root).parts))
 assert all(p.is_file() and not p.is_symlink() for p in paths)
 return sorted(paths,key=lambda p:str(p.relative_to(root)))
