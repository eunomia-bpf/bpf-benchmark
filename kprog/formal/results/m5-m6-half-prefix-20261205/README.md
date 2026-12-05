# formal110 result

Committed and pushed seven proof modules:
f5a004bd92681fd23ab4a14b3c33ae2959ed5520 Bind the exported halfword fault and access prefix
691599b8b387fef1d4832c435a83eebac9078f60 Bind the exported halfword memory-read stages
9207c50d95871f3304ee6eff8dad19401cfc5e99 Execute the exported halfword conditional read dispatch
af7283376f240c9868766467f9bef7af42623d87 Bind the exported packet halfword copy
ba30d8c7c3c154c2e674505c093406d92fd6cb97 Read the exported packet halfword local
f41114ed4e500c8b00b0b0af57e789daf33226a6 Follow the exported packet pointer and byte-width path
392fba8a4215617db3e1ae7591528d64c2941b60 Compose the exported halfword read continuations

All seven modules pass focused Lean checks with an 8 GiB process limit and lean -j1. Changed-module theorem/lemma declarations: 65 -> 65. Production source changes 0; added admissions 0; generated B 0; checker loads 0; timing runs 0.

HalfPre extracts the actual zero-fault conditional from exported statement 1519 and retains both real pre-writeback tests. ReadHead follows the moved source-classification loop. DataSelect executes the actual conditional reader dispatch, including the source classification and tag checks, and returns its reached environment. Its execution length is existential because the exported route changed. The packet copy uses exported statement 1465, reader locals 20, unsigned local 89 and temporary t13647. The packet pointer uses t13649/t13650/t1461. The complete data-read continuation uses ten transitions and the same copied heap.

Application-named proof inventory (modules/declarations), before -> after: Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are inventory counts, not whole-application refinement closure counts.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. All six witness hashes match. New complete obligations 0/0/0. M5 closure remains open.

M6 audit: all 662 manifest-listed retired paths remain absent; 1240/1240 frozen hashes match; 140 canonical C headers remain. Additional removals 0. Existing pushed cleanup-log.md entries at line 393 apply.

Background package check driver PID 696052; started 2026-12-05T09:41:31Z; estimated finish 2026-12-05T10:41:31+00:00. It runs lake build, then make check, under taskset -c 16-19 and LEAN_NUM_THREADS=2. Logs: /workspaces/kprog-raw/formal110/full-close.log and check-close.log. Completion files: full-close.rc, check-close.rc, build-end.txt. Source snapshot: check-source.txt. The estimate is for handoff; completion files carry the actual result.

Exact next step: inspect the completed full-close/check-close errors and migrate the first downstream module. Start with kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigHalfReadSequence.lean: its start still names obsolete exported statement 1501; bind it to Arm64CiliumCallerConfigHalfPre.start. Move its source-classification composition into the actual conditional dispatch already proved by DataSelect.execute, which now supplies an existential execution length. Its prefixEnv must start from tagEnv because DataSelect executes srcEnv internally. Continue to Arm64CiliumCallerConfigHalfSequence.lean, which also names statement 1501. The seven changed modules and the current exported Part008.lean are the checked starting files.

No independent infrastructure blocker remains. Full package closure is pending. Preserve unrelated shared-tree changes, including the pre-existing packaging.json edit. Continue the formal shared-tree commit.sh exception.
