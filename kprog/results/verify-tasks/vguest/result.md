# Guest verification association result

Completed: production 42fcceacadeccb063f960d8a1beeaca6b036c403 landed and pushed; verify_guest.py reserves each output directory for one invocation and explicitly refuses reused output paths before loading.

check.log records six focused checks with unit B fixtures and a loader double; zero kernel loads. The historical audit checked 35 later index entries: 34 packaged B/context associations plus one local launch plan; zero additional mismatches. No index entries changed. README.md, summary.json, audit-input.json.gz and audit-results.json.gz contain the exact scope and evidence.

Application census snapshots are unchanged: x86 286/385 and arm64 221/325. application-counts.tsv gives each application and source receipt; later task gains stay with their own receipts.

Next step: this task is complete. Use a fresh output directory and the landed verification-tool commit for the next ordinary per-program first load, with the existing vindex claim/add protocol. No blockers, pending loads, background jobs or task worktrees remain. Start from kprog/verify/verify_guest.py and this directory's README.md if a caller needs updating.
