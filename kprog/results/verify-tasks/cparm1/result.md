# Exact next step

Start from this receipt's candidate.patch, frames.json, source-evidence.txt, instruction-evidence.txt and next-step.json. The candidate source commit 9ac7ee282b is saved at /workspaces/kprog-raw/worktrees-saved/kprog-cparm1-20261205T152327Z.

Use the one permitted arm64 processing-limit diagnostic capture on the retained candidate B with agenerr21/diagnose.py and analyze.py. Measure state visits at B10931, the copy helper's packed return-byte extraction, before choosing a semantics-preserving lowering change. No acceptance reconfirmation or standard-verdict reload is needed. Preserve the 448-byte rounded chain when testing the next change. Each genuinely changed B requires bsame.py, context lookup/claim and one first load; land only on a named-request gain.

Object: /workspaces/kprog-raw/cparm1/packed-gen/arm64_qemu_corpus_19700101_000002_713901-post-rLjXt6/trusted_arm64.bpf.o.
Compiler products remain at /var/tmp/kprog-tmp/cparm1/packed-gen/arm64_qemu_corpus_19700101_000002_713901-post-rLjXt6/generated/. The ordered MIR is trusted_arm64.bpf.ordered.mir; generated C line 28280 is the source mapping. These are compiler products; the receipt keeps the decisive excerpts on the PVC.

Blocker: the candidate reaches the standard checker's 16,777,216 instruction-processing limit. There are no pending generation/load jobs and no pending load claim for this task.
