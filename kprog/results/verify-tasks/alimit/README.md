# Arm64 bounded byte-copy iteration

Production commit: c24e54641ecf2b303096d787ab232b453850f58a. Production change: four added lines, two removed.
Pass 4 in kprog/formal/c/VerifierLoopShaping.h inlines the existing bounded
byte copy and enumerates its zero-based span with the standard numeric iterator.
The byte accesses, per-byte fault outcomes, zero-byte exit, returned count/byte
and caller register/flag reconstruction remain in place.
Design: kprog/docs/design.md, verification specializes the faithful interpreter
into B and submits B to the stock verifier. Native P and the checker are unchanged.

| Application | Named scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | 15 requests in per-request.tsv | 0/15 | 1/15 |

post-MK9IhI is accepted: 4,993,424 processed instructions, stack 272.
Thirteen requests retain exploration-limit refusals at 16,777,217 processed
instructions. post-VOLYpk refuses a stack store at B13368, fp-520.
Other applications were untested. Whole-application counts remain census-owned.

All 15 generations succeeded at base 958b9cca08 plus candidate.patch. All 15 B
differ from their retained B under bsame.py. Every candidate has one executable
program function and an empty .text. All 15 native proof objects are byte-identical
to their retained proof objects (proof-identity.json). The task changed no P.

Each B received one stock load producing a checker verdict, using the existing
512 MiB log-buffer utility /workspaces/kprog-raw/azcopy4/bin/verify-b, SHA256
3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c.
The earlier post-MK9IhI attempt used the original 16 MiB utility and returned
ENOSPC without a checker verdict at the same processed count. Both attempts
are preserved in load-records.tar.gz. No accepted B was reloaded.
Verification script base: 958b9cca08; kprog/verify tree commit:
2bd897813666ac8b475ef08c9d874681cc8c03e8. Guest identities include kernel,
loader and script hashes. One KVM guest at a time ran on spark-9773; every
guest completed and powered down. No timing run occurred.

The first log views used vlog.py. Per-request refusal windows and BTF source
mappings are included. Before-source-native excerpts connect repeated handler
text to neighboring native anchors where available. Shared before-helper sites
for post-DdXTqg and post-MK9IhI leave the individual calling native PCs unresolved.
No remaining request is classified P-side from its limit message alone.

The first worktree expired under its three-hour TTL; the reaper saved its patch.
A fresh task worktree applied the same patch. The touched header was unchanged
on master between generation and recreation. The plain production commit landed
with wt.sh and the worktree was removed.

Next: post-DdXTqg at new B12430, in tag invalidation for P0xd38 (native memset with count 4096). Start from its after-source mapping and refusal
excerpt, the retained candidate B/proof under /workspaces/kprog-raw/alimit/gen/
arm64_qemu_corpus_19700101_000002_713901-post-DdXTqg/, and pass 4 append_bounded_copy.
Map the refusing loop to its exact native PC and remaining scalar/tag state.
Preserve post-MK9IhI's accepted B verdict. The other thirteen unresolved requests
are individually recorded in per-request.tsv.
