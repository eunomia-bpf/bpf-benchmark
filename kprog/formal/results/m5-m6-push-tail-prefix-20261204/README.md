# PUSH tail entry and source environment migration

Source commit: ea81d4fb5434f4ca2724affaf3d3bc50c3842245. Twenty proof modules passed focused Lean checks. Production source delta: 0.

The actual tail loop entry and three assignments execute in eleven internal steps, reading current RSP and computing offset 40 while preserving the complete current heap. The original post-tail continuation supplies the enclosing-loop list. Four new kernel-checked theorems cover source shape, setup, entry and their composition. Exported caller continuation and pointer-temporary bindings match current source.

Changed-module declarations: 171 -> 175. Application-named proof inventory: Cilium 568 modules / 4717 declarations -> 568 / 4717; BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0. Per-program loads: 0. Timing runs: 0.

Retained scoped O1/O2/O4 witnesses: 4/1/1 -> 4/1/1, with all six source hashes matched. New complete obligations: 0/0/0. M6: all 662 retired manifest paths are absent; all 1240 frozen hashes match; 140 canonical generated C headers remain; additional removals: 0.

Full checks on the final source:

- lake-close: exit 1, 44.07 s, peak PSS 2995871 KiB.
- make-close: exit 2, 36.26 s, peak PSS 2999293 KiB.

Next: Prove X86ProducerPushExitSource.tailRest: the actual tag selection, _x86_sim_inline_reg_tag and _x86_width_effective calls, and selected shared-word/pointer stores. Start from X86ProducerPushExitSource.tail_prefix and its eleven-step reached state, then thread the final temporaries and heap through X86ProducerPushExit.from_cache. The old unchanged-heap loop-only conclusion does not describe those effects.

Full-check module errors are retained in terminal-errors.json. Both final commands finished; background-jobs.json records their process IDs and terminal statuses.

Commits:

- 35b58ead5311848b760c38c5d638eb1b34e776be Mark Arm64ModifiedNone exported-source proof environments noncomputable
- d68d86e300a8da212d7183eb3836dbc63390effe Bind caller entry scalar continuation to current exported source
- 87c2c9c6bddbdfe352b626df4e16f02f3a4f78ea Prove actual PUSH tail entry and RSP offset setup
- db5a50ebf8ee61ec678e3f307ccd4082a83156e2 Mark Arm64ModifiedLslOneCall exported-source environments noncomputable
- 0a01d6b4cba15d6fbaf56b9aac63fb2d6770ae30 Mark Arm64CompareRhs exported-source environments noncomputable
- 085cb8fa179386c8bd7415dd2a590d587d07e227 Mark Arm64ModifiedNoneCall exported-source proof environments noncomputable
- 5ba60ca1c9506b640afbb2de1449056524d64549 Mark Arm64ProgramEntrySelectCall exported-source proof environments noncomputable
- 2a640704ba9304cc70cba69e4d23baef176680d8 Bind caller helper setup to current scalar continuation
- 203e4e10fcf6e998898a1f69faa5e25bad29d545 Use actual PUSH cache-read temporary in reached environment
- 6182cb0de42aeb20732fa4fdc60098cfbcfc4740 Mark Arm64ComparePrefix reached proof environments noncomputable
- fd88c759f948af4c41cf18d5f6b5a28d3b31a8b2 Mark Arm64ModifiedEndRead exported-source environments noncomputable
- f5240012cdccb78cae7e1db368ef433b73c79f94 Mark Arm64ProgramEntryCnegCall exported-source environments noncomputable
- 8f15d4d246bad410e62a76dcc28531480b726691 Mark Arm64CnegReadEntry exported-source environments noncomputable
- 17ead9127ad8168b337bdcb92ff1921416804eb2 Mark Arm64CompareMath exported-source environments noncomputable
- 6910b2661263ff063a821f147a3304f643c6de73 Mark Arm64ModifiedEndCall exported-source environments noncomputable
- 143df90b039a816af26a813c8ce867b3c9b98388 Bind Arm64CiliumCallerMOVHelperSetup to current exported source
- 7a841ad5754f243313ae05b61719ecfdf8c740e2 Bind Arm64CiliumCallerHelperEntry to current exported source
- 6c0dcfbd3aec4efd296e43d25be1a5f96bf7b85b Bind X86ProducerPushLossCheck to current exported source
- 5e80b448fdb8bc3d7b216247461b3e09713f92c1 Bind actual CSEL condition input pointers to current exported temporaries
- ea81d4fb5434f4ca2724affaf3d3bc50c3842245 Bind actual CMP flag stores to current exported pointer temporaries
