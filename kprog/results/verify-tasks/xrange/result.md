# Next session

Completed one diagnosis: post-GZE1UT loses the native copy-length interval 1..110 at the affine LEA/CMP/JB guard. B39631 is the linked P store at 0x1ca7; B27620 narrows only the derived temporary, leaving the length unconstrained at B27625.

Start with kprog/results/verify-tasks/xrange/README.md, post-GZE1UT.P.txt, post-GZE1UT.B.txt and post-GZE1UT.mapping.tsv. Implement pass-2 x86 affine range preservation in kprog/verifier_shaping.py, integrated through the existing x86 compare/branch lowering. The native input and metadata paths for generation are recorded under /workspaces/kprog-raw/xhelparg2/requests.tsv (post-GZE1UT). Retained B is in /workspaces/kprog-raw/xhelparg2/gen/x86_kvm_corpus_20261201_143829_608812-post-GZE1UT/trusted_x86.bpf.o.

Create a task worktree with wt.sh before production edits, generate one candidate, compare retained/candidate B with bsame.py, and load changed B once. Preserve P and the stock checker. Named accepted counts remain Tracee 0/15 and Tetragon 0/2. No source changes or new load occurred. Six requests share the refusal signature but their executable sections differ; map each independently. Remaining 16 diagnoses and all candidate checks are pending. No external blocker.
