# arm64 per-program baseline

Run set: 349 requests, 325 with P, 24 with no recorded P. B generation and input digests are recorded in `d1bc7ed2d6de`; source identity reference is `d046ba65a7`.

| Application | Check 6 accepted | Recorded B accepted | Generated B accepted | With P | No P |
|---|---:|---:|---:|---:|---:|
| bcc | 22 | 22 | 22 | 23 | 0 |
| cilium | 10 | 10 | 10 | 27 | 1 |
| katran | 1 | 1 | 1 | 1 | 0 |
| otel | 3 | 4 | 4 | 6 | 7 |
| tetragon | 49 | 49 | 49 | 114 | 1 |
| tracee | 53 | 53 | 62 | 154 | 15 |
| total | 138 | 139 | 148 | 325 | 24 |

The recorded-B fidelity control matches 324/325 check 6 verdicts. `control/verdicts.tsv` retains every comparison.
`otel` `custom__generic` (`arm64_qemu_corpus_19700101_000003_251076-post-Zr7Phr`): check 6 accepted=False; recorded-B control status=accepted.

This continuation completed 160 previously absent generated-B loads. It retained 165 existing generated-B verdicts and the inherited control. Each program has its own stock-verifier load on the arm64 kernel. The kernel Image MD5 is `065adde5e59bd2c7e5849a33265ac514`. Guests use lab CPUs 16–19.

Inherited loads use the arm64 guest implementation from `444e260b4c`; completion loads use the committed revision named in `load-identities.jsonl` and `receipts/load-receipts.jsonl`. The completion used `8991e944c9`, which resolves a missing virtual kernel-version global with libbpf. `summary.tsv` records continuation-entry and completed counts separately.

`apps/` contains per-application verdicts, comparisons, refusal groups and digests. `head/groups.md` groups every generated-B refusal by its verifier error and gives an example program and B instruction. `head/raw/` and `control/raw/` retain verdict JSON and compressed logs, including control logs that fail to decompress.
