# Copy-loop candidate verdicts

Candidate `ab0350f663` generated both named Tetragon requests. The changed B received one indexed processing-limit refusal; the second request reused that verdict with zero additional loads. The candidate was saved and its worktree removed.

The first refusal maps to B114879 / P0x5cf with 16,777,217 processed instructions and stack depth 488+0. The ordinary log records 411 visits at the hottest sampled instructions of P0x395–P0x3ac, with varying copy offsets and scalar identities. BTF source-line records confirm the instruction mappings.

[Result and exact continuation](result.md), [artifact verdicts](artifact-verdicts.json), [instruction mappings](instruction-mapping.json), [state samples](state-samples.json).

A single processing-limit diagnostic is running as PID 1405252 under `/workspaces/kprog-raw/copyhelper212/diagnostic/`; it keeps the indexed verdict unchanged. Its driver analyzes and compresses the capture automatically. Read its summary and full-state fields next.
