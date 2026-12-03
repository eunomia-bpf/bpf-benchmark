# arm64 Tracee pointer-addition continuation

This receipt records an offline diagnosis of retained B and a snapshot of the inherited generation/load run at 2026-12-03 03:54:19 UTC. The inherited processes continue using the clean `aptradd5` worktree. This step performed zero new stock-verifier loads and changed zero production lines.

| Tracee scope | Accepted | Refused | Generation error | Pending generation | Pending load |
|---|---:|---:|---:|---:|---:|
| Original 44-program baseline | 0 | 44 | 0 | 0 | 0 |
| Retained unlanded predecessor candidate | 4 | 37 | 3 | 0 | 0 |
| Inherited aptradd5 run snapshot | 0 | 24 | 1 | 18 | 1 |

The inherited run generated B from `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07` with an empty recorded source diff. These are the inherited source's results, rather than a completed census at current master. The original Tracee application census remains the retained 62 accepted / 154 requests with P, plus 15 requests without P. This step did not run a new application census.

The 24 recorded refusals comprise 20 physical BPF stack writes beyond the frame limit, two processed-instruction limits, and two map-range limits. `programs.tsv` preserves one record per request with the first diagnostic, B index, processed instructions, generator commit and log hash.

For `post-1P8iCQ`, stock verification refused B index 49972: `invalid write to stack R10 off=-608 size=8`, after 7240 processed instructions. Independent decoding of the retained ELF confirms a physical BPF-frame write at offset -608 in `raw_tracepoint/trusted`. Its source correspondence is generated C line 2169. The retained native-P layout collector reports stack offsets -240 through 0, 30 words, 19 full-word read cells and zero unknown full-word reads. This identifies a real B representation stack-limit problem; this refusal does not establish a native-P stack bounds violation. `stack-attribution.json` retains P/B identities, the source correspondence, the decoded site, and the prior layout record. The checker remains unchanged.

The four requests accepted by the earlier unlanded candidate are refused in the inherited run: `post-7wxpvs` has a map-range refusal; `post-RMTm3H`, `post-bVURI0` and `post-lsLPcf` have physical-stack refusals. These measured changes block landing this inherited representation. They are comparisons with an unlanded candidate, not an attribution to an identified landed commit.

Verification identities: `kprog/verify/gen.py` commit `7af777daa2130dff6b77289e410a0e3e1cdbb473`; `verify_guest.py` commit `8991e944c9c63730bac0b60e84d43ad8ffc7a415`; `verify_b.cpp` commit `270188eed92fbcc3152e253a90ba61b86371f2b1`. The retained loader binary SHA-256 is `3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c`. Existing loader, guest and object records remain under `/workspaces/kprog-raw/aptradd2/aptradd5/`.

Production commit: none. Receipt validation decoded the retained B ELF and matched its refusal index, offset and object hash; no retained B was loaded again.

Next: consume the ongoing inherited generation/load run without duplicate loads; then generate B from the updated source in a task worktree and address any remaining physical B stack allocation in `kprog/arm64/arm64_sim_local_bpf.h` and `kprog/arm64/micro-prog/generate_micro_sim_proofs.py`. Start with `post-1P8iCQ`, the four previously accepted requests, this receipt, and the inherited `layout-read-audit.py`. Current master has later generator changes and has not been measured by this snapshot. Preserve the running `aptradd5` worktree until its processes finish; its recorded creation time is 03:02 UTC and the 3-hour reaper threshold is 06:02 UTC.
