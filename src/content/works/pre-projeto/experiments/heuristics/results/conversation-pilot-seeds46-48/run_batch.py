"""Archived batch workflow, updated to the English program interface."""
import argparse
import json,time
from pathlib import Path
from legacy import read_artifact
from conversation_pilot import execute
from model import Model
from solve import export
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder', type=Path)
args = parser.parse_args()
base = args.folder
decisions = {
    46: ('periods_2_3', 'All original partitions timed out without a candidate. A small shifted window keeps 54 binary variables free without enlarging the subproblem. Evidence is insufficient to distinguish windows.'),
    47: ('periods_4_5', 'The outer blocks did not improve; block 3-4 timed out. Crossing its right boundary with 5-6 keeps 56 binary variables free and tests an unexplored combination without increasing size.'),
    48: ('periods_4_5', 'The bound for subproblem 3-4 matches the incumbent, while 5-6 returned no candidate. Crossing boundary 4-5 allows new joint decisions with 48 binary variables, without repeating or enlarging a block.'),
}
# Freeze all decisions before any comparator runs.
for seed,(action,reason) in decisions.items():
 with (base/f'seed{seed}'/'decision.json').open('x') as f:
  json.dump({'action_id':action,'rationale':reason,'recorded_unix':time.time(),
             'selector':'conversation_assistant','context_limitations':'Exploratory batch selection; the assistant knows previous pilots. Future results for these instances were not consulted.'},f,ensure_ascii=False,indent=2)
for seed in decisions:
 folder=base/f'seed{seed}';execute(folder)
 # Reference only after selection and all its branches.
 m=Model(read_artifact(folder, 'instance.json'));r=m.solve(10,gap=0)
 r['validation']=m.check(r['x']);r['purpose']='reference_after_comparators'
 with (folder/'subsequent_direct_reference.json').open('x') as f:json.dump(export(m,r),f,ensure_ascii=False,indent=2,allow_nan=False)
 print('reference',seed,r['status'],r['objective'],r['upper_bound_subproblem'],flush=True)
