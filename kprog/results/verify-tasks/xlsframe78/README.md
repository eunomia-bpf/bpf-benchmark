# xlsframe78: numeric spill proof closure

Candidate 52f2606a217cd6ac6aa0aee984bbd76a6c13dc1c: Propagate numeric spill proofs across machine control flow.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused; new candidate generation in progress. Census owns application totals.
Prior B at c3e164cb2d refused at instruction 3 after 4 instructions: entry-frame initialization at -528, before P execution. Entry frame 528 bytes, helper 9 bytes, rounded call chain 576 bytes.
Retained post-layout MIR has 542 full-width components and 14 proven numeric components. Arithmetic, predecessor and spill proof closure retain that count in this diagnostic input; new pre-layout generation will measure the candidate's actual frame.
Checks passed: 72704 value-preservation executions across numeric/arithmetic, CFG edges, spill chains, discriminator and mixed-width cases, plus six call-clobber cases.
Generation PID 801810; output /workspaces/kprog-raw/xlsframe78/gen; expected generation finish near 2026-12-06T09:35Z based on the previous 1210.5-second generation.
Exact next step: finish.py consumes generate.exit, measures frames, compares with xlsframe77 B using bsame.py, reuses a same or indexed verdict, loads a newly reserved changed B once, indexes its verdict, lands on acceptance or saves/drops on refusal, and commits its final receipt. Read pipeline-status.json, summary.log via vlog.py, frames.log, and land.log or drop.log after the pipeline exits. Preserve indexed verdicts.
On a remaining frame refusal, measure original pre-layout numeric component store definitions and proof gaps before another lowering change. The retained post-layout input alone does not establish new frame savings.
Blocker: no retained acceptance for the new candidate yet. No new B has been loaded by this task.
Pipeline PID 803230; expected completion near 2026-12-06T09:40Z, including a possible first load and landing/save.
