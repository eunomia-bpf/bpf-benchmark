# Shared index of retained verifier verdicts

Completed 2026-12-03. No B was generated or loaded in this task. The generator, checker and verification launchers have zero changes. The live tool is `/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py`; its exact source is retained here as `vindex.py`. The shared append-only index is `/workspaces/kprog-raw/coordinator/vindex.tsv`.

The backfill scanned 14,176 distinct retained verdict-log paths and 854 per-program input archives. It indexed 1,035 load records with 853 distinct B/context keys and zero conflicting verdicts. `index.tsv.gz` is the completed snapshot. `all-matched.json.gz` records each association. `all-unmatched.json.gz` preserves 13,141 records and the missing or ambiguous evidence for each. A historical refusal stays a refusal. Unassociated records remain available at their original paths.

The required eight duplicate-load cases all return an earlier verdict: amisc post-BxGDlf, post-EeZd6b, post-Z9ztjU, post-Xpuai5, post-l4q9XW and post-nYtus7; acensus23 post-H1lcV9 and post-5sOQk2. The last case returns post-BvRFVA from acensus22. `cases.json` names the query B, context file, retained verdict, request, task, log and time. Two additional queries record initial amisc post-H1lcV9 (its own first load) and amisc post-5sOQk2 (an earlier cross-request match).

## Key and commands

The key combines `bsame.py --digest` with a SHA-256 of the actual load inputs: selected B program, program type, named map definitions, value offsets, inner-map shapes, globals written to maps, expected attach type, attach BTF target and the verify-b binary SHA-256. Request and task names do not affect identity. Map creation order does not affect identity. Numeric fields and global bytes are normalized. The kernel is the repository's single retained verification kernel; this index uses that existing scope. For another kernel, select a separate index with VINDEX_FILE before reuse.

`REQUEST_CONTEXT.json` contains `request`, `app`, `prog_type`, `maps`, `globals`, `inner_shapes`, `expected_attach_type`, `attach_btf_id`, `simulator_program`, `verify_b_sha256`. `maps` and `globals` come from the recorded metadata used by the load. `inner_shapes` comes from the actual INNER input. Attach fields are request-row columns 8 and 9, with empty fields represented as 0. `simulator_program` comes from artifacts.json. Use the binary hash of the verify-b actually packaged for the guest. A dynamically resolved LINUX_KERNEL_VERSION must contain its actual guest value. The retained context examples are under `contexts/`.

The importable `request_context(row, artifacts, verify_b_sha256, inner_shapes, resolved_globals=None)` builds that dictionary from a requests.tsv row and the recorded load inputs. Save it with json.dumps before calling the CLI. Existing tasks can import it from the coordinator tools directory. It reads row[5] as the metadata path.

```
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py lookup B.o REQUEST_CONTEXT.json
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py add B.o REQUEST_CONTEXT.json accepted LOAD.log.gz TASK
```

Use `refused` for a refused load. Lookup prints one JSON record containing the retained verdict, log, request, task and UTC time. Exit 0 means reuse the verdict, 1 means no match, and 2 means an input/index error. Add is idempotent for the same key/log/request. Conflicting retained verdicts make lookup fail explicitly. UTC time is the retained log's modification time. Compressed retained X.o.zst works when called as X.o. `VINDEX_FILE` selects an isolated index for checks.

Lookup takes a shared flock; add takes an exclusive flock and flushes/fsyncs the appended row before returning. These locks protect index operations; they do not reserve a miss across the external guest load. Concurrent tasks loading the same previously unseen key still need the coordinator to assign that program once.

## Evidence and counts

The backfill ran through setsid/nohup on CPUs 20-23 at nice 10. `backfill.log` and `archive-backfill.log` retain its progress. Input archive hashes, exact member contexts and B identities are in `archive-records.json.gz`. Archived B that no longer matched a live object were retained compressed by raw SHA-256 under `/workspaces/kprog-raw/vindex/objects/`. Existing raw data and verdicts were preserved.

`check.log` records canonical/compressed object identity, cross-request reuse, context separation, missing inner shapes, concurrent append/deduplication, CLI errors and contradictory observations, all using an isolated temporary index. `cases.log` records the eight required historical lookup checks. `vlog.tsv` is the first view of the eight retained amisc verifier logs.

Application acceptance counts are unchanged. `application-counts.tsv` copies the arm64 census 20261203T200633Z counts as before/after: BCC 23/0 accepted/refused, Cilium 26/1, Katran 1/0, OTel 6/0, Tetragon 66/48, Tracee 78/76; total 200/125. `coverage.tsv` separately counts historical indexed load records, including earlier refused versions. No x86 or arm64 performance run occurred.

COMMON.md gained the single line retained in `common-added.txt`. Its prior contents were backed up at /workspaces/kprog-raw/coordinator/COMMON.md.20261203T230630Z.vindex; `source-sha256.json` identifies both files and the live scripts. The source snapshots and receipt are committed in this directory; the operational scripts and index remain at their requested coordinator paths.

## Next step

Use lookup before the next per-program load and add after the resulting first load. The index is ready for those calls. For additional historical associations, start from `/workspaces/kprog-raw/vindex/all-unmatched.json`, `scout.json` and `archive-records.json`; recover the exact B-to-load association and historical binary/inner/global inputs before adding that record. The unresolved historical records lack or ambiguously identify those inputs. There are no background jobs left by this task.
