# x86 OTel perf_go_labels verification

Fresh B generated at `503e80373d8af4463cb297e1cc4388a4a71d5524` was accepted by the stock verifier on 2026-12-03 at 00:19 UTC. The generator source was unchanged during generation. This receipt records the result; production code changed by 0 lines.

| Application | Named program | Recorded baseline | Fresh B at 503e80373d |
|---|---|---|---|
| OTel | `perf_go_labels` | refused: infinite loop detected at insn 1388 | accepted, rc=0 |
| OTel assigned group | 1 program | 0/1 accepted | 1/1 accepted |

Baseline: `kprog/results/verify-baseline-20261202/verdicts.tsv`, baseline commit `5645855f3c`. Request: `x86_kvm_corpus_20261201_143228_292165-post-VDKo39`. Counts cover this assigned program; the coordinator's census supplies application-wide counts.

Generation used the task worktree's `kprog/verify/gen.py`. Verification used `kprog/verify` commit `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`, with the baseline's recorded map shapes, one load, a 3 GiB x86 guest, 2 vCPUs, host CPUs 8-9. The accepted B SHA-256 is `35f352244187d502879d93080a0213e9b10cb07ae3b81bc62133bc003a12008a`. The verifier reported stack depth 208 and 165683 processed instructions.

Raw artifacts and logs: `/workspaces/kprog-raw/xinfloop/`, with generated B under `gen-baseline/` and the verdict under `verdicts-baseline/`. `generation.json`, `verdict.json`, `verifier.log.gz`, `before.tsv`, and `requests.tsv` retain the generation identity and the per-program result beside this receipt.

The temporary worktree was removed. Next: include this request in the coordinator's census at master. Blockers: none.
