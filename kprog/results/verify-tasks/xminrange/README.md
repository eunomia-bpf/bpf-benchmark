# x86 Tracee lkm_seeker_proc_tail: native scalar dereference

Request: `x86_kvm_corpus_20261201_143829_608812/post-Sx01ES`.

| Application | Named programs | Baseline accepted | Fresh B accepted |
|---|---:|---:|---:|
| Tracee | 1 | 0 | 0 |

The retained baseline reports `R5 min value is outside of the allowed memory
range` at B instruction 219. Newly generated B was loaded once by
`kprog/verify/run_guest.sh` (one worker, two vCPUs, 3 GiB, host CPUs 8-9).
Its first refusal is `R1 invalid mem access 'scalar'` at B instruction 1301,
`r7 = *(u64 *)(r1 +0)`.

P loads an eight-byte value from `ksymbols_map` at native instruction `0x1a8`,
copies it into RAX at `0x1b8`, tests its sign at `0x1be`, and dereferences it
at `0x1c3` on the negative branch. The proof object's corresponding instructions
are `0x19d`, `0x1ad`, `0x1b3`, and `0x1b8`. The recorded map is a hash map
with key size 64, value size 8, 1024 entries, and flags 0. B instruction 1292
reads that scalar from the map; instruction 1294 tests its sign; instruction
1301 performs P's load. A negative scalar address has no verifier memory
provenance. The refusal follows P's access.

The generation receipt records source start `503e80373d` and source end
`6c4b5270bc`, with empty generator diffs at both observations, attempt 2.
Both `e38ac0620c` and `5703027559` are ancestors of the source start.
The verification tool commit is `6c4b5270bcc0500b65222f9658f6ea9179fac8a0`;
`verification-tool.txt` records the scripts and loader hashes used by the load.
`generation.json` records the complete source observations and P/proof/B hashes.
The full checker output is retained in `verifier.log.gz`.

The source worktree has no production changes. The saved-scalar slice
hypothesis was exercised by a host test under the raw directory; its conditional
production edit was not applied because fresh B's first refusal is the scalar
load above. The earlier range diagnostic and the fresh scalar diagnostic each
retain their own record. The fresh refusal establishes the native scalar-load
path; it does not establish the verdict of later paths.

The task ends at the frozen native P boundary. Preserve this program as refused
while P is frozen. The worktree was dropped; raw output remains under
`/workspaces/kprog-raw/xminrange/`. Application-wide and all-program counts
remain with the coordinator's census.
