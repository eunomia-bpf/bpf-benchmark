Copy/fill iterator candidate, round 119

Completed 2026-12-06. Production candidate f52012c134 and test candidate b6f9af07c0 were evaluated at clean source b6f9af07c0aa3486ec7932d9e5469b1be9e91bb2. This round adds zero production lines. No candidate landed because the named requests gained zero acceptances.

The predecessor pipeline exited 2 after post-fg2gAp generation succeeded: its load driver required exactly 504 bytes and stopped at a measured 512-byte frame before comparison, claim or load. post-vGBOlO was skipped. This round retained the completed post-fg2gAp B without regeneration and used the task's at-most-512-byte limit in its receipt-local driver. Both executable sections were measured: kprobe/trusted 512 bytes, .text 0 bytes.

post-fg2gAp: bsame reports different against retained round115 B. Claim returned reserved; exactly one ordinary guest load ran, outside the generation memory limit. The stock checker refused B at b6f9af07c0 after 16,777,217 processed instructions (limit 16,777,216), with max_states_per_insn 22, total_states 1,194,633 and peak_states 2,962. vindex add durably recorded this refusal. vlog-post-fg2gAp.txt summarizes the actual load. No diagnostic load ran.

The reported refusal instruction is B125842: conditional branch with offset 490. BTF maps it to X86_SIM_X86_JCC(X86_CC_NE, 0x4776, 0x47b8, x86_l_47b8), generated source line 14234. In retained proof P this is P0x4776; in the input native object it is P0x4772. native-proof-mapping.json records the matching 23-byte residual-size test sequence at offsets 0x476a and 0x4766 respectively. instruction-evidence-post-fg2gAp.json retains the refusal window and 235 references to frame offset -512. The reported instruction identifies where processing stopped; this session collected no full-state histogram.

post-vGBOlO: generated once under the separate 6 GB generation limit at the same clean source. Its frame is 512 bytes with a zero-byte .text frame. bsame reports different against its retained round115 B. Claim returned retained, reusing the post-fg2gAp refusal with identical canonical B/context key 3bcb7bee4960319c7fa3e9ef80ac5f9fb3ce9f8bc49eae86bc15d8684afb9b43. Zero guest loads ran for this request. Its retained refusal is associated with its generated B and source in records.json.

The verification source commit is b6f9af07c0aa3486ec7932d9e5469b1be9e91bb2. source-identities.json records equal candidate/shared contents for run_guest.sh, verify_guest.py and inner_shapes.py. All pipeline, generation and load exits in this round are zero. Both requests have candidate verdicts; prior verdicts remain recorded with their earlier B.

Counts before -> after, retained scope without a census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

The copyhelper117 worktree was saved and dropped after both verdict paths completed. Candidate patches are retained at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper117-20261206T064836Z; production commits remain in the repository object store. Finished compiler scratch /var/tmp/kprog-tmp/copyhelper118 and copyhelper119 was removed, with the removal recorded in kprog/docs/cleanup-log.md. Raw B, proof objects, logs, contexts and evidence remain under /workspaces/kprog-raw/copyhelper118 and copyhelper119.

Exact next step: create the next task worktree with wt.sh, restore the saved committed candidate through b6f9af07c0, and take the permitted single processing-limit diagnostic capture of this B using the working xlsframe13 capture runner. Bind that capture to this indexed refusal, map the measured instruction-state concentrations to proof and input P, and implement the next semantics-preserving lowering change at the measured site. Compare each newly changed named B with bsame, claim it and load only a reserved new B once. Reuse retained B/context verdicts. Land only on a named-request gain; otherwise save/drop the next candidate with its instruction evidence. No repeat ordinary load or completed generation is needed for this round.

Blocker: the measured processing limit remains. No jobs remain running; pipeline PID 633852 exited with status zero.
