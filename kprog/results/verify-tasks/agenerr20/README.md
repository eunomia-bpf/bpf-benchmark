# Tracee full-state diagnostic

Named requests: post-BYpc61, post-JKA8lH, post-xKDiTz. Tracee named cohort before and after candidate 2e91a00da0c256d7d1c9e43529d625f60cca0c08: accepted 0/3, refused 3/3. Application totals remain with the coordinator census.

The three candidate verdicts are already retained in the shared index. Each stopped after 16,777,217 processed instructions; the first two at B27365 with 408+0 stack bytes, the third at B17042 with 392+0. This session adds zero verdict loads for that round. Exact objects, contexts, and logs are recorded in /workspaces/kprog-raw/agenerr20/round-verdicts.json.

The next step is one full-state diagnostic of post-BYpc61 with log level 2 and the existing loader's 512 MiB buffer. This diagnostic preserves the indexed verdict and records state visits separately.
