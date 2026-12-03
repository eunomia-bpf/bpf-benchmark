# arm64 Tracee halfword range preservation

Production cc828d9778cad38877a74d970fa0a9d7740f018d landed and pushed through wt.sh; its task worktree was removed. The arm64 B generator adds 50 lines. kprog/docs/design.md:134 specifies specializing the faithful interpreter to P, compiling its simulation C to B, and submitting B to the stock verifier.

The candidate expresses P's existing UBFX/CMP/B.HI guard on the low-halfword operand of its following UXTH address. For amount a and bound b, ((s & 65535) >> a) > b is equivalent to (s & 65535) > (((b+1) << a)-1), with a+bits=16, 0<a<16, and b within the original slice width. Source and CMP flags remain intact. Fusion checks contiguous instructions and incoming branch targets.

New B was generated at 54e63940a656f0665367138b72ec09b1c024d061 plus candidate.patch using the task worktree's gen.py. Verification directory revision: c6db3ef927932077af2c9cbe7b9507c483d222f9; verify-guest-commit.txt identifies the guest script revision. manifest.json records hashes of inputs, B, proof object, loader and guest script. B was loaded once in one Spark1 KVM guest, kernel 7.0.0-rc2+. The guest log records completion and poweroff.

| Request | Baseline | New B | Processed before / after |
|---|---|---|---|
| post-OS7OZf | Refused B912, range maximum | Accepted, stack 144 | 135822 / 201674 |

| Application / cohort | Before | After this step |
|---|---|---|
| Tracee named request | 0/1 accepted | 1/1 accepted |
| Tracee 21-request range group | 0/21 baseline | 1/1 freshly evaluated; 20 pending on this base |
| Tracee application | Baseline census 62/154 | Current full census unmeasured |
| Tetragon | Baseline census 49/114 | No request loaded; current census unmeasured |
| Katran | Baseline census 1/1 | No request loaded; current census unmeasured |
| Cilium | Baseline census 10/27 | No request loaded; current census unmeasured |
| BCC | Baseline census 22/23 | No request loaded; current census unmeasured |
| OTel | Baseline census 4/6 | No request loaded; current census unmeasured |

The previous atrrange18 B keeps its own accepted run (435794 processed, stack 104). This run records newly generated B at its own source revision. The named problem has one baseline gain and no accepted loss. Python syntax compilation, git diff --check, and the stock-verifier load passed.

One generation/load/landing step is complete. Next create a task worktree on master, where this range patch is already landed, and generate/load the eight previously frame-refused range requests once each: post-RWetOk, post-3mXO9a, post-B0KoCB, post-B8AtyB, post-BaOvv0, post-FALQqL, post-HjFXMH and post-NKrkzP. Start from atrrange18/load-diagnostic.json and baseline requests.tsv. The coordinator census supplies full application counts.

atrrange14 generation launcher 1319539 and gen.py 1319542 remained active at handoff. Preserve them until generation.rc appears and both processes end; then drop atrrange14 through wt.sh. Four pending old-source requests retain their once-only load opportunity; start from atrrange18/pending.tsv. The two processed-limit cases start from atrrange17/load-diagnostic.json. No timing run was made.
