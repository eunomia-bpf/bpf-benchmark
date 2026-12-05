# Tracee arm64 measured caller/helper state growth

Tracee named requests post-r9Lp3W, post-LZV15h and post-zxouP5: before 0 accepted / 3 refused; after 0 accepted / 3 refused. The last application snapshot quoted by atrframe1 is 120 accepted / 34 refused from sregen1; this task adds zero verdicts. Current application totals belong to the coordinator census. Every retained verdict stays attached to its B and generating commit.

Packing candidate 59f2d3b043e9fc37b57c743b43681c5a7a7b703f restores dc3cf3dc67 onto d48a95b158. Production +5/-13 in verifier_range_shaping.h; one freeze-evidence row; zero test lines. Saved by wt.sh drop at /workspaces/kprog-raw/worktrees-saved/kprog-atrframe5-20261205T172457Z. Current-source generation and checking remain pending. The earlier 2cd528a990 candidate retains its measured rounded chain of 352 B and refused verdicts; that measurement does not measure this restored candidate. No production landing occurred.

## Measured values and instructions

The existing atrframe4 rotating capture for post-r9Lp3W B at 2cd528a990 has 660 instruction visits at each of B16275-B16281. After dynamic scalar identifiers are normalized:

- B16275 shifts R8 right by 32: 503 annotated states have unsigned 32-bit range and 157 have zero.
- B16276 increments W8: the corresponding values are unsigned 32-bit range and one.
- B16277 masks by 4095: the corresponding values are 0..4095 and one.
- B16278 reloads R1 from fp-128: 75 distinct interval representations remain, including smin32=-4089/smax32=16376. The signed lower and upper bounds differ across visits.
- B16279 stores the masked length at fp-216: two annotated representations remain.
- B16280 compares W1 and W8: 133 distinct annotated states; 33 visits lack a post-state annotation.
- B16281 reloads fp-216 into R1: two annotated representations; 131 visits lack an annotation. R1 now names the length, rather than the earlier boundary.

states.tsv gives exact counts. These are interval representations in the retained capture window, not concrete execution values or a complete chronological check. This session performed no new generation, verdict load or capture. The processing-limit verdict remains the original atrframe1 observation.

The retained source map directly associates B16275 with P0x4264 (lsr x8,x8,#32); B16280's optimized debug attribution points nearby to P0x426c. P0x4230 loads packed qstr fields, P0x4234 loads the name pointer, P0x4268 increments W8, and P0x426c masks W13. P0x4270/P0x4274 compare W22 against W13. The operand semantics identify the fp-128/R1 boundary as W22 and the masked length as W13, separately from the optimized debug attribution.

The source computes (d_name.len + 1) & (MAX_STRING_SIZE - 1) at common/filesystem.h:244 and :350. W22 corresponds to the remaining path buffer offset/budget. P0x443c tests the returned copy size and P0x444c subtracts returned W13 from W22; source updates are at filesystem.h:254-257 and :360-363. Thus the measured values include a data-derived component length and a remaining budget. The length is not a unit-step iteration counter. Distinct concrete lengths and budgets affect subsequent P operations. The requested-length/returned-count relation across the existing copy helper is the specific representation question to resolve; this capture alone does not establish a lowering fix.

## post-LZV15h producer evidence

The retained B5244/P0xa8c interval refusal and P's 4095-byte scan remain recorded. Additional source propagation routes were identified: common/context.h:91-92 zero-initializes the task_info map value; context.h:61-62 clears and fills comm; common/buffer.h:711-713 initializes an event task context and copies the entire context into task_info; tracee.bpf.c:643 copies a parent's complete task_info to a child map entry; tracee.bpf.c:4609 refreshes comm. common/filtering.h:304 supplies another comm helper call whose caller provenance belongs in an exhaustive producer argument. source-evidence.json retains the inspected spans.

These source observations do not establish a bounded-string property for every map state independently admitted at the tail-program boundary. That cross-program invariant remains open. No consumer truncation, new bound or new acceptance was introduced.

## Exact next step

Restore saved candidate 59f2d3b043 in a fresh wt.sh worktree. Start with kprog/verifier_shaping.py string-copy lowering, kprog/formal/c/VerifierLoopShaping.h:47, native-instruction-evidence.txt at P0x4270/P0x444c, and state-differences.json.gz at B16278. Resolve how requested length and returned copy count preserve the remaining-budget relation across the existing helper, then implement the supported semantics-preserving representation improvement. Identify an actual enumerated counter before applying numeric iteration. Generate the still-refused named requests, compare retained B with bsame.py, claim each changed unindexed B and load it once, then land on named-request gain. Complete the context and parent-map propagation argument before deriving any post-LZV15h bound.

Measured-cause evidence satisfies the task's alternative completion condition. The acceptance-fix path remains unfinished. Background PIDs: none; no generation or guest remains running. No new verification-tool load occurred.
