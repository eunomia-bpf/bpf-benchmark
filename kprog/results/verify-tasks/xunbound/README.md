# post-zoQSF2: P-side unbounded source offset

Tetragon `post-zoQSF2` remains refused. Named-program acceptance: **0/1 before, 0/1 after**. Production changes: 0 lines. The task's P-side completion condition is met by the instruction evidence below.

| Run | Generator commit | Refusal | Processed | Stack |
| --- | --- | --- | ---: | ---: |
| xcensus10, 20261203T1140Z receipt | 10bc606d7d8e499568df55f2004dc3906a2ffda0 | B23301: R4 unbounded memory access | 5000 | 336 |
| xunbound | 5033d260a389e7a71b48a3e326b2e8ac76f210f0 | B22590: R4 unbounded memory access | 4891 | 336 |

The new generation used a clean generator at the named commit. `bsame.py` reported different executable instructions and relocations, so the newly generated B received one per-program guest load (3 GiB, 2 vCPU, CPUs 8-19, one worker). Its B SHA-256 is `af3b10181d2afc660c070a4899af37aef31be9447745b58d631ebd1e78a9a3dd`. The verifier-tool snapshot is `5033d260a389e7a71b48a3e326b2e8ac76f210f0`; the latest kprog/verify change is `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The worktree and shared verification sources compared equal after the load.

## Instruction correspondence

Both refusing B instructions correspond to linked P `.text+0xfcb`, `mov rax,QWORD PTR [r15+rax]`, in `trusted_x86.proof.o`. In the request's original `request.native.o`, that is `.text+0x13c3` (`execve_send+0x1053`). The generated source records it at line 3244 for xcensus10 and line 3249 for xunbound.

The linked P performs:

- 0xf88: `add r15,0x140` (the map's process base).
- 0xf8f: `mov ecx,DWORD PTR [r14+0x1848]` (`event->exe.arg_len`).
- 0xf96: `mov eax,DWORD PTR [r14+0x184c]` (`event->exe.arg_start`); the 32-bit result zero-extends.
- 0xf9f..0xfa7: limit the length in ESI to 254. This does not constrain EAX.
- 0xfb3: `add r15,rax`, adding the unconstrained offset to the process base.
- 0xfb8 and 0xfbd select address sign paths; neither bounds the map-relative offset.
- 0xfc1..0xfc6 select an eight-byte copy and set its first copy index to zero.
- 0xfcb: load eight bytes from that address.

The current B reads the map offset at B20959..20961, zero-extends it, and adds it to the process pointer at B20975/B20982. At B22590, R4 is `map_value(execve_msg_heap, value_size=6224, off=320, var_off=(0;0xffffffff))`. The first eight-byte read would require the unsigned source offset to be at most 5896. P supplies no such restriction between the field load and this access. The local length limit remains present in B20964..20965.

The source statement is `off = event->exe.arg_start; ... probe_read(..., (char *)&event->process + off)` in `vendor/bpf/tetragon/bpf/process/bpf_execve_event.c:432-440`. `vendor/bpf/native-helpers.h:219-233` translates its kernel-address path into direct copy loads; the address-sign branch and copy loop in P follow that definition. This entry does not establish a smaller range for arg_start before using it. The standard per-program checker therefore has the same unconstrained offset that P actually loads from the map.

## Result and next step

Classify this request as **P-side: unbounded map-derived arg_start in the native kernel-copy path**. Keep its refused verdict and the frozen P. No generator transformation is justified by this evidence. This task's change to the named Tetragon acceptance count is zero; application-wide totals remain the coordinator census's responsibility.

Raw evidence: `/workspaces/kprog-raw/xunbound/` (requests.tsv, gen/, verdicts/, gen.log, load.log, compare.txt, native/request/source excerpts, and vlog-summary.tsv). The original P SHA-256 is `6902525f41a2adf1015bf879fa997c327e4b09159d33615cb43a0efc133e9288`.

Next: have the coordinator record post-zoQSF2 as P-side in the census and assign the next refused request. Start from this receipt's `instruction-evidence.txt` and the raw `verifier-excerpts.txt`; a future P change needs a separate instruction lifting the freeze. No background generation or load remains.
