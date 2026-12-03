# formal73 handoff

- `e82d85e1bdca90d32f3aade880ffabd233e89cbc` Export the x86 helper pointer facade through its shared statement body.
- `2fec66a20d1e6ae06dbaff45b65b825b104689bf` Supply stack offsets to the helper alias oracle.
- `b30b39296d48aa0fd6708b592d8d1cdbfdef4402` Export x86 memory reads with their caller-owned pointer facts.
- `653b444c88a300484a307182c941540300f5bfae` Migrate inline and memory oracles to native stack-relative values.
- `2d8b43e0932234b0da6dbbcf64c417f6448ccde3` Package the complete Arm64Program Clight export into sequential modules.
- `4000c888722e6b9a8af2bd80b6d5c0c7d9a258f0` Package the complete Arm64Addressing Clight export within the build cap.

Production +0/-0; proof statements +0/-0. All 24 Clight export targets generate.
Both x86 changed export modules compile. The helper, inline and memory host
oracles pass in their recorded native/program/adapter modes.

Application proof sources, before -> after modules/declarations:
Cilium: 568/4717 -> 568/4717
BCC: 0/0 -> 0/0
Katran: 0/0 -> 0/0
OTel: 0/0 -> 0/0
Tetragon: 0/0 -> 0/0
Tracee: 0/0 -> 0/0
Retained source O1/O2/O4 witnesses 4/1/1; new complete obligations 0/0/0.
All 662 manifest-listed retired paths absent; all 1240 frozen hashes match.

lake build: pending; see active-processes.json and the raw driver log
make check: pending; see active-processes.json and the raw driver log
explicit root: pending; see active-processes.json and the raw driver log

Exact next step: Continue the existing pack-addressing.sh process, which runs lake build, make check and lake build +KProgFormal:olean in sequence. Preserve its logs and completed module artifacts. Resolve the first reached current-source proof binding in root-addressed.log, then complete the O1/O2/O4 operation-to-certificate census. Start from the failed module named by that log and its imported KProgFormal/Clight profile; helper and memory extraction plus both large-export packaging steps are pushed.
Start from /workspaces/kprog-raw/formal73/pack-addressing.sh and the current
kprog/formal/KProgFormal/Clight exports; inspect the first reached root binding
error in /workspaces/kprog-raw/formal73/root-addressed.log. The receipt is
kprog/formal/results/m5-m6-helper-memory-export-20261203/README.md.

Active processes at 2026-12-03T19:55:04.138229+00:00:
PID 2872898: lake build
PID 2866498: bash /workspaces/kprog-raw/formal73/pack-addressing.sh
Expected finish: Estimated 2026-12-03 20:45Z for the export-library build and functional check; the explicit proof-root scan follows and its finish depends on reached bindings. This is an estimate from current module throughput.
