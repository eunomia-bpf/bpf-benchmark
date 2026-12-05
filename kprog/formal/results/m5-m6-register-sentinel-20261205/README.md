# formal106 result

Six proof modules passed focused current-source Lean checks and were committed and pushed. Production changes 0; proof declarations retained 97 -> 97; added admissions 0. The combined Arm64 reader now executes the exported register-sentinel guard before its materialization stage. GPR prefixes take 56 transitions and SP prefixes 36. Complete nonrelative/GPR STACK/GPR RETURN/SP STACK warm reads take 74/92/93/72 transitions. The memcpy observation draft compiles. MOV compositions include the actual final NONE return. PUSH store observation uses the actual cache-pointer temporary; SUB permissions pass through both actual tail stores.

Commits:
0e0f8fcb244 Preserve SUB scalar permissions through both actual PUSH tail stores
ee91b4eef1a Bind the PUSH store observation to its actual cache pointer temporary
316d25496f7 Execute the exported register sentinel guard before Arm64 materialization
43df741d4b7 Permit noncomputable exported Arm64 memcpy read observations
8899912c97e Count the exported NONE reader transition in MOV suffix composition
e1c51638bdf Count the exported NONE reader transition in the ordinary MOV call

Application proof inventory (modules/theorem-or-lemma declarations), before -> after: Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No B generation, checker loads or timing runs.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1, six witness source hashes matching; newly complete obligations 0/0/0. M6: 662 retired paths absent, 1240/1240 frozen hashes matching, canonical C headers 140, additional removals 0. Existing cleanup-log.md retirement entries remain applicable.

The inherited formal105 driver finished with lake build exit 1 / make check exit 2. The formal106 closure driver is PID 564956, started about 2026-12-05T07:13Z, estimated finish about 07:29Z. It runs lake build then make check on CPUs 16-19 with LEAN_NUM_THREADS=2. Logs, source commit and terminal rc files: /workspaces/kprog-raw/formal106/{full-close.log,full-close.rc,check-close.log,check-close.rc,check-source.txt}. No session waits for it. This receipt snapshots its running logs; package closure remains open.

Exact next step: when the closure driver has ended, read its terminal module errors and fix the first dependency error. Start with kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigHalfCopy.lean (its label30 AST decomposition) and Arm64CiliumCallerLinkSite.lean (its hardcoded source-part lookup), using the current exported Arm64CiliumCaller module. The running scan also reports X86ProducerSubOldCf.lean:51, a migrated PUSH-tail dependent readback. Continue with any dependent transition-count errors in the new scan. Run lake build and make check to closure. Recount O1/O2/O4 again at that point. All six focused modules and their source hashes/log exits are recorded in kprog/formal/results/m5-m6-register-sentinel-20261205/verified-sources.json. No own proof draft remains uncommitted.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c16-19; formal shared-tree csub/commit.sh exception. Preserve unrelated shared-tree edits.
