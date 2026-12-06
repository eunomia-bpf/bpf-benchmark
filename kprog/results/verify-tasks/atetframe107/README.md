Arm64 Tetragon scalar spill storage, 2026-12-06T05:37:50Z

Production candidate commits (unlanded until a gained acceptance):
- 7eb1c201a3: restore measured spill-byte candidate.
- 66cd3f3bb0: reconstruct known-one spill paths before pointer conversion.
- 5dabbbfed1: restore clipped native stack-release lifetimes.
- 8ccf48828484c1f4cab34d642a3f16126375d929: pack locally proved byte spills into disjoint frame bytes (45 shaping lines changed, 26 test lines changed, two freeze rows). Sixteen focused tests pass.

At native P0x444, P calls bpf_tail_call: x0 is copied from x19 at P0x438, w2 is scalar index 3 at P0x43c, and x1 is the relocated kprobe_calls map at P0x440. P has no addition of two pointers there. The retained de40d05273 B reaches an arena-base plus context-pointer addition at B221951 after its context discriminator loses scalar facts beside an adjacent half-word store. This is a demonstrated lowering precision loss. instruction-evidence.json retains the instruction mapping.

The 66cd3f3bb0 B received one indexed refusal at B54043, processed=10231, reached stack=512. It remains attached to that source and B. Its context value is reloaded from fp-176 and the discriminator from fp-204 before the alternative arena-offset branch. No earlier B was loaded again.

Private cell 622 stores a value masked by 15. Byte storage reduces the diagnostic full frame from 516 to 512 bytes and moves this cell from fp-516 to packed cell 471+5, physical slot 29, byte fp-251. Unknown values, partial/escaped cells and full-width values retain their original widths. The generated candidate's minimum direct fp access is -504; zero direct accesses lie below -512. This source also includes the restored clipped release lifetimes.

Candidate 8ccf48828484c1f4cab34d642a3f16126375d929: refused. Disposition: task worktree retained for the pending step.
Comparison: different: btf rel .relkprobe/trusted sec kprobe/trusted
Verifier source: c65d03ba6587a59916d4e33853e8757c12664b10.
/workspaces/kprog-raw/atetframe104/bytes/results/atetframe107-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B57234	R2 pointer += pointer prohibited	processed=10220	stack=504

| Application / named scope | Accepted before | Accepted after on landed source |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 |
| BCC, Cilium, Katran, OTel, Tracee | No named requests | No named requests |

The other fifteen requests retain their recorded verdicts. These are named-scope counts, not an application census. post-JJoagQ keeps its 6a8eac8566 refusal at B12233/P0x1400; its continuation can apply the byte-width storage change while tracing the SP interval. No post-JJoagQ B was regenerated here.

Next step: Collect the pending bytes/ pipeline first verdict, then run bytes/finalize107.py --complete to land on a gained acceptance or save/drop. Trace the context tag reaching the tail-call conversion at native P0x444. The 66cd3f3bb0 B reloads its tag from fp-204 and its context pointer from fp-176 before the alternative arena-offset path. Preserve the tag/value relation through spill packing; retain all source helper arguments and predicates. Restore the saved candidate chain ending 8ccf48828484c1f4cab34d642a3f16126375d929 in the next task worktree, compare the changed B and load only on a new reserved claim.
Raw output: /workspaces/kprog-raw/atetframe104/bytes/. State: {'state': 'complete', 'verdict': 'refused', 'detail': 'one changed B loaded once and durably indexed; review result, then land on gain or save/drop'}. Generation PID: 543896; pipeline PID: 545310; server PID: 550648. Expected first-verdict completion: within ten minutes of the detached finalizer start; relay/result availability decides the actual time. Claims remain recorded until the verdict is added.
