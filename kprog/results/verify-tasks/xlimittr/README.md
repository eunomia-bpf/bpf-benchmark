# Tracee bounded-copy counter recognition

Tracee post-KItSY6 gains stock-verifier acceptance with the x86 generator's existing bounded scalar-copy representation. Its native P stays byte-identical.

The native zero induction value survives a register reload between initialization and the loop header. At P 0x12e7, xor ecx,ecx initializes RCX; P 0x12e9 reloads RDX from [rsp+0x48]; P 0x12ee compares RCX with 4095. P 0x12f7 loads the source byte, P 0x12fb stores it, and P 0x1305 branches back while the byte is nonzero. The earlier recognizer required the comparison immediately after initialization. The patch preserves the zero-counter fact across register MOV instructions, which still execute before the bounded copy. Counter writes, bound writes, incoming branches into those moves, and indirect-entry bodies retain their existing translation.

The census B at 252f7ed982 refused at B96864 while processing that scalar-copy loop. Its state includes R7=2524 and the 4095 exit bound. The source-level fact missing from loop recognition was the zero counter preserved by the unrelated MOV, rather than a missing safety check. The B at base 1cf2ba0375 also refused at B99317 in P 0x2c75's later copy after processing 16777217 instructions. Both refusals retain their B and context. Native excerpts and small refusal windows are committed beside this receipt.

The production change follows kprog/docs/design.md, compilation pipeline step 2: specialize the faithful interpreter to P, compile its C representation into B, and submit B to the stock verifier. It reuses the existing copy implementation, source/destination tags, native byte outcomes, native exits and flags.

The scope scan covered 385 requests: 316 retained single-function proofs, 67 retained subfunction proofs, and two requests with generation errors. Fourteen Tracee requests gained a copy match. The original accepted request among them, post-ByqAD8, remains accepted. The other applications' copy recognition is unchanged. The final indirect-entry guard leaves the emitted copy tuples identical for all 316 single-function proofs; subfunction bodies retain their existing path. Mutated native inputs check overwritten counters, bypassed initialization, wrong backedges, oversized bounds and indirect entry.

Each differing B receives its own comparison and first verdict through the shared claim/add index. Equal B/context keys retain their existing verdict. verdicts.tsv, the context files, B-sha256.json and the compressed logs preserve the associations. Generation metadata names the source commit, source diff and compiler binaries. Verification identities retain the launcher, guest loader, inner-map resolver and verify-b identity.

application-counts.tsv uses the fixed xcensus18 source 252f7ed982 as its reference and adds this task's accepted requests. It is a task delta against that reference. The coordinator census supplies aggregate counts across concurrent landings.


## Landed source and verdicts

Production commit: 8eea00505a0b0c705fee78a99afe4d6f4fe87cb5. The patch changes one production file with 20 added lines and three removed lines. Its final entry-path guard has the identical-copy checks in guard-check.json. The pre-landing candidate's numeric-iterator copy tuples and emitted native instruction statements are preserved for the retained programs.

| Request and B source | Verdict | Processed instructions | Stack bytes |
|---|---|---:|---:|
| post-KItSY6, census 252f7ed982 | refused, B96864, processed-instruction limit | 16777217 | 408 |
| post-KItSY6, base 1cf2ba0375 | refused, B99317, processed-instruction limit | 16777217 | 400 |
| post-KItSY6, 1cf2ba0375 plus candidate patch | accepted | 7544113 | 408 |
| post-ByqAD8, 1cf2ba0375 plus candidate patch | accepted | 3597075 | 440 |
| post-KItSY6, landed 8eea00505a | accepted | 7051486 | 424 |
| post-ByqAD8, landed 8eea00505a | accepted | 3705079 | 440 |

All fourteen affected requests have a pre-landing candidate verdict: two accepted and twelve refused. post-NJvQpp reused post-MtIuQx's equal B/context verdict; the other thirteen candidates received one first load each. The current-base post-KItSY6 B received one additional first load before the patch. The two landed-source B objects differed from their pre-landing accepted versions; each received one first load and acceptance. Total actual loads in this task: 16.

The landed loads used verification-tool commit 508fd438b146880fc4b7de0b44b8087745cb7257, the recorded verify-b SHA-256, real application map and inner-map shapes, and the context files under landed-contexts/. The source, kernel checker and workload settings retain their recorded versions.

The affected Tracee cohort changes from 1 accepted / 13 refused to 2 accepted / 12 refused. Against the fixed xcensus18 reference, Tracee changes from 88 accepted / 75 refused / 2 generation errors to 89 accepted / 74 refused / 2 generation errors. Other applications have zero task delta. This table retains the reference census's counts independently of concurrent landings.

## Next step

The named step is complete. Import the two landed-source acceptances from verdicts.tsv and refresh the coordinator's aggregate census at its chosen pinned master. Preserve every retained acceptance and compare distinct regenerated B with bsame.py before a first load. Other Tracee refusals remain separate problems recorded in other-vlog.tsv and other-decisions.jsonl. There are no background generation or load jobs left by this task.
