"""Archived batch workflow, updated to the English program interface."""
import argparse
from pathlib import Path
from legacy import read_artifact
import json,csv,hashlib
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder', type=Path)
args = parser.parse_args()
base = args.folder
rows=[];refs=[]
for seed in (46,47,48):
 p=base/f'seed{seed}';cp=read_artifact(p, 'checkpoint.json')
 for r in read_artifact(p, 'summary.json'):
  r=dict(r);r['seed']=seed;r['checkpoint_objective']=cp['validation']['objective'];r['action']=(r['action'] or {}).get('action_id','');rows.append(r)
 ref=read_artifact(p, 'subsequent_direct_reference.json')
 refs.append({'seed':seed,'checkpoint':cp['validation']['objective'],'status':ref['status'],'objective':ref.get('objective'),'bound':ref.get('upper_bound_subproblem'),'seconds':ref['seconds']})
with (base/'summary.csv').open('x',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
report = """# New instances: conversation-mediated selection pilot

November 26, 2026. Three new instances, seeds 46, 47, and 48: three plants, five cards, five regions, three operators, three services, eight days, and a maximum delay of two days. The same synthetic parameters were used. All instances and results were retained, including runs with no improvement.

RF received up to 15 seconds with three-period blocks. When required, an explicit direct fallback received up to ten seconds; each protocol.json records the initial solution source. FO before the trigger received up to ten seconds, six rounds, two-period blocks, and 0.7 seconds per subproblem. All three cases triggered in the first round, but several subproblems timed out. This is operational stagnation, not a local optimality certificate.

The assistant read all three structured requests and recorded every decision before any comparator or subsequent reference ran. Choices were periods 2-3 for seed 46 and 4-5 for seeds 47 and 48. The rationale was to cross block boundaries without increasing the number of free binary variables in time-limited subproblems. The available history did not establish that these windows were promising; these are heuristic hypotheses.

Each branch started from the same checkpoint and received three seconds of optimization, with up to one second per subproblem. Policies were the conversation model, continuation without intervention, random selection with seed 42, and an adaptive rule. Each branch allowed one intervention, without further LLM decisions after observing results.

## Results

| Seed | Policy | Action | Total gain (BRL) | Recovered? | Branch (s) | External stage (s) |
|---|---|---|---:|---|---:|---:|
"""
for r in rows:
 report+=f"| {r['seed']} | {r['policy']} | {r['action'] or '—'} | {r['gain']:.4f} | {'Yes' if r['recovered'] else 'No'} | {r['optimizer_branch_seconds']:.3f} | {r['external_selection_seconds']:.3f} |\n"
report += '\n## Subsequent reference\n\nThe direct solver ran only after decisions and comparators, with up to ten seconds and a requested relative gap of zero.\n\n| Seed | Checkpoint objective | Direct objective | Global upper bound | Status | Time (s) |\n|---|---:|---:|---:|---|---:|\n'
for r in refs:
 fmt=lambda v:'—' if v is None else f'{v:.4f}'
 report+=f"| {r['seed']} | {fmt(r['checkpoint'])} | {fmt(r['objective'])} | {fmt(r['bound'])} | {r['status']} | {r['seconds']:.3f} |\n"
report += """
## Interpretation and limitations

An upper bound matching the checkpoint within numerical precision indicates that no improvement is available for the implemented formulation. A higher bound does not prove that a better feasible solution exists; it may reflect a loose certificate. A strictly better direct incumbent demonstrates room for improvement. A timeout without a solution does not prove infeasibility.

External times are wall-clock intervals between batch request publication and decision recording, including tools and orchestration. They overlap and are not three independent inference measurements. They must not be summed to estimate LLM costs. Waiting between decision recording and branch execution is excluded. Optimization budgets after selection are equal, but total wall time is not; this is not a fair comparison of overall efficiency. Preparation and reference times are recorded separately.

There were no programmatic LLM calls. The conversation model selected actions and the code ran callbacks returning recorded decisions. Exact model snapshots, token counts, and financial costs are unavailable. The assistant knew previous pilots, so this is exploratory development, not a blind evaluation or held-out test. There is one run per policy/case and one selection seed, without statistical inference.

Next steps are to distinguish insufficient subproblem time from lack of local gain, evaluate warm starts through a supporting interface, and build a validation collection with known room for improvement before comparing policies. No additional selection was made to obtain favorable results.

## Files

Each seed folder contains the instance, initial solution, checkpoint, request, protocol, decision, four branches, and subsequent reference. summary.csv contains the 12 consolidated results. The preparation and execution scripts use the heuristic modules and preserve external choices in files without simulating API calls.
"""
(base/'REPORT.md').write_text(report)
print(json.dumps({'results':rows,'references':refs},ensure_ascii=False))
