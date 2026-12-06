Candidate afb2a64743: preserve arm64 tag intervals and shorten tag-update temporaries.
Tetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1. BCC, Cilium, Katran and OTel each 0/0 -> 0/0.
Nine targeted tests pass, covering all byte tags, 15 capacities, sibling preservation and bytecode comparison edges.
arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA: refused; frame 504 B; different: btf rel .relkprobe/trusted sec kprobe/trusted.
Instruction 37522; processed 4500.
arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY: refused; frame 424 B; different: btf rel .relkprobe/trusted sec kprobe/trusted.
Instruction 2530; processed 1808.
Production not landed; worktree drop exit 0.
Raw evidence: /workspaces/kprog-raw/atetframe148. Verify source c65d03ba6587a59916d4e33853e8757c12664b10.
Exact next: read instruction-evidence.json and candidate-frame-evidence.json; restore saved afb2a64743 chain in a fresh task worktree and address the measured refusal or busy claim. Compare newly generated objects and first-load only changed reserved objects. Do not repeat these indexed loads.
No running generation or load job remains. No external blocker established.
