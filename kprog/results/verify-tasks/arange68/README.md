# Arm64 range candidate restored on current master

Restored the three saved candidate commits onto master 77cf5f32eb, retaining the current bounded byte-copy iterator and canonical recurrent word subtraction. The detached task worktree is /var/tmp/kprog-worktrees/kprog-arange68; candidate source is 53223f8bc4d47fb9d83f999551d99683fc50aa4d. Restoration resolved the tag-layout conflict using the saved candidate layout and retained both freeze-open row groups. No production change landed.

| Application | Before accepted / total | After accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

The two named representatives remain post-3JT6pR and post-7d0EC6. Their retained candidate-205af34bb1 verdicts are refusals at B178062 after 11,156,120 processed instructions. This task has submitted zero loads and reserved zero index claims. Its new bytecode generation and comparison run is active; there are no new verdicts yet.

The pipeline starts generation with two workers on CPUs 8-19, under a 6 GiB generation-process limit. It then runs compare.py, which compares executable bytecode with bsame.py, measures frames, creates request contexts and performs index lookups. Guest loads are outside this pipeline and outside that memory limit. Logs and receipt data reside in /workspaces/kprog-raw/arange68; compiler intermediates are under /var/tmp/kprog-tmp/arange68. Restored commits are preserved in the object store and in /workspaces/kprog-raw/arange68/restored-candidate.patch.

The restored commits are:

53223f8bc4d47fb9d83f999551d99683fc50aa4d Pack arm64 stack tags while isolating copy destination
0aefebbc3d1b2dedce5ef62689492b4c6a5e3fcf Keep arm64 copy loop metadata in one helper frame
be50e07c6ede7204239be5beea7d00bcfc1994d3 Isolate arm64 copy destination tag state
