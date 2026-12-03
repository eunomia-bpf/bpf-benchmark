# arm64 conditional long-branch candidate

Source: 34bbd9c13e (full identity in source.txt). Verification tool: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
Production commits: none. The candidate has four insertions and four deletions in kprog/arm64/arm64_sim_local_bpf.h. The original condition and fallthrough select an inverted short branch over a long jump. The other atrrange11 generator changes are outside this candidate.

post-fSeJSO: before B generation failed with LLVM Branch target out of insn range (acensus6 20261203T041148Z). Newly generated B completed in 193.9 seconds and contains 444 gotol instructions. One stock-verifier load in a Spark1 KVM guest on 7.0.0-rc2+ refused at B0 after one processed instruction:

```
0: R1=ctx() R10=fp0
0: (7b) *(u64 *)(r10 -696) = r1
invalid write to stack R10 off=-696 size=8
```

The disassembly of the retained B starts with the same store. The compiler emitted this spill of the entry context; this receipt does not establish a P-side defect. The generation displacement problem is resolved for this request; acceptance remains blocked by the generated B frame.

| Application / named scope | Before generated | Newly generated | New loads | New accepted | New refused | Remaining |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tetragon / five branch failures | 0/5 | 1/5 | 1/5 | 0/1 | 1/1 | 4/5 |
| tracee / post-RWetOk | prior candidate generated | 0/1 | 0/1 | unmeasured | unmeasured | 1/1 |

Latest source census application counts, acensus6 20261203T041148Z: tetragon 45 accepted / 114 with P; tracee 46 accepted / 154 with P. This session produces no after application census and lands no generator change. Per-request states are in verdicts.tsv. The five unfinished requests have no new load verdict.

Generation first needed the worktree sparse paths kinsn/module/include, kprog/libnativeloader, kprog/formal/generated and kprog/formal/c. Those setup failures are retained in setup-generation-logs.tar.gz. Two compiler processes reached 7091372032 resident bytes; their task-owned processes were stopped and generation restarted with one worker. Serial generation completed post-fSeJSO. The next request was interrupted at this session's one-candidate handoff; its partial log is retained. The task-owned Spark guest powered down after the load.

Raw output: /workspaces/kprog-raw/abranch/. The retained B is gen/arm64_qemu_corpus_19700101_000003_665543-post-fSeJSO/trusted_arm64.bpf.o. The stock-verifier log and guest identity log are committed beside this receipt. The candidate is saved by wt.sh drop.

Next: start from candidate.patch, branch-check.json, post-fSeJSO-gen.json and verdicts.tsv. Diagnose the generated B0 spill using the arm64 simulator stack representatives and the compiler's frame allocation; keep the stock checker and P unchanged. For branch-task continuation, create a fresh task worktree, populate the four sparse dependency paths listed above, apply only candidate.patch and generate post-j41zMw, post-jOBI7f, post-jiR089, post-kVC4l0 and post-RWetOk serially. Load each newly generated B once. post-fSeJSO already has its load verdict and is not loaded again without a concrete generator change. Land only after the named-program criteria are met.

Cleanup: removed this task's compiler intermediates under /var/tmp/kprog-tmp/abranch after preserving generation logs on the PVC.
