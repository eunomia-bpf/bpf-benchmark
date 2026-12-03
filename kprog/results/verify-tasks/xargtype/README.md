# Tracee socket helper-key task: frozen native direct reads

Four named Tracee requests were generated from unchanged generator commit
`503e80373d8af4463cb297e1cc4388a4a71d5524` and loaded once each on 2026-12-03
00:23-00:24 UTC. The stock verifier's first refusal is now a direct read from
a scalar address in each program. The baseline's helper-key diagnostic is no
longer the first refusal. This task records the P-side completion condition.

| Application | Named requests | Accepted before | Accepted after |
|---|---:|---:|---:|
| Tracee | 4 | 0 | 0 |

| Program | Request | Original P PC | Proof-linked P PC | B instruction | Current diagnostic |
|---|---|---|---|---|---|
| `trace_security_socket_listen` | `post-BGAWas` | `0x1659` | `0x1650` | `92049: r2 = *(u64 *)(r3 +0)` | `R3 invalid mem access 'scalar'` |
| `trace_security_socket_connect` | `post-lMhRCh` | `0xc9e` | `0xc9e` | `60707: r4 = *(u16 *)(r5 +0)` | `R5 invalid mem access 'scalar'` |
| `trace_security_socket_bind` | `post-oQtfDS` | `0xc84` | `0xc88` | `21757: r3 = *(u16 *)(r4 +0)` | `R4 invalid mem access 'scalar'` |
| `trace_security_socket_setsockopt` | `post-ymB6y0` | `0x178b` | `0x1787` | `102764: r3 = *(u64 *)(r1 +0)` | `R1 invalid mem access 'scalar'` |

All requests are from `x86_kvm_corpus_20261201_143829_608812`.
Before means the per-program baseline at `kprog/results/verify-baseline-20261202`:
all four were refused with `R2 type=scalar expected=fp, pkt, ...` at map lookup.
After means this task's newly generated B. Other application counts come from
the coordinator's census; this task loaded these four programs.

## Instruction evidence

Listen and setsockopt call `bpf_get_current_task`, store its numeric result at
`event_data_map+0x7dd0`, reload that ordinary map value into RBX and compute
`R13 = RBX + 0xd70`. Their native sign test precedes a direct
`mov rax,QWORD PTR [r13]`. A numeric address reloaded from ordinary map data
has scalar type. The native sign test supplies its sign, rather than a typed
memory object. The rejected B reads use the same address and width.

Connect reads a numeric argument from the kprobe register context at `+0x70`,
adds four, tests its sign and executes `movzx eax,WORD PTR [rax]`. Bind reads
the numeric argument at `+0x68`, tests its sign and executes
`movzx r13d,WORD PTR [rax]`. Both B reads retain the 16-bit native width.
These are direct reads in frozen P; no probe-read helper occurs at these
native instructions. The four stock refusals are retained as P-side results.

`evidence.json` binds every result to original P, proof-linked P and B SHA-256,
the metadata hash, source commit, instruction PCs, source excerpts, and full
raw paths. The original and proof-linked failing instruction opcode bytes
match in each request. `post-*-P-evidence.txt` shows the producers and reads;
`post-*-B-evidence.txt` maps B debug lines to the generated native-instruction
statements. `verdicts/` keeps the complete current and baseline verifier logs.

## Execution and provenance

Generation used the task worktree's `kprog/verify/gen.py`, two workers on lab
CPUs 8-19. One 3 GB x86 guest used CPUs 18-19, two vCPUs and two loads at once,
with the baseline's recorded inner-map shapes. Verification-tool commit:
`90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`; actual loaded script hashes are in
`verify-sources.sha256`. Generation and guest logs are retained. Raw objects
and records remain under `/workspaces/kprog-raw/xargtype/`.

Sparse dependency preflights ended before producing B; their error records
remain in raw `gen/` and `gen-base/`. `gen-current/` contains the four complete
generations used for the loads. The transient task worktree was dropped after
packaging. This receipt is committed through the designated result-only
post-drop path. Production lines changed: 0. Test lines changed: 0.

Next: include these four P-side refusals in the coordinator's census. P remains
frozen; this task has no outstanding generator change.
