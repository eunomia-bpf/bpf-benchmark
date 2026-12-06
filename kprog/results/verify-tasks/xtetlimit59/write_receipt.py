from pathlib import Path
import datetime
import json

R = Path('/workspaces/kprog-raw/xtetlimit59')
D = Path('/workspaces/repository/kprog/results/verify-tasks/xtetlimit59')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xtetlimit59')
pid = int((R/'pipeline.pid').read_text())
identity = json.loads((R/'identity.json').read_text())
status = dict(snapshot_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              production_landed=False, candidate_commit=identity['source_commit'],
              pipeline_pid=pid, pipeline_running=Path(f'/proc/{pid}').exists(),
              expected_finish_utc='2026-12-06T03:23:00Z (estimate)',
              worktree=identity['worktree'], worktree_ttl_hours=3,
              output_dir=str(R), stages={p.name:p.read_text().strip() for p in R.glob('*.exit')})
for name in ['frames', 'verdict']:
    if (R/(name+'.json')).exists():
        status[name] = json.loads((R/(name+'.json')).read_text())
if (R/'comparison.txt').exists():
    status['comparison'] = (R/'comparison.txt').read_text().strip()
(R/'status.json').write_text(json.dumps(status,indent=2)+'\n')
next_step = ('Read pipeline.log, generation.exit, comparison.txt, frames.json, claim.json and verdict.json after '
             f'PID {pid} exits. A different B receives one indexed load from this pipeline; reuse that verdict. '
             'If accepted, land xtetlimit59 with wt.sh land and update the receipt counts. If refused or the frame '
             'exceeds 512 bytes, record the result and save/drop xtetlimit59 with wt.sh drop. A same B or retained '
             'claim keeps its verdict; a busy claim defers. Preserve logs and remove only completed compiler '
             'intermediates. The worktree remains in use by the pipeline, with TTL ending near 06:09 UTC.')
result = f'''Candidate: {identity['source_commit']} Preserve cached scalar ranges across partial x86 stores.
Production landed: none. Tetragon named group accepted 0/14 -> 0/14; retained B refused 14/14 -> 14/14; candidate verdict pending.
Retained B at 21fa46ce4a: refused, 16,777,217 processed at B38037/P0x2361; frame 504 B rounded 512 B. No new capture.
Measured joins: B38008/B38026 tag nibble 0 or 9; B38007 cached low lane [0,1], B38018 raw fallback [0,4294967295], B38034 high lane [0,1] or [0,4294967295]. B38037 visited 1,219 times in 716,750 captured records.
P sources: selector P0x21b0/P0x235d/P0x2361; stores P0x227b/P0x22c2/P0x230a/P0x2349; loads P0x234d/P0x2351/P0x2355/P0x2359. source-joins.json retains flag producers.
Candidate keeps a valid full scalar cache before partial stores. 26,000 native-byte replacement equivalence cases pass. New source delta from retained candidate: 6 additions, 1 deletion; full commit restores 8-path candidate stack.
Background pipeline PID {pid}; expected finish 2026-12-06T03:23:00Z (estimate); outputs {R}. Generation alone has the 6 GB limit; guest loads are outside it.
Exact next step: {next_step}
Blocker to landing: first indexed checker verdict pending; no named acceptance gain established.
'''
if (R/'generation.exit').exists() and (R/'generation.exit').read_text().strip() == '0':
    detail = 'Generation completed: one B; bsame different; frame 504 B rounded 512 B; vindex claim reserved; first load running, no verdict at snapshot.\n'
    result = result.replace('candidate verdict pending.', 'candidate first load pending.') + detail
(R/'result.md').write_text(result)
(C/'result.md').write_text(result)
(D/'README.md').write_text('''# xtetlimit59: scalar interval joins before the selector reduction

Tetragon named group accepted 0/14 before and 0/14 at this snapshot. The retained B generated at 21fa46ce4a remains refused at 16,777,217 processed instructions, B38037/P0x2361, with a 504-byte frame rounded to 512 bytes. One candidate B was generated, bsame reports different, and its frame is 504 bytes rounded to 512 bytes. The verdict index reserved its first load, which is running at this snapshot.

The completed xtetlimit58/diagnostic2 capture contains 716,750 instruction visits at 2,800 distinct instructions. B38037 occurs 1,219 times. The hottest sampled instruction is B45856/P0x26c4, with 5,620 visits. Target samples show metadata nibble 0 or 9 at B38008/B38026; 0 selects native-byte reconstruction and 9 selects a saved full scalar word. B38007 retains a low lane in [0,1], B38018's raw fallback is [0,4294967295], and B38034's high lane includes both intervals. The 128-state sample limit applies to each instruction. These samples identify range widening and metadata joins; they do not establish the dominant cause of the global processing limit.

The source selector is loaded at P0x21b0, compared at P0x235d and branched at P0x2361. Four Boolean stores at P0x227b/P0x22c2/P0x230a/P0x2349 feed loads at P0x234d/P0x2351/P0x2355/P0x2359. source-joins.json names each setcc and flag producer. All 32 source addresses retain the predecessor's native-instruction validation.

Candidate 3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7 restores the retained lowering stack and preserves an existing full scalar cache across a partial scalar store. Other metadata tags reconstruct the old word from native bytes as before. Cache invalidation, native write and cache publication retain their order. The reference test uses native byte replacement across 26,000 combinations of widths, offsets, cache tags and deterministic full-width inputs; cached results equal the resulting native bytes. Existing tag 9 uses zero raw reads. Design reference: kprog/docs/design.md step 2 specializes the faithful interpreter for the concrete program before standard static checking.

The pipeline generates one representative B for the shared 14-request group, compares it against xtetlimit56 with bsame.py, checks the rounded frame sum and claims a different B through the verdict index. Retained or busy claims stop before loading. Guest verification source identity is recorded before loading. No second capture is scheduled. The candidate worktree remains in use by the background pipeline and is subject to its original 3-hour TTL. result.md and status.json give the PID and exact continuation.
''')
(D/'counts.tsv').write_text('application\trequests\taccepted_before\taccepted_after\tretained_refused\tcandidate_pending\nTetragon\t14\t0\t0\t14\t14\n')
for name in ['identity.json','status.json','result.md','measured-joins.json','validation.json','test_cache.c',
             'source-commit.txt','generation-start.utc','generation-end.utc','generation.exit','frames.json',
             'comparison.txt','context.json','claim.json','lookup.json','verify-identity.json','guest.exit',
             'verdict.json','add.json','load-driver.exit','write_receipt.py']:
    if (R/name).exists():
        (D/name).write_bytes((R/name).read_bytes())
print(json.dumps(dict(pipeline_running=status['pipeline_running'],stages=status['stages'],receipt=str(D))))
