"""Write the completed first verdict and measured or pending diagnostic."""
import hashlib,json,shutil,struct,bisect,csv
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe161')
D=Path('/workspaces/repository/kprog/results/verify-tasks/xframe161');D.mkdir(parents=True,exist_ok=True)
load=json.loads((R/'load.json').read_text())
done=(R/'analysis.finished').exists()
summary=dict(request='post-0s9h2j',generating_commit=load['generating_commit'],verification_source_commit=load['verify_source_commit'],comparison=load['comparison'],claim_state='reserved',claim_exit=load['claim_exit'],new_ordinary_checker_loads=load['checker_loads'],verdict=load['status'],processed=16777217,terminal_B=329015,frame_bytes=472,rounded_chain_bytes=load['rounded_chain'],instruction_slots=load['instruction_slots'],production_landed=False,worktree_removed=True,diagnostic_analysis_complete=done,counts_source='Supplied task snapshot; no new census',counts={'Tetragon':{'named_before':'0/33','named_after':'0/33','application_before':'68/116','application_after':'68/116'},'Tracee':{'named_before':'0/19','named_after':'0/19','application_before':'132/165','application_after':'132/165'}})
records=json.loads((R/'btf.json').read_text());ix=[q['B'] for q in records];k=bisect.bisect_right(ix,329015)-1;exact=records[k]
while not records[k]['line']:k-=1
near=records[k]
source=Path('/var/tmp/kprog-tmp/xframe160/generation/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/generated/trusted_x86.bpf.c').read_text().splitlines()
context=[]
for i in range(near['line']-1,max(-1,near['line']-30),-1):
 if '/* 0x' in source[i] or source[i].strip().startswith('L_'):
  context.append(dict(line=i+1,text=source[i].strip()))
  if len(context)==2:break
summary['first_refusal_mapping']=dict(exact_BTF=exact,preceding_nonzero_BTF=near,native_context=context,scope='Closest preceding BTF line; line zero has no exact source attribution.')
if done:
 incoming=json.loads((R/'incoming-state-evidence.json').read_text());loops=json.loads((R/'loop-head-evidence.json').read_text())
 summary['incoming_states']=[{k:t[k] for k in ['B','observations','excluded_observations','distinct_alpha_states','distinct_shape_states']} for t in incoming['targets']]
 for t in summary['incoming_states']:
  if not t['observations']:
   t['distinct_alpha_states']=t['distinct_shape_states']=None
   t['coverage']='No reconstructed incoming observations; distinct states unavailable.'
 summary['leading_loop_heads']=[{k:l[k] for k in ['head_B','header_visits','body_visits','block_count']} for l in loops['loops'][:6]]
 visits={int(x['B']):int(x['visits']) for x in csv.DictReader((R/'diagnostic/visits.tsv').open(),delimiter='\t')}
 summary['POP_visits']=[dict(old_B=328545,old_visits=88681,new_B=329225,new_visits=visits[329225]),dict(old_B=328580,old_visits=88679,new_B=329274,new_visits=visits[329274])]
 summary['POP_state_coverage']='No retained instruction annotations at either new POP entry. Distinct incoming-state counts there are unavailable, not zero.'
 summary['diagnostic_exit']=int((R/'diagnostic/exit').read_text())
 summary['diagnostic_terminal']=json.loads((R/'instruction-evidence.json').read_text())['terminal']
 summary['jobs_running']=[]
 summary['compiler_intermediates_cleanup']='/var/tmp/kprog-tmp/xframe160 removed after completed instruction and source mapping; retained B and all raw logs remain.'
else:
 summary['jobs_running']=[dict(pid=int((R/'diagnostic/pipeline.pid').read_text()),output=str(R/'diagnostic'),expected_finish='2026-12-07T01:45:00Z')]
