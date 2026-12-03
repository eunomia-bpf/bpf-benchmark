# Arm64 Tracee generation and exploration-limit continuation

Generation source: `e32478ccfc636407a288294ed0fb049185f32852`, including
`ff1964cf87` (preserved arm64 basic-block labels). The worktree has no
production edits. Raw records: `/workspaces/kprog-raw/atrlimit11/`.

| App | Scope | Before accepted | After accepted | Newly loaded |
|---|---|---:|---:|---:|
| Tracee | post-BYpc61 | 0/1 | 0/1 | 1 |
| Tracee | named two requests | 0/2 | 0/2 retained/current | 1 |
| Tracee | named five-request group | 1/5 | 1/5 retained/current | 1 |

Application-wide and all-program counts remain with the coordinator census.
The pending request contributes no new checker verdict.

`post-BYpc61` generated B successfully in 651.8 seconds, serially on lab CPU 18
under `ulimit -v 16777216`. Its final backend invocation included
`-basic-block-sections=labels`; it emitted both B and the proof object.
The new B was loaded once in the existing Spark1 kernel under a task-owned
2 GiB KVM guest. The verifier refused at B231935 with
`BPF program is too large. Processed 16777217 insn`. The final summary records
stack depth 448, max_states_per_insn 7, total_states 1192518 and peak_states
12780. The retained baseline refused at B101875 with the same processed count.
The guest returned status 0 and powered off; the per-program load returned 2.

The refusal excerpt shows successive masks and comparisons for tag byte 0x0b
in stack words at fp-48 and fp-40. At B231929-B231935, R2 is known zero and
R1 is 0x0b000000000000; the refusing branch is `if r2 != r1 goto pc+5`.
This records the first refusal of the new B. The excerpt does not establish
P-side causation; mapping the state multiplication to P and generator code
remains open. The checker and P were unchanged.

Verification sources used: gen.py `7af777daa2130dff6b77289e410a0e3e1cdbb473`,
verify_guest.py `8991e944c9c63730bac0b60e84d43ad8ffc7a415`, and verify_b.cpp
`270188eed92fbcc3152e253a90ba61b86371f2b1`. The loader binary hash was
`9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e`.
`first-identity.json` records the Spark kernel and guest driver hashes.

## Next step

The same serial generation driver is still compiling `post-JKA8lH`.
Preserve PID 1303847 and its child processes. Its immutable source worktree is
`/var/tmp/kprog-worktrees/kprog-atrlimit11`; it was retained for this active
compilation, not dropped while the compiler is reading it. No production
commit needs landing. Check `/workspaces/kprog-raw/atrlimit11/generate.log`,
`generate.rc`, and `gen/*post-JKA8lH/gen.json` first. When generated, package
with `package.py second second.tsv gen` from the raw directory, transfer to
`/home/yunwei37/kprog-verify/atrlimit11/ws` on Spark1, and run the retained
`load.py second gen` once. The first request already has its one load; keep
that verdict. Then summarize its log with coordinator/tools/vlog.py and read
only the short refusing branch/register excerpt. Drop the clean worktree
with coordinator/wt.sh after generation completes and record that cleanup.

For a B-side complexity change, start from the retained first B, its debug
line table, `post-BYpc61-refusal.txt`, and
`kprog/arm64/trusted_specializer.py`. The two baseline summaries and native
request paths are retained in `requests.tsv`. P-side classification is open.
