# Tracee arm64 byte-copy state measurements

The named Tracee cohort retains 2/3 accepted before and after this task. post-BYpc61 and post-JKA8lH retain their accepted verdicts. post-xKDiTz retains its refusal at B28382 after 16,777,217 processed instructions, for source be46032e74, landed as 5393b3f0ca. No B was generated or loaded by this task; no production change was made.

The completed Spark2 capture from agenerr42 was recovered. The source and workspace archives have matching SHA-256 a6e98765c8e51243eea55ceffc02fee73d4e6116b1f4746b55527364942b6879. The automatic Spark analysis had stopped on extraction permissions. Analysis with the correct 33,373-instruction main-section boundary completed on the workspace. It counted 670,211 instruction visits over 18,923 instruction indices in the retained rotating-buffer portion.

B33006 through B33014 each have 2,328 visits and map to P0x3aa8, strb w8, [x10, w9, uxtw]. Across all 2,328 recorded observations at B33007, R9 takes exactly the twenty even values 0 through 38. B33009 adds 80, giving offsets 80 through 118, and B33011 shifts by three, giving tag slots 10 through 14. B33019 through B33022 form a local stack-tag address from that slot. B33033 writes the scalar tag, and B33037 writes the architectural byte. B33038 returns to the enclosing path.

The next measured group, B32888 through B32890, has 1,428 visits each and maps to P0x3a94, strh w10, [x11, w9, uxtw]. The sampled states show index values 0, 4, 8, 12, 16, 20, 24, 28, 32 and 36. P0x3a98 advances w9 by two before the byte tail at P0x3aa8. The original refusing instruction B28382 maps to P0x2aa0, ldr x11, [x11, #8].

These measurements locate repeated state visits in the indexed halfword/byte copy and its scalar stack-tag update. They identify the reduction target; they do not establish which alternative lowering will reduce total checker work. The full distributions, instruction mapping, diagnostic identity and retained verdict are in measured-cause.json. The diagnostic metadata records refusal; its truncated textual checker log supplies no terminal processed count. The indexed verdict above remains unchanged.

Raw capture and scripts are retained under /workspaces/kprog-raw/agenerr42 and /workspaces/kprog-raw/agenerr43. The task worktree was created at 31f6743b4a and dropped without edits. The measured-cause completion condition is met. A semantics-preserving compiler reduction remains the next step, detailed in result.md. There are no active jobs from this task.