(R/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
text='''xframe161 result

B at 30582e4bc42bdf565c7f7102ebd3d0ad265189cc for post-0s9h2j differs
from retained B at 62a26f3d4a by bsame.py. Its first ordinary stock-checker
load is refused at the processing limit: 16,777,217 processed, terminal
B329015. The frame is 472+0 bytes; rounded chain 480 bytes; 336,547 slots.
vindex claim exit 1 reserved this B; one load and a durable refused add
completed. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.
The earlier B keeps its own refusal. No other request was generated or loaded.

The diagnostic launch first ended before the checker started because the
guest cannot see the container-layer worktree. Its exit-2 logs remain in
diagnostic-preload-failure. The corrected capture uses shared verify_guest.py
whose SHA256 equals the first load's version. It is the sole diagnostic
checker load for this changed B; its result is separate from the index.

No named request gained, so no production change landed. The inherited
xframe160 worktree was saved and dropped at 2026-12-07T01:36:39Z. Commits
6d9525e5fd (saved-cell lowering) and 30582e4bc4 (dead POP spills) remain
in the object store and /workspaces/kprog-raw/worktrees-saved/
kprog-xframe160-20261207T013639Z. No task worktree remains.

Before: 4,673 reconstructed incoming observations and 2,346 alpha states
at each old POP target B328545/B328580. Current POP annotations begin at
B329225/B329274; the preceding zero stores include fp-344/fp-352/fp-384.
Live Boolean results remain unchanged by the candidate's liveness rule.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
'''
if done:
 text+='''
The diagnostic and incoming-state analysis finished. Its terminal counters
also record 16,777,217 processed, B329015 and 472+0 frame bytes. The driver
exited 2; the full-state log contains the terminal counters even though the
small copied verifier log ends mid-state. No further load was performed.
See summary.json, loop-head-evidence.json, incoming-state-evidence.json
and target-mappings.json. Natural-loop visit totals include nested loops.

POP-entry visits before -> after: B328545 88,681 -> B329225 5,962;
B328580 88,679 -> B329274 3,454. The retained current full-state log has
no instruction annotations at either POP entry: distinct incoming-state
counts there are unavailable. No zero-state conclusion is drawn.

The enclosing natural loop B543 (nearest P0x116) accounts for 16,687,008
body visits and five header visits. Smaller heads B52933 (copy iterator
near P0x1444) and B52752 (copy iterator near P0x13f4) account for 59,646
and 59,054 body visits, with 2,046 and 1,553 header visits respectively.
The hottest source group with a nonzero line is line 5797's stack-SP
branch: 2,417,010 attributed visits. Its leading B329160/B329161 have
142,282 visits each. The first refusal B329015 has line-zero BTF; the
nearest preceding nonzero source is the P0x1553 call group, not an exact
instruction attribution.

B52752 has 76 reconstructed incoming observations, 76 alpha states,
19 numeric value-shape variants in R3/R9/fp-264/fp-336/fp-344/fp-352/
fp-416, and 38 variants in fp-392. R3 carries the string-map pointer
interval; fp-344/fp-352/fp-416 carry matching offset intervals, such as
384..391 and 392..399. These are observed differences, not dead values.
B51637 (nearest P0x1308) has 18 reconstructed observations and 18 alpha
states, differing in offset and remaining-count intervals. The leading
B543 and B52933 heads have no retained incoming annotations.

Exact next step: recover 6d9525e5fd and 30582e4bc4 in a fresh task
worktree. Map B52752's copy-loop pointer, offset, and remaining-count
spills to P0x13eb..13f4 and prove their live-byte/interval relationships
through the loop header before changing its lowering. Do not infer
deadness from matching abstract intervals. Preserve every live P value
and the <=512-byte rounded chain. Then generate only refused named
requests; bsame, claim and load each changed B once; land on a named gain.
The technical limit is missing incoming-state coverage at B543/B52933
and both POP entries, and an unproved P-to-spill relationship at B52752.
No infrastructure blocker or background job remains.
'''
else:
 text+=f'''\nDiagnostic PID {summary['jobs_running'][0]['pid']} is running; expected finish
2026-12-07T01:45:00Z. Outputs: /workspaces/kprog-raw/xframe161/diagnostic/
full-state.log.gz, visits.tsv, verdicts, exit, and finished.utc.
The diagnostic writes its log at the end of the checker call.

Exact next step: after diagnostic/finished.utc exists, run
bash /workspaces/kprog-raw/xframe161/finish_analysis.sh < /dev/null.
This attributes instruction visits and groups them by natural loop head
(backedges whose targets dominate their sources), then reconstructs incoming
states at the six leading heads and both POP boundaries, before/after dead
spill retirement. Nested-loop visit totals overlap and are labeled as such.
Read loop-head-evidence.json, incoming-state-evidence.json and target-mappings.json
before choosing the next change. Preserve live Boolean results and all P
values. Recover 6d9525e5fd and 30582e4bc4 in a fresh wt.sh task worktree only
when implementing that measured change. Remove /var/tmp/kprog-tmp/xframe160
after the mapping step; preserve raw logs and the indexed verdict.
Run write_receipt.py again and commit the completed evidence with commit.sh.
The capture is the only outstanding dependency; no further ordinary load is due.
'''
for p in [R/'result.md',D/'README.md',D/'result.md',Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xframe161/result.md')]:p.write_text(text)
names=['summary.json','load.json','candidate-layout.json','bsame.log','claim.log','add.log','context.json','worktree-drop.log','diagnostic-preload-failure.json','analyze.py','loops.py','state_targets.py','incoming_states.py','finish_analysis.sh','write_receipt.py']
if done:names+=['instruction-evidence.json','loop-head-evidence.json','incoming-state-evidence.json','target-mappings.json','state-targets.json','analyzer.log','loops.log','incoming-states.log']
for n in names:shutil.copyfile(R/n,D/n)
shutil.copyfile(R/'verdict-summary.log',D/'vlog.txt')
checks={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.is_file() and p.name!='artifact-sha256.json'}
(D/'artifact-sha256.json').write_text(json.dumps(checks,indent=2)+'\n')
print('receipt files',len(checks)+1,'analysis complete',done)
