# arm64 conditional increment and copy candidate

Generation base: 0d5cece0c5effbb0383c691b9e9e44fe699d232f.
Generation and guest-script verification-tool commit:
c6db3ef927932077af2c9cbe7b9507c483d222f9.
The verify-b binary was inherited from azcopy2, SHA256
9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e.
Its build/source correspondence is unestablished; it has no current
verifier-log-capacity diagnostic string. Current verify_b.cpp has the
512 MiB log wrapper introduced by 270188eed9.

| Tetragon scope | Before accepted | Candidate accepted |
| --- | ---: | ---: |
| post-Z9ztjU | 0/1 | 0/1 |
| post-EeZd6b | 1/1 | 0/1 |
| Named scope | 1/2 | 0/2 |
| Whole application | census-owned | census-owned |

Two new B objects were generated and loaded once each on spark-9773.
The retained baseline post-Z9ztjU refused at B3939 with 16777217
processed instructions; post-EeZd6b was accepted with 3538959.
The candidate post-Z9ztjU refused at B3573: math between map_value
pointer and 4294967168 is not allowed; processed 2168, stack 336.
The candidate post-EeZd6b returned rc=2 with No space left on device,
processed 4063106, stack 48. The tool records refused; the captured
output provides no specific checker refusal for this control.
No production change landed. The shared generator stays unchanged.

## Candidate and evidence

candidate.patch applies the predecessor's bounded-copy draft and adds a
64-bit CINC pointer branch: source pointer plus the evaluated condition's
0/1 value retains the source tag; scalar and 32-bit CINC keep the scalar
path. The destination write samples its value and tag before writing,
including when destination aliases source. NZCV is read and unchanged.
Design: kprog/docs/design.md verification step specializes a faithful
interpreter to P and compiles B for the stock checker.
Production draft: 124 added lines and 1 removed line in two arm64 files;
no production commit. The copy subfunction remains absent from B's
function table. The source at the refusing path is a typed buffer_heap_map
value, while the saved copy helper dispatch requires a scalar source.

post-Z9ztjU-refusal.txt preserves the refusing state and branches.
Before B3573, R6 is a buffer_heap_map pointer with value size 4352 and
fixed offset 4096, while R3 is 0xffffff80; B3573 adds R3 to R6.
The preceding traced copy reads bytes at offsets up to 4350 and writes
the execve_msg_heap value. This establishes the next pointer-arithmetic
refusal; its relation to P's values still needs diagnosis.
post-Z9ztjU-p-preheader.txt records P+0x50c through P+0x57c,
including 32-bit subtraction/CSEL at +0x50c/+0x510 and the 64-bit ADD
at +0x54c. No P-side defect has been established.

The first guest invocation found the driver at the wrong guest path and
performed zero loads. Its log is retained in raw launch-path-error-guest.log.
The corrected invocation produced two per-request records and powered off.
No timing run or checker change occurred.

## Next step

Start from candidate.patch, b3573.txt, post-Z9ztjU-refusal.txt and
post-Z9ztjU-p-preheader.txt. Trace the 0xffffff80 operand back to P's
32-bit subtraction/CSEL and its stack representatives, determining whether
B loses a relation or P itself forms the large positive offset. Preserve
64-bit CINC's native conditional increment while doing so. The saved copy
draft currently requires a scalar source even though this traced source is
map_value. Use a fresh worktree and generate changed B for both requests.
Before further control acceptance conclusions, build verify-b from the
named current tool source with its required bpf_prog_load wrapper; record
that tool change and follow its fidelity-control protocol.
Raw output and binaries: /workspaces/kprog-raw/azcopy3/.
