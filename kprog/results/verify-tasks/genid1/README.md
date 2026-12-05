# Request generation content identity

Production: `c65d03ba65` (candidate `4c35dd6bb7`) (`kprog/verify/gen.py`, +56/-24); freeze opening: `6f9e598dfe` (candidate `2b08fe8c86`).
Design: specialize the faithful interpreter to P and submit B to the standard static checker.

Generation identity now uses the service's transitive source manifest, normalized request metadata, native input bytes, entry, architecture, target BTF/includes, compiler identity, generator content, tool bytes and stack-size input. Commit identity and diff summaries remain provenance. A matching content identity reuses B and appends start/end commit identities to `source_identity_history`. A changed or absent content identity archives the entire prior generation in the next `attempt-N/` before generating. Existing records remain available.

## Recorded demonstrations

The two retained request descriptions are `x86.tsv` and `arm64.tsv`. One generation process ran at a time on CPUs 8-19 with a 6 GiB virtual-memory limit. The final baseline source was uncommitted at `2b08fe8c86`; committing those same bytes produced `4c35dd6bb7`.

| Application / architecture | Request | Baseline generated | Commit-only new generations | Commit-only reused | Content-change new generations | Checker loads |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| BCC / x86 | post-I3MIQ9 | 1 | 0 | 1 | 1 | 0 |
| BCC / arm64 | post-80LhYn | 1 | 0 | 1 | 1 | 0 |

For each commit-only demonstration, content identity, B SHA-256, generation-log mtime and attempt count stayed equal. The retained generation records show both the old and new commit identities. For the content-change demonstration, a comment was appended temporarily to the worktree's `kprog/trusted_generation.py`; each request gained a different source-content identity and a fresh generation, and its previous records were archived. The source file was restored byte-for-byte afterward. `bsame.py` reports `same` for both newly generated B against their baseline. Every checker verdict remains with its original B; these demonstrations add zero verdicts or claims.

The initial development baseline and all subsequent records remain under `/workspaces/kprog-raw/genid1/`. `generation-records.json` includes the development baseline, final baseline, commit-only reuse observations and content-change generations. `demonstrations.json` records the exact hashes and archive paths. `demonstrate.py` records the commands and assertions used in the task worktree.

`checks.py` passed five synthetic state checks: commit during generation produces one generation; matching content across invocations reuses; content changes during generation retry; later changes preserve multiple attempts; legacy records without a content identity are archived intact. These checks invoke neither compiler nor checker. `python3 -m py_compile kprog/verify/gen.py` passed. Focused self-review found a local +32 net production lines and no generator-semantics changes.

Next: use the landed generator for the next request that needs generation. No running jobs, checker loads or blockers remain.

Landed source: `c65d03ba6587a59916d4e33853e8757c12664b10`. Freeze-opening commit: `6f9e598dfefd20f6363cd7f5a1e4d77e1594a384`. Candidate identities in the preserved records name the source before landing.
