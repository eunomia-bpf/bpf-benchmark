atetframe253: whole-run capture of post-JJoagQ at 1c62a4d15b

Whole-run capture collected; full coverage False.
Production changes and production commits: zero; no landing. This session generated no B, made no index claims and performed no ordinary new load. The retained B at 1c62a4d15be89f6698fd9c7eccfff4d1d74d10ca remains refused: 16,777,217 processed instructions, stack 384 bytes, terminal B7878 / P0x190c. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. Its B sha256 is 894c43c49c3e6f56bdebca929693363658ae3f40ebb0f5cb6ab859019f651be1. Earlier B verdicts stay recorded independently.

P0x1900: 3575883 visits; B7519=19047 (0 distinct incoming states in rotating tail), B7520=19047 (0 distinct incoming states in rotating tail), B7522=19047 (0 distinct incoming states in rotating tail)
P0x1918: 3563308 visits; B8016=34121 (0 distinct incoming states in rotating tail), B8017=34121 (0 distinct incoming states in rotating tail), B8018=34121 (0 distinct incoming states in rotating tail)
P0x190c: 3548804 visits; B7762=17062 (0 distinct incoming states in rotating tail), B7763=17062 (0 distinct incoming states in rotating tail), B7764=17062 (0 distinct incoming states in rotating tail)
Prior B comparison: P0x1900 fc544ce3c9=2114819, 1c62a4d15b=3575883, P0x1918 fc544ce3c9=1918653, 1c62a4d15b=3563308, P0x1928 fc544ce3c9=2421720, 1c62a4d15b=560.

The diagnostic uses the existing Spark B and checker, identity-checked with the unchanged kernel, in one 16 GiB KVM guest. The direct processing-loop observer is do_check+0xa4, event atetframe253_insn. A combined observer captures counters and a 1 GiB rotating state log during this single diagnostic. Full-run coverage requires 16,777,217 visits, sequence 0..16,777,216, zero gaps and zero trace overruns/drops. Incoming-state counts are scoped to the rotating log and do not represent complete-run state coverage. Raw state data are compressed after capture.

Local checks passed: combined observer and counter reader C compilation; synthetic B3/B43181 counts and sequence; guest shell syntax; Python compilation; all three HTTP input downloads; exact B7878/P0x190c mapping against this BTF. The durable source map covers 62,618 instruction slots. The task worktree was used to restore candidate dependencies and render its source map; wt.sh drop saves those paths and removes the worktree, with no production edit selected.

Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.

Background: transfer server PID 1003039; collector PID 1006982. Remote diagnostic PID is in spark-relay/res/atetframe253-1.out and /home/yunwei37/kprog-verify/atetframe253/worker.pid; guest.pid and worker.log are in that remote directory. Expected archive /workspaces/kprog-raw/atetframe253/atetframe253-diagnostic-result.tar.gz; expected finish 5-15 minutes after relay launch. The finite collector allows 20 minutes from startup, analyzes once, commits the resulting receipt, and stops only this task's server. Handoff state includes relay acknowledgment. A timeout is recorded separately.

Exact next step: Read instruction-evidence.json restore_checkpoints and top_regions, including tail_state_differences. Select the next differing live value from this B only; restore 1c62a4d15b dependencies in a fresh wt.sh worktree on current master, preserve native semantics and the <=512-byte combined frame, record freeze evidence, implement, generate post-JJoagQ with that worktree gen.py under the 6 GB generation limit, bsame against retained B, claim/load/add each changed B once in a 16 GiB guest, and land only a named gain. Do not repeat this capture or the retained ordinary load.

Remaining work: select and implement the measured change; its ordinary comparison and verdict have not been generated. No timing or paper work.
