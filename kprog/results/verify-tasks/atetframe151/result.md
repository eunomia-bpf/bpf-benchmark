Candidate 07d32c8bfc: retain scalar intervals at refusal predicates and pointer additions.
Tetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0.
Sixteen targeted tests pass, covering scalar control/address dependencies, independent scalar storage, all byte tags, sibling preservation, reaching stores and half-word storage.
arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA: refused; frame 504 B; different: btf rel .relkprobe/trusted sec kprobe/trusted.
Instruction 83475; processed 12640.
arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY: refused; frame 424 B; same a0f3e6857db946da5ff157dbb0e466d79635f3df9974fb414b305afd930e943c.
Production not landed; worktree drop exit 0.
Raw evidence: /workspaces/kprog-raw/atetframe151. Verify source c65d03ba6587a59916d4e33853e8757c12664b10.
Exact next: read instruction-evidence.json and candidate-frame-evidence.json; restore saved 07d32c8bfc chain in a fresh task worktree and address the measured refusal or busy claim. Compare newly generated objects and first-load only changed reserved objects. Do not repeat these indexed loads.
No running generation or load job remains. No external blocker established.
