# formal109 result

Committed and pushed seven proof-only exported-handler binding corrections:
7673a85a3f Count the current MOV view transitions
278d73ad63 Bind the exported CNT high reduction copies
f6164d3cee Bind the exported UADDLV high reduction copies
e5ed8312bb Bind the exported next-width call temporary
56737367e3 Bind the exported halfword read locals
d12887b2a2f5d23215099e2484f4b69ee3db5ad6 Bind the exported writer return-address temporary
f43328370cc04d1434f1d85fb4b1a6a935cfa8b5 Bind the exported CNT vector write temporaries

All seven complete modules pass focused Lean checking. The changed modules retain 44 theorem/lemma declarations (44 -> 44). Production source changes 0; added admissions 0; B generation 0; checker loads 0; timing runs 0. Source hashes and focused log receipts are retained in verified-sources.json and checks.json.

MOV view transition counts are 204/175. CNT and UADDLV high copies use t2921/t2922. CNT vector pointers use t2963/t2964 and the low value t2923. Next-width uses t1529. The halfword read uses t13672, load_value84 and lb_addr19/lb_value19. Writer-prefix uses t13552. The halfword and writer proofs pass at their existing default proof limits. Temporary resource-limit edits were removed.

Application proof inventory (modules/declarations), before -> after: Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are application-named proof inventory counts, not whole-application refinement closure counts.

O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1, all six witness hashes match. New complete obligations 0/0/0. M5 package closure remains open.

M6 audit: 662 manifest-listed retired paths remain absent; 1240/1240 frozen hashes match; 140 canonical C headers remain. Additional removals 0. Existing retirement entries at kprog/docs/cleanup-log.md:393 apply.

Inherited formal108 full-close exited 1 and check-close exited 2; both completed logs are preserved here compressed. Seven of the eight error modules now have subsequent focused passes. The remaining inherited module is Arm64CiliumCallerConfigHalfPre. The complete package has not been rechecked after these fixes.

Exact next step: migrate kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigHalfPre.lean to the current exported label30 prefix. Its parts/source/execute currently select s_trusted_arm64_arm64_sim_xdp_1501; formal108/check-close.log reports the first constructor failure at line 49 and follow-on source/execute failures at lines 68-82. Inspect the current exported prefix and its locals, using the already-checked Arm64CiliumCallerConfigHalfCopy.lean (source part 1449) and generated Clight/Arm64CiliumCallerParts/ as starting evidence. Preserve its current theorem statements and prove the actual prefix. Then run the full lake build followed by make check to expose further downstream dependencies; launch a sequential background driver and hand off rather than waiting if only a package build remains.

No formal109 process remains active: all focused drivers have completion files. No full rebuild was launched because the inherited HalfPre failure remains to fix. Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c 16-19. Continue the formal shared-tree csub/commit.sh exception.

The final vector commit encountered a concurrent master update, then a transient push rejection; its subsequent plain master push succeeded. Unrelated shared-tree edits were preserved.
