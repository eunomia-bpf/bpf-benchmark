# Historical verdict associations and atomic reservations

Completed 2026-12-04T01:15:17.806114+00:00. The 14,176 historical log paths from vindex are the fixed input population. Linked paths increased from 1,035 to 3,500; 10,676 remain unlinked. The receipt preserves each path and request in `all-matched.json.gz` or `all-unmatched.json.gz`. `directory-counts.tsv` covers all 1264 directories. `unlinked-groups.tsv` gives a count and missing evidence for every remaining directory/reason group. `historical-application-counts.tsv` separates historical log coverage from application acceptance.

Production commit `20f4467d087c8ae3e17b97c236b8eafb15707fc9` adds the claim protocol; its exact operational source is `vindex.py`. The live script is `/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py`. This task generated and loaded zero B. The compiler, P, checker and verification launchers have zero changes. Historical observations keep their actual verify-b binary identity in `index.tsv.gz`; this task has no new-load verification-tool commit.

## Reservation protocol

Before a load, run:

```
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py claim B.o REQUEST_CONTEXT.json TASK
```

Exit 0 returns a retained verdict: reuse it. Exit 1 reserves a new key for this call and permits its first load. Exit 3 returns the owner of an existing reservation: defer without loading. Exit 2 reports an input/index error. A repeated claim by the same task also returns 3. `lookup` remains read-only and does not authorize a load after a miss.

After the first actual load, run:

```
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py add B.o REQUEST_CONTEXT.json accepted LOAD.log.gz TASK
```

Use `refused` for a refusal. Claim and add take the same exclusive flock on the stable index inode. Claims are stored in the adjacent `.claims.json` file using fsync and atomic replacement. Add fsyncs its observation before releasing that key's claim, including an idempotent add. A failed add preserves the claim. Claims have no automatic expiry; an interrupted owner requires coordinator reconciliation with its retained load output before another load can be assigned. The context schema and request_context helper remain documented in `../vindex/README.md`.

## Recovery evidence

The backfill imports `files_sha256` and `input_sha256` manifest fields, JSONL load decisions and retained checksum files. Input archives preserve exact B bytes, metadata, selected program, inner shapes and verify-b identity. Missing artifacts.json selections are recovered only from another archive containing byte-identical B with one selected program. Compressed X.o.zst is supported by the existing canonical B digest.

Static launch records bind request, generation, output and inner-map directories to the checksum output captured by that launch. The retained generation, shape and checksum records must precede the verdict. `launch-plans.json.gz` records those arguments. `hardlink-aliases.json.gz` identifies paths to the same output by device, inode and request. These are aliases of existing output. No historical B was loaded again. A further 17 input archives were examined for byte-identical B program selections and yielded zero additional records.

Recovery scripts and progress logs are retained here. Association correction files preserve exploratory rows removed when phase-specific binary evidence was required; the original archive-backed observations and all verifier output remain preserved. The index snapshot has 3,778 records and 2,261 keys, with zero conflicting verdict keys. Concurrent unrelated tasks can append after this snapshot.

`check.log` records one winner among 24 concurrent claims, busy owner reporting, same-task retry deferral, CLI exits 0/1/2/3, context separation, add release, failed-add retention, idempotent release, conflict rejection and prior index checks. `cases.log` confirms the eight required retained-verdict lookups. Checks use lookup or isolated temporary indexes and load zero B.

`COMMON.md` now names claim before a load. `common-backup.txt` names its backup; `common-added.txt` records the replacement line; `source-sha256.json` identifies the live files. Application acceptance is unchanged at the retained census reference 20261203T200633Z: BCC 23/0, Cilium 26/1, Katran 1/0, OTel 6/0, Tetragon 66/48 and Tracee 78/76 accepted/refused (total 200/125). `application-counts.tsv` records each before and after count. No performance run occurred.

## Next step

Use claim before each newly generated B's first load and add after its observation. To recover the remaining 10,676 historical paths, start from `unlinked-groups.tsv` and `all-unmatched.json.gz`; obtain the exact phase's B-to-log association, binary checksum, inner shapes or resolved globals identified in that row. `all-matched.json.gz` preserves the recovered associations. There are no background jobs left by this task.
