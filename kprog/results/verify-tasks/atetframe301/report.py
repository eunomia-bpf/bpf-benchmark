from pathlib import Path
import sys,json,shutil,datetime
R=Path('/workspaces/kprog-raw/atetframe301');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe301');D.mkdir(parents=True,exist_ok=True)
collected=len(sys.argv)>1 and sys.argv[1]=='collected'
server=(R/'server.pid').read_text().strip();completion=(R/'completion.pid').read_text().strip() if (R/'completion.pid').exists() else 'not-started'
body='''atetframe301: post-BZEDvA processing-limit instruction and loop-state evidence.

Retained B at 2dd8bc3f02 is refused after 16,777,217 processed instructions at B25988 / P0x195c. It has 223,929 instructions and 472-byte deepest direct frame access. Verification source: f55068655d978551b0ed876817f976d2fa2e3992. That verdict remains indexed.

The retained log contains 8,380 instruction records and 2,197 distinct instruction indices. Its most-visited loop is B81298-B81313 (180 visits), the ordered word-copy loop P0x1984-P0x199c with fused entry P0x1980. At the latch, R2 has 179 forms, R3 180, R4 179, R5 180 and fp-136 180. R3 is the native W1 invariant bound; its minimum grows with the precise W9-derived comparison value while its maximum remains 4096. fp-136 has the same scalar identity and refinements as R3. R4 carries the next W9 counter. R3 and R4 are live on the backedge; R2 and R5 are overwritten before read. R1 is the destination base; fp-144 supplies the source base. The loop reads fp-144 and writes no direct frame slot. The bound spill fp-136 remains outside the loop's direct writes. Counts describe the captured retained log, not the complete checker traversal.

Restored candidate commits, saved and dropped rather than landed:
03644a7b37 Retain native word-copy counter and invariant bound through lowering.
435fc49ad5 Dispatch native copy lowering through the arm64 ISA module.
e818752031 Use native W induction for recognized word-copy loops.
They restore e52d7c980b, de025ff8ac and 673f007351 on master 2abb128280. Three focused tests pass, including 32,776 ordered-overlap memory/register/flag cases. No new production transformation, generation, comparison, claim or verdict load occurred.
Design basis: kprog/docs/design.md: a faithful ISA interpreter specialized to P, without inserted runtime checks.

'''
if collected:
 e=json.loads((R/'diagnostic-summary.json').read_text());top=e['top'][0];loop=e['loops'][0] if e['loops'] else None
 body+=f"The single permitted diagnostic was collected and analyzed. It records {e['captured_instruction_visits']:,} instruction visits and {e['distinct_instructions']:,} distinct indices. Most visited: B{top['B']} / P{top.get('P')} ({top['visits']} visits). "
 if loop:body+=f"Dominant recorded loop: B{loop['head']['B']}-B{loop['latch']['B']}, native labels {loop['head'].get('P')}-{loop['latch'].get('P')}. "
 body+='diagnostic-summary.json records head/latch state fields and examples; diagnostic-histogram.tsv records all observed indices. This diagnostic preserves the indexed verdict.\n\n'
 body+='Exact next step: restore the saved candidate chain in a fresh task worktree; read diagnostic-summary.json and loop-liveness.json, then change the measured loop lowering so its compared native value supplies the induction and its addresses derive from invariant bases plus that value. Preserve native W wrapping, ordered memory accesses, registers, flags and frame bytes. Generate only post-BZEDvA under the generation-only 6 GB limit, compare against the retained 2dd8bc3f02 B with bsame.py, claim each changed B, load it once in a 16 GiB guest, and land only when the named request gains. Do not repeat the diagnostic.\n'
else:
 body+='The single permitted diagnostic is running in the Spark 16 GiB guest. It uses the retained B and existing verification source; it does not create a new indexed verdict. The input archive, diagnostic source, exact local B and verification identities are retained in raw output.\n\n'
 body+='Exact next step: collect the one in-flight diagnostic with python3 /workspaces/kprog-raw/atetframe301/collect.py after its archive arrives; read diagnostic-summary.json and diagnostic-histogram.tsv, then restore the saved chain and implement convergence at the measured loop with native semantics kept. Generate only post-BZEDvA, compare against the retained B with bsame.py, claim each changed B, load once and land on a named-request gain. Do not dispatch another diagnostic.\n'
body+=f'''\nNamed application counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Blocker: {'none; measured diagnostic evidence is recorded' if collected else 'the full diagnostic output is not yet uploaded; subsequent lowering depends on it'}.
Background processes: Workspace transfer server PID {server}, collector PID {completion}; Spark worker PID 2179713 and guest PID 2179720. PIDs describe launch records; check existence before acting. Expected diagnostic finish: within 15 minutes of dispatch near 09:42 UTC on 2026-12-07; collector deadline about 10:10 UTC. Server endpoint: http://10.42.1.20:57301/. Relay poll: spark-relay/res/atetframe301-2.out. Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe301-20261207T094421Z. No task worktree remains.
Raw output: /workspaces/kprog-raw/atetframe301; candidate B: /workspaces/kprog-raw/atetframe296/gen.
'''
for p in [R/'result.md',D/'README.md',Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/atetframe301/result.md')]:p.write_text(body)
for n in ['analyze.py','collect.py','completion.py','report.py','diagnose.py','state_log.c','retained-summary.json','retained-histogram.tsv','retained-analysis.log','loop-liveness.json','restored-tests.log','diagnostic-summary.json','diagnostic-histogram.tsv','diagnostic-vlog.txt','complete.json']:
 p=R/n
 if p.exists():shutil.copy2(p,D/n)
print('Receipt written; diagnostic', 'collected' if collected else 'in flight')
