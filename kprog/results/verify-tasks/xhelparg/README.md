# x86 helper memory arguments: diagnosis

The 62 retained refusals from xexload3 comprise Cilium 2, Tetragon 14, and Tracee 46. The stock checker refuses 45 map-lookup key arguments (R2), 15 probe-read destinations (R1), and two skb-store source arguments (R3). programs.tsv records every request, helper, argument, B index, processed instructions, native CALL instruction, source commit, verification-tool commit, bytecode digest, and retained log paths. baseline-summaries.tsv is the first inspection of all 62 logs with the coordinator's vlog.py. The retained loads used verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9.

## Diagnosed stack reload

For post-13aOPX, P at 0xbf7 loads RDI from [RSP+0x10], then calls bpf_probe_read_user at 0xbff. B3640-B3650 reads that private stack slot through bpf_probe_read_kernel and places its scalar result (zero on the shown error branch) in R1. B3653 is then refused because R1 must be a checked destination pointer. All 14 Tetragon requests reach that same native helper CALL and B index; their individual register excerpts are retained under /workspaces/kprog-raw/xhelparg/.

x86_sim_local_bpf.h initializes RSP as an offset with X86_SIM_TAG_SCALAR. X86_SIM_L_READ_REG adds the native stack base specially for RSP. Ordinary memory routing recognizes BASE==X86_RSP independently of its tag; the existing recovery selector also excludes RSP. In x86_sim_inline.h, x86_sim_inline_fault_load tests only presence and scalar tag, so it intercepts RSP-relative MOV loads and replaces typed private-stack reloads with scalar probe-read results. This is a generator defect; this receipt makes no P-side classification.

The two Cilium excerpts likewise show the skb-store source coming from a probe read of an RSP-relative slot at P0x15f8 before P0x1608. Tracee's 45 map-lookups and one probe-read have per-request native and register excerpts; the earliest lost transfer remains to be traced for each distinct path.

## Scope and verification

This session records one diagnosis. Production code changed by zero lines. There were zero new generations, loads, or timing runs. Before counts are accepted/refused: Cilium 0/2, Tetragon 0/14, Tracee 0/46. After counts are unmeasured, with all 62 pending candidate generation and load. The retained baseline verdicts remain recorded under their original run and commit identities; application-wide counts come from the coordinator census.

Native proof objects matched their original retained objects byte for byte for all 62 requests. Source correspondence reconstructs the MOV-wrapper insertion over each original generated C and checks the helper identity at the retained debug line; objdump confirms all 62 recorded native offsets are CALL instructions. Full generated sources were not written. The detailed reconstruction and excerpts remain in /workspaces/kprog-raw/xhelparg/diagnose.py, finalize.py, diagnosis.json, and post-*-context files.

The exact next step is in result.md.
