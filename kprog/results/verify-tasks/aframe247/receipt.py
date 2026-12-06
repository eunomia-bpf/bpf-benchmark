import hashlib,json,re,shutil
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe247'); T=Path('/var/tmp/kprog-tmp/aframe247')
D=Path('/workspaces/repository/kprog/results/verify-tasks/aframe247');D.mkdir(parents=True,exist_ok=True)
frames={}
for stage,prefix in [('scheduled',''),('repacked','repacked-')]:
 fs=[];objects=[]
 for line in (R/(prefix+'frames.log')).read_text().splitlines():
  row=dict(re.findall(r'(\w+)=([^ ]*)',line))
  if line.startswith('object='):objects.append(row)
  if line.startswith('function='):
   row['resident_object_bytes']=sum(int(o['bytes']) for o in objects if o.get('kind')!='spill')
   row['spill_object_bytes']=sum(int(o['bytes']) for o in objects if o.get('kind')=='spill')
   row['resident_objects']=[o for o in objects if o.get('kind')!='spill']
   row['rounded_frame_bytes']=(int(row['final_stack_bytes'])+31)//32*32
   fs.append(row);objects=[]
 index=-1
 for line in (R/(prefix+'live.log')).read_text().splitlines():
  if line.startswith('function='):index+=1;fs[index].update(dict(re.findall(r'(\w+)=([^ ]*)',line)))
  elif line.startswith('witness_'):fs[index]['witness']=dict(re.findall(r'(\w+)=([^ ]*)',line))
 frames[stage]={'functions':fs,'rounded_chain_bytes':sum(x['rounded_frame_bytes'] for x in fs)}
