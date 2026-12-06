import hashlib,json,re,shutil,subprocess,datetime
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe250');T=Path('/var/tmp/kprog-tmp/aframe250');D=Path('/workspaces/repository/kprog/results/verify-tasks/aframe250')
D.mkdir(parents=True,exist_ok=True)
frames={}
for tag in ['repacked','remat2','recut3']:
 p=R/(tag+'-frames.log');q=R/(tag+'-live.log')
 if not p.exists() or not q.exists() or not q.stat().st_size:continue
 fs=[];objects=[]
 for line in p.read_text().splitlines():
  row=dict(re.findall(r'(\w+)=([^ ]*)',line))
  if line.startswith('object='):objects.append(row)
  if line.startswith('function='):
   row['resident_object_bytes']=sum(int(o['bytes']) for o in objects if o.get('kind')!='spill')
   row['spill_object_bytes']=sum(int(o['bytes']) for o in objects if o.get('kind')=='spill')
   row['resident_objects']=[o for o in objects if o.get('kind')!='spill']
   row['rounded_frame_bytes']=(int(row['final_stack_bytes'])+31)//32*32
   fs.append(row);objects=[]
 index=-1
 for line in q.read_text().splitlines():
  if line.startswith('function='):index+=1;fs[index].update(dict(re.findall(r'(\w+)=([^ ]*)',line)))
  elif line.startswith('witness_'):fs[index]['witness']=dict(re.findall(r'(\w+)=([^ ]*)',line))
 frames[tag]=dict(functions=fs,rounded_chain_bytes=sum(f['rounded_frame_bytes'] for f in fs))
