# Tracee processing-limit instruction evidence

Named request: post-g3rXmG, trace_exec_binprm, x86. Named application counts before: Tracee 0 accepted / 1 refused. After: Tracee 0 accepted / 1 refused. Other applications were not generated or loaded. Production changes: 0 lines. New generations: 0. New loads: 0.

The retained three B each reached 16,777,217 processed instructions against the 16,777,216 processing limit. Each verdict remains attached to its original B and source commit.

| Source commit | Log round | Printed instructions | Distinct indices | Maximum print frequency | from/to records |
| --- | --- | ---: | ---: | ---: | ---: |
| 4b5f19cd78 | xlimit6 | 10880 | 10880 | 1 | 0 |
| 54561f569a | xlimit8 | 10880 | 10880 | 1 | 0 |
| 04539b6ab1 | xlimit9 | 10160 | 10160 | 1 | 0 |

histogram.json records all three log identities and SHA-256 hashes, parser counts, the twenty tied top instructions with BTF source mappings, 1024-instruction print-density bins, terminal context, and checker statistics. histogram.py is the exact parser. Full instruction and jump frequency tables remain at /workspaces/kprog-raw/xlimit10/{xlimit6,xlimit8,xlimit9}-{instruction,jump}-frequency.tsv. The parser counted every instruction-form line and every from/to record in each retained log. Every observed index appeared once; every from/to count is zero. Print-density bins measure distinct printed indices, not internal checker-state frequency. The available logs therefore cannot identify the maximum-state instruction or a jump-state cluster.

cfg-mapping.json maps the terminal path and the nearest sixteen static CFG joins for each B back through BTF. The first round terminates at B147811; the second at B147798; the third at B146897. On the latest B the nearest joins are B146896 (two incoming edges), B146890 (three), and B146883 (two). They map to 32-bit operand extraction for the subtraction and to the preceding stack load. These are terminal-path joins; they have no measured state-rank.

native-context.txt disassembles the retained proof object for the latest candidate, whose .text contains P as modeled by that B. Native 0x2b14 increments R8D; 0x2b17 masks it by 0xfff; 0x2b1e loads RDI from stack+8; 0x2b23 subtracts R8D from EDI; 0x2b26 branches on unsigned borrow; 0x2b2c tests R8D; 0x2b35 masks EDI by 0x3fff. This binds the observed stack-load and operand-tag joins to P. The original request object has different offsets; the proof object is the mapping reference.

The latest retained B at 04539b6ab1 remains refused: total_states 1,178,154, peak_states 10,951, max_states_per_insn 90, stack depth 424. The processing-limit cause is recorded at the global traversal level. Its per-instruction cause remains unresolved because the retained print stream has no repeated visits or from/to transitions. A semantics-preserving join reduction cannot be selected from a per-instruction ranking that these logs do not contain. No new candidate was fabricated from that missing ranking.

The xlimit9 worktree was dropped with wt.sh drop xlimit9 after preserving its commits and diff at /workspaces/kprog-raw/worktrees-saved/kprog-xlimit9-20261205T084345Z. Candidate 04539b6ab1 has not landed. /workspaces/kprog-raw/xlimit9/state.json records its completed first load and successful verdict-index addition. No running jobs, claims created, or pending finish times in this session.

Exact next step: create the next task worktree from current master, recover the saved xlimit9 candidates, and inspect kprog/verifier_shaping.py:x86_countdown_branches and kprog/x86/x86_sim_local_bpf.h:X86_SIM_L_READ_REG_WIDTH_SHIFT_INTO. Trace scalar/tag reaching definitions for R8 and the stack+8 RDI load at native 0x2b23 using cfg-mapping.json and native-context.txt. If a semantics-preserving reduction is established, implement it, generate only post-g3rXmG, compare against the retained xlimit9 B with bsame.py, then claim/load/add a genuinely different B once. An unchanged B keeps its retained refusal. Any more detailed logging belongs to that next first load of a changed B. Do not reload these three retained B to obtain a histogram.

The requested histogram-and-cause-record alternative is complete. The acceptance blocker remains the processing limit; the specific missing evidence is internal per-instruction state frequency.
