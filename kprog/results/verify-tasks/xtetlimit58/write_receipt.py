from pathlib import Path
import json, shutil, subprocess, hashlib

R = Path('/workspaces/kprog-raw/xtetlimit58')
D = R/'diagnostic2'
O = Path('/workspaces/repository/kprog/results/verify-tasks/xtetlimit58')
O.mkdir(parents=True, exist_ok=True)
identity = json.loads((R/'identity.json').read_text())
pid = int((D/'pid').read_text())
alive = subprocess.run(['kill','-0',str(pid)],capture_output=True).returncode == 0
finished = (D/'histogram.json').exists()
next_step = ('Read diagnostic2/histogram.json and its target B38000–B38060 states; identify the measured interval/tag joins and the hottest B/P source. '
             'Use a fresh task worktree to implement a source-semantics-preserving lowering change there; preserve the 512-byte combined frame, '
             'generate the shared refused request once, compare with bsame.py and load only a different unindexed B after claim exit 1. '
             'The indexed B already has its permitted diagnostic capture; use its retained histogram and do not capture it again.')
status = dict(diagnostic_analysis_complete=finished, background_pid=pid if alive else None,
              expected_output=str(D/'histogram.json'), expected_compressed_log=str(D/'full-state.log.gz'),
              expected_finish='2026-12-06T03:20:00Z (estimate)', next_step=next_step)
if finished:
    h = json.loads((D/'histogram.json').read_text())
    status['captured_instruction_visits'] = h['captured_instruction_visits']
    status['hottest'] = [{'B':x['B'],'visits':x['visits'],'mapping':x['mapping']} for x in h['hottest'][:8]]
    status['target_B38037_visits'] = h['target']['38037']['visits']
    shutil.copy2(D/'histogram.json',O/'histogram.json')

for name in ['identity.json','source-joins.json','source-map-validation.json','static-join-lines.json',
             'restored-source.json','proof-join-disassembly.txt','bytecode-join-disassembly.txt',
             'analyze.py','write_receipt.py']:
    shutil.copy2(R/name,O/name)
for name in ['run.sh','start.utc','end.utc','exit','analyze.exit','analyze.log']:
    if (D/name).exists(): shutil.copy2(D/name,O/('diagnostic-'+name))
shutil.copy2(R/'diagnostic/run.log',O/'initial-attempt.log')
shutil.copy2('/workspaces/kprog-raw/xtetlimit57/indexed-verdict.json',O/'indexed-verdict.json')
shutil.copy2('/workspaces/kprog-raw/xtetlimit57/instruction-evidence.json',O/'retained-instruction-evidence.json')
if (R/'worktree-drop.log').exists(): shutil.copy2(R/'worktree-drop.log',O/'worktree-drop.log')
(O/'status.json').write_text(json.dumps(status,indent=2)+'\n')
(O/'counts.tsv').write_text('application\trequests\taccepted_before\taccepted_after\trefused_before\trefused_after\ntetragon\t14\t0\t0\t14\t14\n')
text = f'''# xtetlimit58: retained candidate state capture and source joins

Tetragon named group: accepted 0/14 before and 0/14 after; refused 14/14 before and 14/14 after. The group shares the B generated at candidate 21fa46ce4a935b831d8d7f92bf1d59d97e58191e. Its ordinary indexed refusal remains 16,777,217 processed instructions at B38037/P0x2361, with a 504-byte frame rounded to 512 bytes. This session generated zero B and performed zero ordinary loads.

The permitted diagnostic capture uses the retained B and proof objects under /workspaces/kprog-raw/xtetlimit56/gen/ and the state-log implementation from /workspaces/kprog-raw/xlsframe13/diagnostic/. Diagnostic verification source commit: {identity['verify_commit']}. The first guest invocation ended before program loading because its /var/tmp worktree path was absent in the guest; initial-attempt.log records it. The second invocation uses the shared guest-visible verification script and its own diagnostic2 output directory. It is the one permitted state capture for this B. The existing index entry is unchanged.

source-joins.json maps the selector from P0x21b0 through the comparison at P0x235d to B38037/P0x2361. The source branch selects the AND reduction at P0x2363–P0x2367 or the OR reduction at P0x236b–P0x236f. Four Boolean slots at native stack offsets 64, 68, 72 and 76 are initialized at P0x21ba/P0x21c3 or P0x21e7/P0x21ec, then updated at P0x227b/P0x22c2/P0x230a/P0x2349. The record names all flag-producing comparisons, setcc instructions and loads feeding P0x234d–P0x2359. All 32 recorded source addresses match the retained proof object's native instructions. The proof object is the matching P; the captured input object's native offsets differ.

The saved eight-file candidate stack was restored in the xtetlimit58 task worktree and all eight files matched candidate 21fa46ce4a byte for byte. Production changes landed: none. The worktree was saved and removed through wt.sh drop; its disposition is in worktree-drop.log. Source design reference: kprog/docs/design.md describes a faithful target-ISA interpreter specialized for the concrete program and passed to the stock checker for its ordinary analysis.

Diagnostic analysis complete: {finished}. Captured histogram and full-state output: {D}/. Background PID: {pid if alive else 'none'}. Estimated finish: {status['expected_finish']}. The run script analyzes the captured states and compresses the full-state log after analysis. status.json records the continuation and expected paths.

Exact next step: {next_step}

Blocker to landing: the named group has no acceptance gain. Dynamic evidence is {'available in histogram.json' if finished else 'being captured by the named background job'}.
'''
(O/'README.md').write_text(text)
result = f'''Production landed: none. Candidate retained: 21fa46ce4a Canonicalize dead upper byte lanes during x86 specialization.
Tetragon named group accepted 0/14 -> 0/14; refused 14/14 -> 14/14. Zero generated B, zero ordinary loads.
Retained refusal: 16,777,217 processed at B38037/P0x2361; frame 504 B rounded 512 B.
Static source evidence: selector P0x21b0/P0x235d, four Boolean stack slots and flag-producing comparisons feeding P0x234d–P0x2359; all 32 source addresses checked against retained proof P.
Permitted diagnostic capture: {D}; analysis complete {finished}; PID {pid if alive else 'none'}; expected finish {status['expected_finish']}; histogram {D/'histogram.json'}; full-state log compressed after analysis.
First attempt exited before loading because /var/tmp worktree was absent in guest; second invocation uses guest-visible shared verification source at {identity['verify_commit']}.
Worktree stack restored, matched saved candidate, saved and removed. No production change without measured evidence. Receipt: {O}.
Exact next step: {next_step}
Blocker: no named acceptance gain; {'dynamic evidence available' if finished else 'diagnostic job still running; continuation reads its outputs'}.
'''
for path in [R/'result.md', O/'result.md', Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xtetlimit58/result.md')]: path.write_text(result)
print(json.dumps(status))
