# tetragon: arm64 per-program verification

Check 6: 49/114 accepted. Recorded-B control: 49/114. HEAD B at `d046ba65a7`: 49/114. The request set has 1 additional requests with no recorded P.

All 114 recorded-B control verdicts match check 6. Each request with P has its own stock-verifier load in an arm64 guest of the kprog kernel. `summary.json` records the kernel and loader digests. Input and B digests are in the generation receipt `d1bc7ed2d6de`.

`verdicts.tsv` and `groups.md` contain the HEAD verdicts and refusal groups; `control.tsv` contains the control comparison. Raw verdict JSON and compressed logs are in `../../head/raw` and `../../control/raw`.
