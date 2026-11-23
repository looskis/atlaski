"""Load FreeCAD without a user-specific installation path."""
import os,sys
from pathlib import Path
try:
 import FreeCAD
except ImportError:
 candidates=[os.environ.get('FREECAD_LIB'),'/Applications/FreeCAD.app/Contents/Resources/lib','/usr/lib/freecad/lib','/usr/local/lib/freecad/lib']
 for candidate in candidates:
  if candidate and Path(candidate).is_dir():sys.path.insert(0,candidate)
 import FreeCAD
import Part,Mesh
ROOT=Path(__file__).resolve().parents[1]

def load_entry(entry):
 q=Part.Shape()
 if 'master' in entry:
  q.read(str(ROOT/entry['master']));p=entry['placement'];q.Placement=FreeCAD.Placement(FreeCAD.Vector(*p['translation']),FreeCAD.Rotation(*p['quaternion'])).multiply(q.Placement)
 else:q.read(str(ROOT/entry['geometry']))
 return q
