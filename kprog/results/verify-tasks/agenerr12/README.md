# Arm64 scalar probe-read state separation

Candidate `11e62fa2f2bdc0970e9124dbda028468624939c9` changes 8 production lines added and 7 removed in `kprog/arm64/arm64_sim_local_bpf.h`, plus one freeze-open row. It changes the existing scalar kernel read into a global typed subprogram with its caller-owned eight-byte destination. The base address crosses the call as a scalar; displacement addition retains its 64-bit arithmetic. Width selection, helper reads and returned bytes are unchanged. This follows the design's ordinary pointer-operation mapping. The candidate is committed in the task worktree and has not landed.

| Application | Named requests | Retained accepted before | Retained accepted after | Retained refused | Candidate verdicts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tracee | 3 | 0 | 0 | 3 | 0 |

The named requests are post-BYpc61, post-JKA8lH and post-xKDiTz. Their retained candidate at `1a3452e97f` reached 16,777,217 processed instructions. BYpc61 and JKA8lH report max_states_per_insn 194, total_states 1,304,389 and peak_states 17,625. xKDiTz reports 191, 1,251,859 and 18,313 respectively. These verdicts remain with their retained bytecode.

Reconstructing the retained generator's rendering in memory maps generated line 50137 exactly to native instruction 0x41fc, `ldr x8, [x13]`, for BYpc61 and JKA8lH. Original debug information identifies native-helpers.h:231 and its filesystem.h:96 caller. The nearby native comparisons at 0x4208 and 0x4210 implement filesystem.h:227 and its mount-parent test. For xKDiTz, generated line 52940 maps to native 0x45bc and filesystem.h:244, the path-component string-length increment.

The enclosing source traversal is filesystem.h:223-262. Its component steps retain dentry/mount equality alternatives and a variable buffer offset derived from string-read outcomes. At retained B20505 the frame includes fp-296=scalar(id=1293767,umin=0x7fffffffffffffe8,umax=0xffffffffffffffe7), unconstrained fp-256 and fp-320, fp-304 with unsigned 32-bit range, and fp-344 in [1,4095]. B20506 refines R6 through equality with fp-296; B20509 compares the other two saved values. These values remain live in subsequent component and exit decisions. The retained log has one final state at B20505, so it does not establish a specific failed cache comparison. The candidate separates inline scalar-read checking from these caller states; the acceptance effect awaits generation and first-load verdicts.

`git diff --check` and the worktree commit hook passed. Generation runs three workers on CPUs 8-19 with the 6 GiB limit scoped to generation. No candidate has been compared, claimed or loaded in this session. Raw evidence and generation logs remain in `/workspaces/kprog-raw/agenerr12`. `state.json` records the live generation identifiers and estimate. No timing runs were started.