(R/'frame-detail.json').write_text(json.dumps(frames,indent=2)+'\n')
ids=[]
for p in [Path('/var/tmp/kprog-tmp/aframe245/peak3-compact.bc'),Path('/var/tmp/kprog-tmp/aframe247/compact.bc'),T/'repacked-compact.bc',T/'remat-compact.bc',T/'recut-compact.bc',T/'optimizer-region']:
 if p.exists():ids.append(dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(R/'artifact-identities.json').write_text(json.dumps(ids,indent=2)+'\n')
shutil.copyfile('/workspaces/kprog-raw/aframe247/counts.tsv',R/'counts.tsv')
pending=[]
p=R/'recut3-active.json'
if p.exists():
 d=json.loads(p.read_text())
 if Path('/proc/'+str(d['pid'])).exists():pending.append(d)
(R/'background-jobs.json').write_text(json.dumps(pending,indent=2)+'\n')
nextstep='Read recut3-stages.json, recut3-frames.log and recut3-live.log after the detached boundary measurement completes. Compare its complete rounded chain with the 928-byte field-scheduled candidate. '
if 'recut3' in frames:
 nextstep='Compare the recorded recut3 rounded chain with the 928-byte field-scheduled candidate. '
nextstep+='Restore the ten commits listed below in one task worktree. Start from /var/tmp/kprog-tmp/aframe250/repacked-compact.bc for the selected scheduling candidate. Reduce the entry peak at do.body885908.i.i.i and the 179 bytes of resident storage outside its capture; its nonrematerializable spill lower bound is 304 bytes. Keep one helper and measure every rounded chain. Once all chains fit 512 bytes, integrate the selected modes into gen.py, generate eligible requests beginning post-5VMIVk, compare with bsame.py, claim and load each reserved changed B once, and land on named gains.'
commits='''92fca13ff8 Co-locate aggregate register storage across native-region boundaries (restore).
3acb92b40e Select native regions by their live SSA interface (restore).
c3125e0c21 Reuse snapshot loads within their proven memory versions (restore).
0718580cdd Share stable boundary snapshots through their source stack object (restore).
42a62ee80a Expose initialized pointer tables before native-region selection (restore).
230fc5b7cf Select a live SSA boundary around shared handler peaks (restore).
300e5b9734 Schedule private capture fields around their SSA definitions and uses (restore).
b73dda7f7f Preserve equal-address merges while scheduling immutable capture fields (restore).
6fda5b2f6b Schedule immutable capture fields independently of mixed addresses (+31/-14 production, +73/-1 fixtures, two freeze rows).
dd367296ea Rematerialize capture casts and constant address projections (+47/-7 production, +76 fixtures).'''
counts='bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349.'
jobs='No background jobs remain.'
if pending:
 d=pending[0];jobs=f"Detached boundary driver PID {d['driver_pid']}, current {d['stage']} PID {d['pid']}. Expected finish about 2026-12-06 22:31 UTC, based on aframe245's 303-second focused selection plus frame/live measurement. Outputs: /workspaces/kprog-raw/aframe250/recut3-stages.json, recut3-frames.log, recut3-live.log; compiler intermediate /var/tmp/kprog-tmp/aframe250/recut-compact.bc. Later stages use scratch executables and inputs, so removal of the source worktree does not stop them."
recut=''
if 'recut3' in frames:
 f=frames['recut3'];recut='\nBoundary measurement: '+str(f['rounded_chain_bytes'])+' rounded bytes, frames '+str([x['final_stack_bytes'] for x in f['functions']])+'.\n'
text='''# aframe250: field-specific capture proofs and rematerialization

Saved compiler candidates on base master 8145b38db6. No landing or new request verdict. Both changes follow kprog/docs/design.md's faithful (no-sanitization) interpreter sentence and operate before static checking.

'''+commits+'''

The field-specific proof closes the caller and helper capture-address graphs and enumerates every capture-relative offset through constant projections and address merges. Mixed accesses retain their original locations and all their possible writes participate in overlap checks. A unique exact initialization with no overlapping caller read or other write can be scheduled independently of mixed embedded fields. Nonconstant projections, address escapes, volatile accesses and unbounded or overflowing offsets retain the original schedule. The measured repacked capture schedules 12 stores and 71 uses.

The explicit --repack-remat mode recreates pure captured casts and constant projections from other captured SSA operands. It preserves source memory reads and their captured values. Dependency order is independent of capture field order. Synthetic clones carry no caller subprogram location. The measured input removes the two derived fields identified by aframe247; capture size becomes 184 bytes.

| Candidate | Entry/helper frames B | Rounded chain B | Entry/helper live peak B | Entry resident/spill B | Helper resident/spill B |
|---|---:|---:|---:|---:|---:|
| Retained aframe247 scheduled | 776/176 | 992 | 360/244 | 446/296 | 16/156 |
| Retained aframe247 repacked | 728/240 | 992 | 392/304 | 379/328 | 16/216 |
| Field-specific scheduling | 728/192 | 928 | 392/260 | 379/328 | 16/172 |
| Rematerialization and scheduling | 712/200 | 960 | 392/268 | 363/328 | 16/180 |

The selected measured candidate is field-specific scheduling at 928 rounded bytes. Its entry witness remains machine block 13170, do.body885908.i.i.i, COPY, slot 1551072r, with 392 live bytes in 52 registers. Its fixed-schedule nonrematerializable spill lower bound is 304 bytes. The helper witness is block 101, do.body784364.i.i.i, COPY, slot 14352r, with 260 live bytes in 33 registers and a 172-byte nonrematerializable spill lower bound. frame-detail.json records every resident object and both rematerialization witnesses.

All 61 fixtures agree over 65536 inputs at O0 and O2. Cases include mixed external roots, different capture offsets, cyclic PHIs, partial overlapping stores, escaping addresses, volatile observations, chained rematerialization, uncaptured operands, changed source memory and distinct debug subprogram scopes. LLVM verification passes for both completed measurements. DebugInfoFinder retains 238 types and 26 subprograms on the original and both changed inputs; both defined functions retain their subprogram attachments. Complete B generation and canonical BTF emission were not reached.

The initial rematerialization measurement stopped at LLVM verification with a caller debug location attached to a synthetic helper clone. The corrected source removes that location and adds the debug-scope fixture; remat2 and final stage logs retain the successful checks. The initial recut driver selected a missing intermediate and returned 2; a second driver recorded its correct input but ended before producing a stage result. recut3 is the separately logged boundary attempt. No request B or verifier load arose from these attempts.
'''+recut+'\nInherited application counts before -> after: '+counts+''' Twenty manifest requests still lack B. No request regeneration, bsame comparisons, index claims, guest loads or new verifier verdicts occurred. The completed rounded chains exceed 512 bytes.

Exact next step: '''+nextstep+'\n\n'+jobs+'\nRaw evidence: /workspaces/kprog-raw/aframe250/.\n'
(R/'README.md').write_text(text)
result='aframe250: field-specific capture proofs; saved candidates, no landing.\n\n'+commits+'\n\nFrames: 728/240 -> 728/192 B; rounded chain 992 -> 928 B. Rematerialization: 712/200 B, chain 960 B, capture 200 -> 184 B. Entry live peak remains 392 B at do.body885908.i.i.i; nonrematerializable spill lower bound 304 B. 61 fixtures x 65536 inputs agree at O0/O2. LLVM verification and debug inventories retained.\n'+recut+'\nCounts before -> after: '+counts+' Twenty manifest requests lack B. No new B, comparisons, claims, loads or verdicts.\n\nExact next step: '+nextstep+'\n\nBlocker: rounded chain 928 B exceeds 512 B. '+jobs+'\n'
result += '\nWorktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-aframe250-20261206T222726Z.\n'
(R/'result.md').write_text(result)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe250/result.md').write_text(result)
for p in R.iterdir():
 if p.is_file() and p.suffix in ('.md','.json','.tsv','.log','.py','.sh','.cpp','.txt'):shutil.copyfile(p,D/p.name)
print('receipt files',len(list(D.iterdir())),'chains',{k:v['rounded_chain_bytes'] for k,v in frames.items()},'pending',len(pending))
