# formal108 result

Committed and pushed ten proof-only migration fixes:
7f6553a1bf8638f5748faa7275a46021a1927cd0 Read the current exported x86 carry byte temporary
e96068a877c6e70bcbbc1cc89365e861717c6bf4 Select the current exported LINK label source part
9f3e8bfe3ff7a7b48002bae44a023d2ed972b679 Bind current CNT reduction call temporaries
b20e6e77807f8f7e8001df8208fce6a0fc742214 Select the exported x86 sign flag assignment
6817e7c4053986ed1e26eee6aaea871b538189c5 Bind current MOV dispatch temporaries
ab918fd574eb8a1f6f998d608976ef08b53bf326 Bind current CNT entry pointer temporaries
ec6c6d362cf16bdf9c7e6cc051aca46b35eefef3 Count the current MOV call transitions
ba853ea527940e22edf77567ffdacb1cd378c5eb Select the exported x86 overflow flag assignment
2ac5baaaacc08b7a61955c383ce38c65079c9ca8 Bind the current halfword copy source and local names
56ea4c3d4f319cf3b970a912debffcda30d469fb Count the complete zero-register read transitions

All ten complete modules pass focused Lean checking against their available imported objects. The ten modules retain 103 theorem/lemma declarations (103 -> 103). Proof delta +24/-24; production source delta 0; added admissions 0. No B generation, checker loads or timing runs. Verified source hashes, focused logs and exit codes are committed alongside this result.

The first five fixes bind the actual LINK source part 9478, x86 CF byte t256, SF assignment ALU_IMM_67/t232, MOV dispatch t2958/t2957 and CNT call t2968/t2966 -> t2922/t2923. The following five fixes select halfword part 1449 with local load_value84 and lb_addr19, CNT pointer t2967/t2965, OF assignment ALU_IMM_68/t231, and the actual MOV/MOVK transition counts. The halfword source and memcpy argument equalities now pass. MOV call totals are 204/175; the zero-register read is 56 steps and its suffix composition is 88. The source units keep their distinct temporary names.

Application proof inventory (modules/declarations), before -> after: Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; all six witness hashes match; new complete obligations 0/0/0. M5 package closure remains open.

M6 audit: 662 manifest-listed retired paths remain absent; 1240/1240 frozen hashes match; 140 canonical C headers remain. Additional removals 0. Existing retirement entries at kprog/docs/cleanup-log.md:393 and subsequent formal M6 audit entries apply. Detailed evidence is in kprog/formal/results/m5-m6-closure-bindings-20261205/.

Inherited formal106 lake build ended with exit 1, make check with exit 2. A new sequential lake build then make check driver remains active, PID 617977, started 2026-12-05T08:14:46Z; estimated completion 2026-12-05T09:14:46+00:00 (estimate). It uses CPUs 16-19 and LEAN_NUM_THREADS=2. Logs/completion codes: /workspaces/kprog-raw/formal108/{full-close,check-close}.{log,rc}. Source at driver launch was 6817e7c4053986ed1e26eee6aaea871b538189c5; subsequent proof fixes were committed while it was running, ending at 56ea4c3d4f319cf3b970a912debffcda30d469fb. Its first build already logged failures for HalfCopy, CntReadEntry, MovImmediateCall, MovKeepSuffix and SubOfStore before the final fixes; every one now has its own subsequent focused pass. current-build-errors.json preserves those earlier errors. The driver next runs make check, including its own lake build on updated source. A focused pass does not establish full package closure.

Exact next step: inspect full-close.rc and check-close.rc plus terminal errors in their paired logs. Preserve the first build's recorded outcome. The make check lake build supplies a subsequent package outcome after the fixes. If make check completes successfully, record the final package validation and recount; otherwise fix the first newly exposed downstream proof error under kprog/formal/KProgFormal/ClightRefinement/ and continue package closure. Start from the module and line named in check-close.log. The ten corrected files and hashes are listed in verified-sources.json. There are no own pending proof edits and all focused jobs have ended. Only closure driver 617977 remains active; no task process is waiting. Preserve unrelated shared-tree edits.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c 16-19. Use the formal shared-tree csub/commit.sh exception.
