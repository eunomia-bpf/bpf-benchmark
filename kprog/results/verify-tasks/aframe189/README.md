# aframe189: arm64 entry-input temporary storage

aframe189: arm64 entry-input temporary storage reduced; candidate saved, not landed.
5932bbc7e0 — Reduce tag-update frontend temporary storage (restored 450ae23444).
dc31e43e99 — Avoid temporary storage for constant decoded register reads (restored 5a7dcfdd95).
8a4e85509d — Reduce arm64 entry-input frontend temporary storage (6 header additions, 1 freeze-open row).
Source trace: 45,434 of 66,220 unnamed temporary slots store volatile kprog_unspecified_input loads from NATIVE_LAB_ENTRY_INPUT statement expressions.
Candidate uses an arm64-only comma expression with the same kind evaluation, one volatile read and unsigned-long result; other target preprocessing is unchanged.
O0/O2 comparison: 1,028 cases agree in each build; focused allocations 11 -> 9, volatile reads 2 -> 2.
Focused BPF instructions and .BTF contents agree; x86 preprocessed output agrees.
Full diagnostic module: allocations 519,054 -> 473,620; unnamed temporaries 66,220 -> 20,786; entry instructions 4,417,444 -> 4,326,580.
Write-register capture trace: all 14,236 register-index initializers are constants; they originate in ARM64_SIM_L_WRITE_REG_WIDTH and ARM64_SIM_L_WRITE_REG_PTR_TAG.
Diagnostic g0 frontend: exit 0; peak 5032620 KiB; elapsed 0:53.99.
Promotion under 6 GiB: running; expected completion around 12:10 UTC; raw promotion.log and promotion.time retain the run.
Production post-5VMIVk: signal 6 during frontend generation, 73.8 s; worker peak 6,027,312 KiB; zero B. The recorded source locus advances to generated line 84697, arm64_sim_local_bpf.h:1388:5 (memory read expansion).
Counts before -> after (retained current census; no census refresh): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 137/169 -> 137/169; all 261/349 -> 261/349.
Named cohort: 20 (Tracee 13, OTel 7); one production generation attempted; zero B comparisons, claims, loads, new verdicts or landings.
Worktree saved and removed by wt.sh drop aframe189; commits remain in the object store and worktrees-saved archive.
Background processes: 166217       1       03:19 bash /workspaces/kprog-raw/aframe189/start.sh; 166479  166217       03:10 bash /workspaces/kprog-raw/aframe189/measure-candidate.sh; 166480  166479       03:10 python3 /workspaces/kprog-raw/aframe189/measure-candidate.py; 170644  166480       01:07 /usr/bin/time -v -o /workspaces/kprog-raw/aframe189/promotion.time opt-18 -debug-pass-manager -passes=function(mem2reg),default<O2> /var/tmp/kprog-tmp/aframe189/candidate-sliced.bc -o /var/tmp/kprog-tmp/aframe189/candidate-frontend.bc; 170645  170644       01:07 opt-18 -debug-pass-manager -passes=function(mem2reg),default<O2> /var/tmp/kprog-tmp/aframe189/candidate-sliced.bc -o /var/tmp/kprog-tmp/aframe189/candidate-frontend.bc.
Expected output: /workspaces/kprog-raw/aframe189/{measurement.rc,promotion.log,promotion.time,phases.tsv}.
Exact next step: read the completed promotion result once, update this receipt, and restore 5932bbc7e0, dc31e43e99, 8a4e85509d in a new task worktree. Reduce constant destination-index and old-SP capture storage in the two write macros, preserving dynamic evaluation order, widths, tag updates and stack release. Check focused O0/O2 cases and measure the next changed module once. Once the BTF-preserving frontend and promotion fit, generate only the named requests still lacking retained acceptance, compare the two prescribed retained refused B with bsame.py, claim each changed B, load each reserved B once, and land named gains.
Blocker: BTF-preserving production frontend address-space exhaustion; promotion result pending.

The change follows design.md: a faithful ISA interpreter specialized to the target program is checked through ordinary abstract interpretation. The input choice remains one volatile mutable-map word read.
