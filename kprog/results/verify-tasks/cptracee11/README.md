# Tracee byte-lifetime normalization

Request `post-3EJcuD`, x86 Tracee copy/fill. Production changes landed: 0. One new B generated, one bytecode comparison, one ordinary checker load, one indexed refusal.

Candidate commits:

- `700aab71f9`: restore the retained scalar-frame candidate over `dc630de674`.
- `66ceea7ef6`: compute byte liveness at machine control-flow joins and normalize dead eight-byte cells, preserving live low words.

The candidate preserves unsupported/address-taken frame cells through the existing eligibility filter. Byte liveness unions every successor and every original slot mapped to one cell. A dead cell receives a zero doubleword; a cell with only low-word liveness receives a zero word at offset 4. No checker, source application, native loader, timing entry or runtime policy changed. The new change is +46/-10 lines relative to the restored candidate; the complete candidate is +592/-6 production lines and two freeze-ledger rows relative to its master base.

Six focused checks pass: live doubleword, live low word, dead cell, live high word after a low-word store, address-taken exclusion, and successor union. Python compilation and whitespace checks pass. A separate read-only source review found no blocking issue in the byte-mask logic. Backend generation accepted the word-at-offset-4 instruction.

Generation took 221.3 seconds at `66ceea7ef6`, with the 6 GiB limit confined to generation. The output B has 303,656 instructions across its entry section and helper section. `bsame.py` reports different executable sections, relocations and BTF from cptracee10. The index claim returned reserved (exit 1). The guest ran outside the generation memory limit. Its single load is indexed as refused at B294024 after 1,760,901 processed instructions: `R1 type=scalar expected=ctx`. The recorded frame summary is 504+16 B. B294024 calls helper 25; the BTF line maps to generated source line 19924, `X86_SIM_HELPER_bpf_perf_event_output`. The earlier B at `c3570c071e` retains its refusal at B140698 after 16,777,217 processed instructions, with its original 488 B frame.

The candidate has no gained acceptance and is saved rather than landed. Clearing dead bytes alone does not establish a common representation for genuinely live pointers. The next change needs instruction-to-frame mapping and a proof of the live context representation before any further normalization.

| Retained scope | Before accepted/total | After accepted/total |
| --- | --- | --- |
| x86 Tracee copy/fill | 7/8 | 7/8 |
| x86 Tetragon copy/fill | 0/2 | 0/2 |
| arm64 Tracee copy/fill | 26/31 | 26/31 |
| arm64 Tetragon copy/fill | 0/2 | 0/2 |
| combined copy/fill | 33/43 | 33/43 |
| named request | 0/1 | 0/1 |

These are the retained scope counts from cptracee10, with the new named-request refusal added; no application-wide census ran.

Raw evidence: `/workspaces/kprog-raw/cptracee11/`. The load log, request context, claim/add records, generated objects, six-check input script, source mapping and decoded refusal window are retained there. The generation driver preserved compiler intermediates for the pending frame-mapping step.
