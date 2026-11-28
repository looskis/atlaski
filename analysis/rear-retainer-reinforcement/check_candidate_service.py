"""Reuse the released fit/path regression against the review candidate in memory."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import cad_runtime
A,Part=cad_runtime.FreeCAD,cad_runtime.Part
V=A.Vector
shape=Part.Shape();shape.read(str(ROOT/'.build/reinforcement-washer/RearGate2.brep'))
placement=A.Placement(V(90.5,147,47.2875),A.Rotation(-.7071067811865476,0,0,-.7071067811865475))
shape.Placement=placement.inverse().multiply(shape.Placement)
_candidate_master=shape
original=cad_runtime.load_entry

def candidate(entry):
 if entry.get('part_id')!='rear-RearRetainer':return original(entry)
 q=_candidate_master.copy();p=entry['placement'];q.Placement=A.Placement(V(*p['translation']),A.Rotation(*p['quaternion'])).multiply(q.Placement)
 return q
cad_runtime.load_entry=candidate
code=(ROOT/'tools/check_rear_retainer_fit.py').read_text()
code=code.replace("ROOT/'validation/rear-retainer-tight-fit.json'","ROOT/'analysis/rear-retainer-reinforcement/service-checks.json'")
code=code.replace('retainer_stl_sha256','candidate_step_sha256').replace('options/rear-release/prints/RearRetainer.stl','analysis/rear-retainer-reinforcement/WasherRetainer-assembled.step')
exec(compile(code,'candidate-service-regression','exec'))