(R/'frame-detail.json').write_text(json.dumps(frames,indent=2)+'\n')
ids=[]
for p in [Path('/var/tmp/kprog-tmp/aframe245/peak3-compact.bc'),T/'compact.bc',T/'repacked-compact.bc',T/'optimizer-region']:
 ids.append(dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(R/'artifact-identities.json').write_text(json.dumps(ids,indent=2)+'\n')
shutil.copyfile('/workspaces/kprog-raw/aframe245/counts.tsv',R/'counts.tsv')
text='''# aframe247: private capture scheduling and resident storage

Saved compiler candidates; no landing. Base master e3f30b9994. Restored dependencies: 095e9e3865 (1d71d2f078), b5eb39a54d (1454f967fb), 684c5b72d0 (1ef7751399), c664bc1dda (b47f9539e7), c2f6c19f23 (56cd252ce4), 5068a8d24e (7d14075230). Candidate 28580c72cb adds an explicit --schedule mode. Candidate 4789bb47c2 additionally recognizes equal-address merges. These changes follow the faithful (no-sanitization) interpreter requirement in kprog/docs/design.md and operate before static checking.

The scheduling proof follows every use of the private capture address. Constant projections, direct nonvolatile accesses and proven equal-address merges retain their exact field offsets. Other escapes or address merges preserve the original schedule. A field moves only when its unique caller store dominates the helper call, the caller has no overlapping read and neither function has another overlapping write. Its store moves after its value definition; its helper reads are rematerialized in use blocks, with PHI reads in predecessor blocks. No source load from potentially changing pointee memory moves. The helper ABI, native program and checker stay as they are.

| Measurement | Entry/helper frames B | Rounded chain B | Entry/helper live peak B | Resident B | Spill B |
|---|---:|---:|---:|---:|---:|
| Retained aframe245 focused input | 792/304 | 1120 | 360/368 | 462/16 | 296/280 |
| Private capture scheduling, 28580c72cb | 776/176 | 992 | 360/244 | 446/16 | 296/156 |
| Existing repacking then scheduling, 28580c72cb | 728/240 | 992 | 392/304 | 379/16 | 328/216 |

Scheduling moves 25 stores and 191 uses on the retained focused input. The original 45 semantic fixtures agree over 65536 inputs at O0/O2. The equal-address extension has 47 passing fixtures, adding same-address and distinct-address selects. Existing cases also cover PHI uses, mutable fields, escaped addresses, volatile accesses and caller reads. LLVM verification passes for both measured inputs. DebugInfoFinder reports 238 types and 26 subprograms on the retained input and both changed inputs; both defined functions retain their subprogram attachments. This inventory uses DebugInfoFinder; aframe245's separate reachable-metadata diagnostic recorded 278 types. Complete B generation and canonical BTF emission were not reached.

Repacking embeds 13 objects and keeps the 200-byte capture. Its changed address graph contains mixed captured and original stack addresses. For example, arrayidx428593.sink.i.i.i.sroa.speculated in do.body732630.sink.split.i.i.i merges capture offset 0 with __a64_x12.sroa.0; the latter has a different root. The complete graph has 5561 caller addresses and 50 helper addresses. The equal-address extension correctly moves zero stores and zero uses on this repacked input, so it receives no repeated frame measurement. graph-summary.json records the diagnostic categories and examples; graph.log retains the complete address-graph diagnostic.

The remaining scheduled entry witness is do.body885908.i.i.i, machine block 13170, slot 1581776r, COPY: 360 live bytes in 48 registers, with a 272-byte fixed-schedule lower bound for nonrematerializable spills. Its 446 resident bytes include the 200-byte capture. The helper witness is do.body784364.i.i.i, block 101, slot 15328r, COPY: 244 live bytes in 31 registers, with a 156-byte nonrematerializable spill lower bound. Repacking retains both IR witness blocks, with live peaks 392/304. frame-detail.json records every resident object and the measured witnesses.

Capture inventory records 25 fields. Two scalar fields can be considered for ordinary rematerialization: byte offset 64 is ptrtoint of the value stored at offset 128; byte offset 120 is a constant GEP from the pointer stored at offset 88. The remaining interface includes original stack addresses, live PHIs and five output locations. No claim that the mutable fields are interchangeable is made.

Inherited application counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty manifest requests still lack B. No request was regenerated or loaded, no bsame comparison or index claim was made, and no new verifier verdict was recorded. The measured rounded chains remain above 512 bytes.

The first equal-address test attempt used the earlier executable after compilation failed due to an unintended edit outside the scheduling function. The edit was corrected, compilation succeeded and all 47 fixtures passed in merged2-stages.json. That attempt generated no request B and made no load. Driver 476759 was stopped during the failed build; its build process ended. Each completed frame measurement remains in its own log and stage record.

Exact next step: restore the eight saved commits and use /var/tmp/kprog-tmp/aframe247/compact.bc (identity in artifact-identities.json). Reduce resident storage and the entry live peak at do.body885908.i.i.i. For combining repacking and scheduling, prove field-specific immutable accesses separately from embedded fields whose addresses merge with other stack objects, preserving every possible write; the present whole-capture proof deliberately retains those schedules. Rematerializing the two derived capture fields and selecting a replacement boundary enclosing the entry witness are additional measured candidates. Keep one helper. Measure each changed input's complete rounded chain and check O0/O2 fixtures. Once every chain fits 512 bytes, integrate the selected modes into generation, generate eligible requests starting post-5VMIVk, compare with bsame.py, claim and load each reserved changed B once, record verdicts and land on named gains. The scheduling mode is explicit and is not selected by gen.py.

Raw evidence: /workspaces/kprog-raw/aframe247/. No guest jobs, claims, background jobs or transfer servers remain. Task worktree is saved and removed; retained compact input remains a compiler intermediate for the next step.
'''
(R/'README.md').write_text(text)
result='''aframe247: measured capture scheduling; saved candidates, no landing.

Commits:
095e9e3865 Co-locate aggregate register storage across native-region boundaries (restore).
b5eb39a54d Select native regions by their live SSA interface (restore).
684c5b72d0 Reuse snapshot loads within their proven memory versions (restore).
c664bc1dda Share stable boundary snapshots through their source stack object (restore).
c2f6c19f23 Expose initialized pointer tables before native-region selection (restore).
5068a8d24e Select a live SSA boundary around shared handler peaks (restore).
28580c72cb Schedule private capture fields around their SSA definitions and uses (+105 production, +60 fixtures, two freeze rows).
4789bb47c2 Preserve equal-address merges while scheduling immutable capture fields (+15/-1 production, +9/-3 fixtures).

Frames entry/helper: 792/304 -> 776/176 B; rounded chain 1120 -> 992 B; live peaks 360/368 -> 360/244 B. Entry resident/spill 446/296 B; helper 16/156 B. Existing repacking embeds 13 objects: frames 728/240 B, rounded chain 992 B, peaks 392/304 B. Capture remains 200 B. Mixed roots at arrayidx428593.sink.i.i.i.sroa.speculated keep the repacked schedule. Forty-seven fixtures x 65536 inputs agree at O0/O2; LLVM verification and debug attachments retained.

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty manifest requests lack B. No generation, comparisons, claims, loads or new verdicts.

Exact next step: restore all eight commits; start from /var/tmp/kprog-tmp/aframe247/compact.bc. Reduce entry resident storage and the live peak at do.body885908.i.i.i. Prove immutable fields separately from embedded fields with mixed address roots, preserving every possible write; consider rematerializing capture offsets 64 and 120 from fields 128 and 88, or replacing the boundary around the entry witness. Keep one helper and check every rounded chain. When all fit 512 B, integrate the selected modes into gen.py, generate eligible requests beginning post-5VMIVk, compare, claim/load changed B once and land on named gains.

Blocker to generation/landing: rounded chain 992 B exceeds 512 B. No background jobs, claims or guest jobs remain. Raw evidence /workspaces/kprog-raw/aframe247/. Worktree saved and removed.
'''
(R/'result.md').write_text(result)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe247/result.md').write_text(result)
for p in R.iterdir():
 if p.is_file() and p.suffix in ('.md','.json','.tsv','.log','.py','.sh','.cpp','.txt'):
  shutil.copyfile(p,D/p.name)
print('receipt files',len(list(D.iterdir())))
print('measured chains',{k:v['rounded_chain_bytes'] for k,v in frames.items()})
