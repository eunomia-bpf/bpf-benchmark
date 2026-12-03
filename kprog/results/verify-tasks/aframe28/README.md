# arm64 auxiliary frame checkpoint

Checkpoint 2026-12-03T22:38:58.143230+00:00. Counts cover the 49-request retained cohort. The last completed candidate is f7fce279b6. The fixed-read candidate a3a0a77a9a is generating. Its first completed request, post-TNNfTY, is executable-identical to the completed candidate and retains its refusal without another load; five requests remain generating or queued.

| Application | Before accepted | Last completed accepted |
| --- | ---: | ---: |
| tetragon | 0/33 | 0/33 |
| tracee | 3/16 | 3/16 |

post-TNNfTY: before B0, fp-520, 1 processed; completed candidate B40302, fp-520, 17020 processed. post-X3O2c5: before B226, fp-592, 197 processed; completed candidate B44519, fp-528, 10665 processed. post-dAr0f5 has executable-identical B to post-X3O2c5 and reuses that verdict. Compiled deepest frame references are fp-584 and fp-560 respectively. The three accepted controls post-NseALb, post-Rs1pDZ and post-nTe0IC retain identical B and their accepted verdicts.

The pending correction ends auxiliary lifetimes for fixed reads after an overlapping partial write or complete helper overwrite. Focused checks preserve complete saved scalars and unknown writes. Unknown-write and opaque-copy paths retain the full layout. The pending layout probe reports 20 cells for each named failing target. Production source changes are arm64_abi.py only, with four commits recorded in production-commits.txt; combined numstat: 88	8	kprog/arm64/micro-prog/arm64_abi.py.

Design sentence: kprog/docs/design.md describes specializing a faithful target-ISA interpreter into B for the stock verifier. Native P and the standard checker are unchanged. No P-side defect was established. No production commit from this checkpoint has landed.

The original worktree expired and the reaper saved all three patches under /workspaces/kprog-raw/worktrees-saved/kprog-aframe26-20261203T222715Z/. The fresh worktree /var/tmp/kprog-worktrees/kprog-aframe28 contains those patches as e5e1e6abc7, e4d8498dca, 00502131f5 and the fixed-read correction a3a0a77a9a.

programs.json retains every request id and first refusal. handoff.json sends memory-range refusals to arange and instruction-limit refusals to alimit. The frame group contains the three named targets. Raw generation, B, comparisons, logs and transport archives remain in /workspaces/kprog-raw/aframe22/aframe26/. The verification tool and source hashes are in provenance.json.
