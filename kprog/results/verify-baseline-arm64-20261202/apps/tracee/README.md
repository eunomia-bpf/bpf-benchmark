# tracee: arm64 per-program verification

Check 6: 53/154 accepted. Recorded-B control: 53/154. Generated B at `d046ba65a7`: 62/154. The request set has 15 additional requests with no recorded P.

154/154 recorded-B control verdicts match check 6. `control.tsv` preserves each comparison. `summary.json` records mismatches, tool revisions, kernel and loader digests, and log readability. Input and B digests are in generation receipt `d1bc7ed2d6de`.

Each request with P has a separate stock-verifier load in an arm64 guest of the kprog kernel. `verdicts.tsv` and `groups.md` contain generated-B verdicts and refusal groups. Raw verdict JSON and compressed logs are in `../../head/raw` and `../../control/raw`.
