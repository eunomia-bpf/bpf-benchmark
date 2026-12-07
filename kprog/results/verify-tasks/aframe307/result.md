aframe307: above frame limit; unloaded.

Candidate 2f3cfc4d072eb05fe2bd30aac393828c76d7a040 folds x30 RETURN coordinates into the existing complete SP-word store and removes the second coordinate-save pass. Native bytes, tags, widths, alignment, flags and the helper signature are preserved. The O0/O2 fixture passed 144 executions with one payload write per complete typed word. The 38 predecessor candidates were restored on master 0734e9c865.

Entry/helper frames: [664, 56] B; rounded chain 736 B. LLVM/BTF/ELF parameter types agree: ['ptr'].

trusted_arm64_arm64_sim_xdp: {'bytes': 664, 'allocation': 367, 'spill': 288, 'padding': 9} -> {'bytes': 664, 'allocation': 367, 'spill': 288, 'padding': 9}; spill size counts {'8': 35, '4': 2} -> {'8': 35, '4': 2}.
trusted_arm64_arm64_sim_xdp.native_region.capture.capture: {'bytes': 56, 'allocation': 8, 'spill': 44, 'padding': 4} -> {'bytes': 56, 'allocation': 8, 'spill': 44, 'padding': 4}; spill size counts {'8': 5, '4': 1} -> {'8': 5, '4': 1}.

Raw frame-object comparisons include each slot ID, size, offset, first instruction and source signatures. Source-signature differences describe observable slots; they do not assume allocator slot IDs identify the same value across builds.

bsame: different: rel .relkprobe/trusted sec kprobe/trusted.

Production cleanup: saved and dropped. Raw evidence: /workspaces/kprog-raw/aframe307/. Earlier verdicts stay with their B.

Retained counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.

Exact next step: Use frame-object-comparison.json and frame-instructions.json to target the remaining capture and spills in a fresh task worktree. Keep the complete-word coordinate store and one-pointer helper; generate only post-HZ4h1r, measure frames, compare B and load only a changed within-limit B under its claim.
