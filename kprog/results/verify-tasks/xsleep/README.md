# Sleeping-helper cohort dependency diagnosis

Snapshot: 2026-12-03T08:57:17.292805+00:00. Source master: 56226f3220e028b89989118145134abdc773b1c8.
This receipt records a completed dependency diagnosis; the translation task
awaits the auxiliary-frame candidate's landing.

| Application / scope | Programs | Before accepted | After retained accepted | Before refused | After retained refused | New B | New loads |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tetragon named sleeping-helper cohort | 14 | 0 | 0 | 14 | 14 | 0 | 0 |

Each retained first refusal is B1, `invalid write to stack R10 off=-696 size=8`,
processed 2 instructions, stack depth 0. The entry state is R1=ctx(), R10=fp0;
B0 sets r0=0 and B1 stores r0 at fp-696. `before-vlog.tsv` records the
one-line summaries; `refusal-windows.json` records each short instruction
window. `programs.tsv` names all fourteen request ids and original logs.
Native input, metadata, verdict and verifier-log hashes match the retained
ledger for every request, recorded in `checks.json`.

These results retain generation revision e38ac0620c and verification revision
270188eed92fbcc3152e253a90ba61b86371f2b1. Current source verification revision
is c6db3ef927932077af2c9cbe7b9507c483d222f9. This session generated and loaded zero B objects.
Its counts are retained per-program counts; no whole-application census was run.

Current master already contains width-tagged immediate auxiliary saves
(`kprog/x86/x86_sim_local_bpf.h:411`), width-matched reads (421), overlapping
cell erasure (383-400), stack-offset tagged stores (1147) and helper-output
interval erasure (4121). Their presence is source evidence; it supplies no new
checker verdict. The retained native flag instruction window in
`kprog/results/verify-tasks/xsleepflag/` locates the zero byte at P 0x43f,
its test at 0x4a6, and branch at 0x4ae. The earlier receipt locates the
selection byte at -176 and helper output interval at [-88,-80).

The task explicitly depends on xframe9 landing before building the narrow-value
candidate. At this snapshot its worktree remains based on
a5d382f1244ec902d57b476759a0b2533cb57068, with four modified production paths, and both
generation.exit and load.exit are absent. The generation process (1606687)
and watcher (1608725) were running at 08:56Z. The source tree and jobs remain
with their existing owner.

Next session: read `kprog/results/verify-tasks/xframe9/README.md` and
`/workspaces/.agent-state/kprog-lanes/coordinator/cx/xframe9/result.md`;
check its generation.exit/load.exit, completed cohort verdicts, and landing
commit. Once landed, create the xsleep task worktree through wt.sh. Start from
`kprog/x86/x86_sim_local_bpf.h`,
`kprog/x86/micro-prog/x86_abi.py`, and
`/workspaces/kprog-raw/xsleepflag/requests.tsv`.
Inspect the generated selection-byte save/read and overlapping-store scalar
offsets using the landed frame layout; change only the missing translation
fact. Generate the named fourteen, compare each B against its retained object
with bsame.py, and load each changed B once. Record the next first refusal by
request id. Gain with nothing accepted lost permits production commit and
wt.sh land. The current dependency is the unlanded xframe9 candidate.

Production changes and production commits this session: 0.
Raw diagnosis: `/workspaces/kprog-raw/xsleep/`.
