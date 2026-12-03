# xumin5 per-program continuation

One pending Tetragon request, post-M2bWTw, was newly generated from 7781c68d5869b526b48467520eb0ab2d18a4bc53 and loaded once with the stock verifier. Its verdict is refused; first refusal: invalid write to stack R10 off=-520 size=8; B instruction: 8; processed instructions: 9.

These counts cover the 94-request unbounded-minimum group. The other 62 loaded verdicts retain their predecessor source revisions in programs.tsv. Application-wide counts belong to the coordinator census.

| Application | Named requests | Baseline accepted | Latest recorded accepted | Latest recorded refused | Pending load |
|---|---:|---:|---:|---:|---:|---:|
| otel | 5 | 0 | 4 | 1 | 0 |
| tracee | 53 | 0 | 0 | 53 | 0 |
| tetragon | 36 | 0 | 0 | 5 | 31 |

Verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Verification-tool tree: 321c65c8652e7ca75357c242defa7d0ee033c228. Its script hash was recorded before and after the load. program.json records the native/B/proof hashes, generator identity, loader/kernel/module identities and actual verdict. logs.tar.gz retains this session's generation and verifier records, including four setup failures that produced no B or verifier verdict.

The sparse task checkout required kinsn/module/include, kprog/libnativeloader, kprog/formal/generated and kprog/formal/c. The existing vendor/libbpf checkout was exposed by a bind mount inside the worktree. No source copy or submodule clone was created. The bind mount was removed during closeout.

Zero production lines and zero test lines changed. P and the checker are unchanged. Zero timing runs occurred. The worktree was dropped after this per-program step.

The predecessor's 30 retained Tracee first-refusal mappings point to different native PCs from its earlier map-byte reads. They do not establish that those reads cause the first refusals. The largest retained Tracee class is scalar memory access; classify its actual first refusal before changing the generator.

Continue the 31 rows in pending-requests.tsv in a fresh task worktree, generating new B and loading each once. Start with post-XPJ8Pg. After those loads, select the most common remaining B-side Tracee cause. All historical acceptances remain recorded; preservation across a new generator change awaits its own newly generated per-program checks.

Raw output: /workspaces/kprog-raw/xumin/xumin5/.
