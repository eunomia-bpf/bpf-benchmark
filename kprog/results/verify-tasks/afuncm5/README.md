# arm64 Tracee slice bound across an independent load

Production commit 65def896c795a74b527de3061e9ec3ad97b65abf preserves the
original-value bound when ordinary loads intervene between a high-slice
extraction and its comparison. Production change: 12 added lines, 1 removed
line in generate_micro_sim_proofs.py. Native instruction order, register
values, CMP flags and branch behavior are preserved. The selected equivalent
comparison was already implemented. X-form UBFX was already supported;
the intervening load prevented its selection.

Design sentence: kprog/docs/design.md, "用一个目标 ISA 的忠实解释器 I".
This specializes that interpreter with P's existing comparison; no new
program check or refusal is introduced.

| Application and named task requests | Before accepted / loaded | After accepted / loaded |
|---|---:|---:|
| Tracee: post-7wxpvs, post-HV0meE | 0/2 | 1/2 |

These are named-request observations. Application-wide counts come from
the coordinator census. The post-HV0meE after observation is retained from
afuncm2; its unchanged B was not loaded again. Cilium was outside this step.

post-7wxpvs: retained refusal B18283, R2 max value outside allowed memory
range, 10704 processed, stack 392. P 0x11b8 loads a halfword; 0x11bc extracts
bits 8..31; 0x11c0 independently loads x22; 0x11c4/0x11c8 compare the slice
with 124 and branch on HI. The equivalent original-value bound is 31999.
Its store at offset 137 reaches at most 32136 in a 32536-byte map value.
The candidate render keeps the load and emits CMP_LSR32 with limit 31999.
Fresh B was generated at abbcd000e7d544175897e685c441ba869d77031d, with a
clean source identity, and accepted once on spark-9773 in one KVM guest:
131166 processed, stack 392. The guest reported ACENSUS2_GUEST_STATUS:0
and powered down. The candidate's production patch matches the landed
patch by stable patch identity after rebase.

Focused render checks preserve the generic comparison when an intervening
load clobbers the source or slice, writes back its base, uses post-index
writeback, or has an alternate control-flow entry. Python compilation passed.

post-HV0meE: retained refusal B19455, R3 min value outside allowed memory
range, 51397 processed, stack 408. P allocates 256 bytes at 0x0 and forms
source sp+88 at 0xc20. The byte-copy loop has cap 4095 at 0xc2c/0xc30 and
repeats on nonzero at 0xc48, with only a 168-byte frame suffix available.
At 0xb0c/0xb10 an unchecked loaded word overwrites all eight source bytes;
0xb14's second load is overwritten at 0xb18. Earlier 0x770..0x7ac stores
also copy loaded words to sp+88..151 without a forced NUL. The intervening
map guards bound destinations, not this stack source. The native producer
and copy establish no in-frame length or terminating-NUL fact. Preserve
this P-side refusal. The diagnosis does not assert a concrete execution
beyond the frame. Instruction windows are in evidence.tar.gz.

Verification source identities are in provenance.json: gen.py
c6db3ef927932077af2c9cbe7b9507c483d222f9, verify_guest.py
8991e944c9c63730bac0b60e84d43ad8ffc7a415, verify_b.cpp
270188eed92fbcc3152e253a90ba61b86371f2b1. Provenance includes the candidate
source, input hashes, native-link and kernel identities. Fresh generations
and loads: 1 each. Performance runs: 0.

Exact next step: collect the coordinator's next master census observation
for post-7wxpvs and attribute this gain to 65def896c7. Start from
requests.tsv, provenance.json and evidence.tar.gz. post-HV0meE is recorded
P-side; further acceptance requires an existing native source-length or
termination fact beyond the retained producer instructions. The task
worktree was landed and removed; the task guest completed and powered down.
