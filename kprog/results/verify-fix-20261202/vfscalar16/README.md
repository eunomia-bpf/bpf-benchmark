# Stack-offset helper-output trial

The retained vfscalar14 offset, guarded-offset and context trials each generated one program and recorded a refusal. Their generator hunks were removed. The guarded-offset load used the separate load script after the generation script exited with `ll: command not found`.

The vfscalar15 trial generated and loaded `generic_kprobe_process_event` at source commit 61d0df03e0. The stock verifier refused B53833, `*(u32 *)(r2 + 0) = r4`, with `R2 invalid mem access 'scalar'`; stack depth was 456. Its candidate hunks were removed. Raw records: `/workspaces/kprog-raw/verify-fix-scalar15-20261202/`.

The next candidate retains the destination's entry-relative scalar offset across a helper write and uses that offset to invalidate overlapping saved stack cells. The physical helper destination is still formed by the pointer API. Design sentence: `B ≡ P` requires the interpreter to model the real CPU semantics (kprog/docs/design.md, safety argument).
