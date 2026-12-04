# formal90 result

2419242b4ec366ae8e0a479cfe6e772603e862c9 Migrate FMOV dispatch to noncomputable exported handlers
8bb5f0be93f5ec87b02736035b1b11879b859a34 Migrate Cilium SP writer arguments to the exported source temporary
59c9d34591467779339b4824c2bc0a296a4a4e41 Prove the original PUSH slot-five volatile pointer store
06578a7a1207397185d43eee80da6017b4dc69fd Migrate FMOV body inputs to noncomputable exported identifiers
fb97ca098d4f5e78ff871e6f2b845b8018ffc080 Prove the original PUSH shared tag-word assignment
d8c0b376158967a93421d5e3b26a15efeded7669 Migrate linked SP argument evaluation to the exported source temporary
c2d0b815377ffdbc593d29d97157f88228690d51 Migrate SP writer entry preservation to exported temporary identifiers
588d632d96d472a7275916f9d102fdc6e2480f51 Migrate Cilium MOV R30 word reads to exported temporary identifiers
6be59bd0a926273e1e93cf98a375a19cc8124048 Migrate Cilium R30 word reads to exported temporary identifiers
f6a1724a2660de1986d090badc706ce89da779c0 Migrate memset source to noncomputable exported handlers
a4abf035fd508719f9373b071d02d18ae12db504 Migrate Cilium MOV R30 tag reads to exported temporary identifiers
4513e55d4d8aa3925c5f2bca7c325b900ff00dc9 Migrate Cilium R30 tag reads to exported temporary identifiers
8647506aeafdd710bbe76288bdb7f2e14897b361 Compose PUSH pointer selection with its store and normalize the shared tag word
6262246eeb587b48746597c315028db9795c6d49 Migrate memset loop to noncomputable exported identifiers
f1b27b6741a45a3a0b2caf5ab740988d4a67c7fe Migrate entry resource transport to the exported noncomputable entry
8be90c1df9780ef483920ca680622a989938a627 Migrate Cilium MOV return provider to the exported temporary
5ecc8874627de8b68161f9a334350742e4fd8df5 Migrate Cilium return provider to the exported temporary
2661eadee90bf73c90b12a17158258e2c7e43ae9 Compose the original PUSH tag-word body from reached storage and writable rights

Proof modules: 15; focused exits: Arm64FmovDispatch=0, Arm64CiliumCallerSPWriterCall=0, Arm64FmovBody=0, Arm64CiliumCallerLinkedSPCall=0, Arm64CiliumCallerSPWriterEntry=0, X86ProducerPushExitSource=0, Arm64CiliumCallerMOVR30Word=0, Arm64CiliumCallerR30Word=0, Arm64MemsetSource=0, Arm64CiliumCallerMOVR30Tag=0, Arm64CiliumCallerR30Tag=0, Arm64MemsetLoop=0, Arm64ProgramEntryResourceTransport=0, Arm64CiliumCallerMOVReturnProvider=0, Arm64CiliumCallerReturnProvider=0. Production delta 0. Added admissions 0.
Changed-module declarations 220 -> 225.
Application proof inventory (modules/declarations): Cilium 568/4719 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No generation, per-program loads or timing runs.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; matching source hashes 6/6; new complete obligations 0/0/0.
M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.

lake-full: exit 1, 8.61 s
make-full: exit 2, 8.6 s
lake-second: exit 1, 266.51 s
make-second: exit 2, 55.55 s
lake-third: exit 1, 163.88 s
make-third: exit 2, 157.39 s
lake-final: exit 1, 18.52 s
make-final: exit 2, 18.58 s
tag-body2: exit 0, 9.47 s
memset-loop: exit 0, 1.04 s
resource: exit 0, 1.04 s
mov-provider: exit 0, 1.03 s
provider: exit 0, 1.03 s

Full M5/M6 package closure remains open.
Next: Compose tail_pointer_write_execute and tail_tag_body_execute with the slot-5 branch and its genuine loop exits, then compose the skipped slots, tail prefix/tag/RSP stages into X86ProducerPushExit.from_cache. The volatile pointer builtin requires CC.Star; InternalRun excludes Sbuiltin states. Thread the resulting heap, access equality and frontier through X86ProducerPushDeallocate.execute and X86ProducerPushReturn.from_cache; the current result.after conclusion omits these writes. Continue from the latest terminal-module-summary.json for remaining ARM64 migrations, then rerun lake build and make check.
Start files: kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean, X86ProducerPushExit.lean, X86ProducerPushDeallocate.lean, X86ProducerPushReturn.lean.
Raw logs/scripts: /workspaces/kprog-raw/formal90. Background jobs and expected finish UTC: background-jobs.json. Unrelated dirty packaging.json preserved.
