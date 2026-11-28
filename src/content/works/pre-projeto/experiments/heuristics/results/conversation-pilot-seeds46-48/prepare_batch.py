"""Archived batch workflow, updated to the English program interface."""
import argparse
import json,time,hashlib
from pathlib import Path
from generate_instances import generate,Config
from model import Model
from heuristics import relax_and_fix
from stagnation import detect,build_request,action_catalog
from solve import export

def write(path,obj):
 with path.open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder', type=Path)
args = parser.parse_args()
base = args.folder;base.mkdir(exist_ok=False)
ready=[];summary=[]
for seed in (46,47,48):
 folder=base/f'seed{seed}';folder.mkdir()
 inst=generate(Config(plants=3,cards=5,regions=5,operators=3,periods=8,delay=2),seed)
 write(folder/'instance.json',inst);m=Model(inst)
 r=relax_and_fix(m,seconds=15,block=3);write(folder/'initial_rf.json',export(m,r));source='relax_and_fix'
 if r['x'] is None:
  r=m.solve(10);write(folder/'initial_direct.json',export(m,r));source='explicit_direct_fallback'
 if r['x'] is None:
  summary.append({'seed':seed,'status':'no_feasible_initial_solution'});print(seed,'no_feasible_initial_solution',flush=True);continue
 cp=detect(m,r['x'],seconds=10,per_solve=0.7,max_rounds=6,block=2)
 write(folder/'checkpoint.json',export(m,cp))
 if not cp['trigger']:
  summary.append({'seed':seed,'status':cp['status']});print(seed,cp['status'],flush=True);continue
 request=build_request(m,cp,action_catalog(m,2));write(folder/'request.json',request)
 ready.append((folder,request,source));summary.append({'seed':seed,'status':'stagnation'})
 print(seed,'checkpoint ready',flush=True)
# Clock starts when the prepared batch is exposed to the selector, not while other instances are optimized.
for folder,request,source in ready:
 write(folder/'protocol.json',{'initial_source':source,'optimizer_seconds_per_branch':3,
  'per_subproblem_seconds':1,'selection_seed':42,
  'instance_sha256':hashlib.sha256((folder/'instance.json').read_bytes()).hexdigest(),
  'request_sha256':hashlib.sha256((folder/'request.json').read_bytes()).hexdigest(),
  'request_ready_unix':time.time(),'selection_mode':'batch_conversation_mediated_model',
  'model_snapshot':None,'tokens':None,'api_calls':0,
  'warning':'Same optimization budget after selection; total wall time is not equalized. Batch selection.'})
 print(json.dumps({'case':folder.name,'request':request},ensure_ascii=False),flush=True)
write(base/'preparation.json',summary)
