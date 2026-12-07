from pathlib import Path
import json,gzip,csv,hashlib,shutil
R=Path('/workspaces/kprog-raw/vfhist3');D=R/'receipt';key='x86_kvm_corpus_20261201_143829_608812-post-x5cCW4'
ev=json.loads((R/'instruction-evidence.json').read_text());frame=json.loads((R/'frame-evidence.json').read_text());ev[key]['P_mapping']={'site':'generated entry prologue before native P','first_instruction':frame['first_refusal'],'evidence':'frame-evidence.json'};(R/'instruction-evidence.json').write_text(json.dumps(ev,indent=2));(D/'instruction-evidence.json.gz').write_bytes(gzip.compress((R/'instruction-evidence.json').read_bytes(),mtime=0))
p=D/'programs.tsv';rows=list(csv.DictReader(p.open(),delimiter='\t'));fields=list(rows[0])
for row in rows:
 if row['request']==key:row['P_mapping']=json.dumps(ev[key]['P_mapping'],sort_keys=True);row['evidence']='frame-evidence.json'
with p.open('w') as f:w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader();w.writerows(rows)
for name in ['start_generation.py','finalize.py','worktree-drop.log','lookup.log','inner.log','check-1.log','check-2.log','check-3.log','check-4.log','generate-0.log','generate-1.log','generate-2.log']:
 shutil.copy2(R/name,D/name)
readme='''Historical range, pointer-difference, inner-map and loop/frame request status

The exact union is 134 x86 requests: 39 scalar stack/subtraction requests, 15 pointer-difference requests, 89 inner-map-shape requests and three loop/jump/frame requests, with overlaps. programs.tsv names every request and its source lists. Before this session, 92 had retained acceptance: Tracee 73/95, Tetragon 18/38 and OTel 1/1. Every request's retained B/context pair was queried using vindex.py lookup; all 134 returned exit 0. The latest complete census reference is verify-census-x86/20261204T173059Z-refresh3. Its per-request status and indexed records are retained in inventory.json.gz.

Existing repair lines own 35 remaining requests: xframe, copyhelper, xpair and xtable. Each owner and its receipt or current task prompt is named in programs.tsv. The xtable line owns the six finite-table requests; the task prompt's list of example lines was supplemented by this recorded owner. Earlier accepted requests were neither generated nor loaded.

Seven requests without a retained acceptance or active owner were generated at landed master 510756d57cf59c7c233ff8c5b061027e0e746808 in the clean vfhist3 worktree. All seven generated successfully. Three workers used CPUs 8-19 and each generation inherited the 6 GiB address-space bound. Four B compare same with their most recent retained B under bsame.py, preserving their existing refusals without a load. Three B differ; lookup missed, claim reserved (exit 1), and each received one stock-checker load. Each indexed add returned exit 0. Guest loads ran outside the generation limit. Verification source was the same worktree commit; verify_guest.py bytes were asserted identical to the shared file used by the guest, and every indexed context pins the verify-b SHA256.

post-MbcWYu and post-xphN8u were accepted on their first changed-B loads. These two historical requests are absent from the latest complete census verdict table; the new observations belong to this named cohort, and aggregate census denominators were not changed. Named acceptance before/after: Tracee 73/95 -> 75/95; Tetragon 18/38 -> 18/38; OTel 1/1 -> 1/1; total 92/134 -> 94/134. The task's supplied aggregate remains a separate coordinator reference: x86 299/385, arm64 264/349. No census or arm64 run was performed.

post-2kO4j3, post-BGAWas, post-ZnDwkv and post-ymB6y0 retain their same-B interval refusals. Their native count subtracts two on a path allowing zero, then zero-extends the signed negative result for memset. instruction-evidence.json.gz maps these to P0x1727, P0xf8c, P0x146c and P0x1111, respectively, and cites xscalarmem16 and xrange7's source-path evidence. The last three current linked native proofs match xrange14's recorded SHA256 values. The original programs and checker remain unchanged.

post-x5cCW4 at 510756d57c is refused at B2 after three processed instructions: an eight-byte stack write at fp-520 in the generated entry prologue, before a native instruction executes. Its main section has 367822 instruction slots and direct frame offsets through 576 bytes; the single helper has 44 slots and 16 direct frame bytes. The checker log reports stack=480+0 at this early stop. The frame extent and early processed-stack value are distinct observations. frame-evidence.json and the BTF entry record pin this current generator cause. Its earlier B and refusal remain recorded separately.

Explicit inner templates were copied from each request's indexed load context. The initial automatic extraction could not locate a recorded template; the initial context error stopped before claiming a load. The corrected context covers every outer map. All original logs, comparisons, contexts, generation identities and load outputs stay under /workspaces/kprog-raw/vfhist3/; compressed observations and checker logs accompany this receipt.

No production change was made. The clean task worktree was saved and removed with wt.sh drop vfhist3 after the step completed. All generation and load jobs have ended, and all three reserved claims have indexed verdicts. Next: assign post-x5cCW4's 576-byte lowered frame to a focused frame-reduction task, preserving P and the combined 512-byte call-chain bound; start from the retained current B and its B2 entry-prologue evidence. The other 35 refusals continue in their named lines; the four native negative-length paths retain their recorded refusals.
'''
(D/'README.md').write_text(readme)
result='''vfhist3 completed the historical 134-request status and current-source refresh step.
Production changes: none. Receipt commit: see receipt-commit.log.
Named counts before -> after: Tracee 73/95 -> 75/95; Tetragon 18/38 -> 18/38; OTel 1/1 -> 1/1; total 92/134 -> 94/134.
All 134 retained lookups exit 0. Existing lines own 35 refused requests (xframe, copyhelper, xpair, xtable).
Seven current-source generations at landed 510756d57cf59c7c233ff8c5b061027e0e746808 succeeded. Four B compare same and kept their refusals with zero loads. Three changed B were each claimed, loaded once and indexed.
post-MbcWYu and post-xphN8u accepted; these historical requests are absent from the latest complete census verdict table, so aggregate census denominators were not changed.
post-x5cCW4 refused: B2, processed 3, fp-520 write before native P; direct main/helper frames 576/16 bytes, checker early stack=480+0. Current source/tool commit 510756d57c.
Four unchanged negative-length native paths remain refused: post-2kO4j3 P0x1727, post-BGAWas P0xf8c, post-ZnDwkv P0x146c, post-ymB6y0 P0x1111.
Next: assign post-x5cCW4 a focused frame-reduction task using /workspaces/kprog-raw/vfhist3/gen/x86_kvm_corpus_20261201_143829_608812-post-x5cCW4/trusted_x86.bpf.o and frame-evidence.json; reduce the generated prologue/storage while preserving P, compare changed B and load once. Existing 35 requests continue with their listed owners.
Supplied coordinator aggregate x86 299/385 and arm64 264/349 remains separate; no census run.
No background jobs or pending claims. Worktree vfhist3 saved/dropped at 2026-12-07T01:04:03Z. Blocker for post-x5cCW4: generated stack frame exceeds 512 bytes.
'''
(D/'result.md').write_text(result);Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/vfhist3/result.md').write_text(result)
manifest={str(p.relative_to(D)):hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.is_file() and p.name!='sha256.json'};(D/'sha256.json').write_text(json.dumps(manifest,indent=2));print('receipt finalized',len(manifest),'files')
