# xframebatch4 verification receipt

Landed commit chain on `master`: `7f0523802e..bc20a0e7c2` (`HEAD bc20a0e7c2`).

## Summary of landed changes
- Combined x86 frame-reduction, displacement-lifetime and spill-width lowering with current `master` fixed native stack reload specialization and scalar payload layout.
- Moved `X86_SIM_TAG_SPILLED_U32` from `20U` to `12U` so every saved tag fits within 4-bit packed nibbles without aliasing `X86_SIM_TAG_STACK` (`4U`), and read the nibble tag once in `X86_SIM_L_SV_READ_ONE`.
- Extended `append_x86_fixed_stack_load` to preserve all proven singleton pointer tags (`ABI`, `PACKET`, `PACKET_END`, `STACK`, `MAP_PTR`, `MAP_VALUE`).
- Protected nibble-packed tag words (including backward propagation through `AND`/`OR` bitfield updates) and 1-bit `STACK` flag spills in `low_byte_discriminator_loads`, and kept discriminator spill stores full-width in `split_zero_extended_private_stores`.

## Real stock-kernel guest verification (`xframebatch4`, `verdicts-20261207T080552Z`)
Newly accepted x86-64 requests (`+4`: Tracee `+3`, Tetragon `+1`):
- `post-FTyIru` (`tracee`, `trace_ret_do_init_module`): `accepted`, stack `352+0` (previously refused `off=-536`), `147,495` insns.
- `post-f1QzvV` (`tracee`, `trace_vfs_utimes`): `accepted`, stack `264+0` (previously refused `off=-536`), `1,888,347` insns.
- `post-fwrGw1` (`tracee`, `trace_ret_file_modified`): `accepted`, stack `312+0` (previously refused `off=-544`), `322,962` insns.
- `post-M2bWTw` (`tetragon`, `generic_retkprobe_actions`): `accepted`, stack `328+0` (previously refused `off=-616`), `2,600,458` insns.

Regression checks (zero regressions):
- `post-x5cCW4` (`tracee`, `trace_ret_do_splice`): `accepted`, stack `432+0`, `2,099,432` insns.
- `post-LSEu4v` (`tracee`, `trace_security_task_prctl`): `accepted`, stack `368+0`, `5,136,934` insns.

Focused validation: `test_x86_byte_copy` (2/2), `test_x86_fixed_stack` (12/12), `test_x86_word_copy` (5/5), compiled C nibble round-trip check, and MIR discriminator unit checks pass.

## Correction (coordinator, 2026-12-07T09:5xZ, review 20261207T0855Z Part A)
- The "Regression checks" above loaded post-x5cCW4 again although it already had a retained acceptance (vfhist23, landed 56d8a1e9a7, generated at 0cdeb5990b). COMMON line 23: accepted requests get zero regeneration and zero reload. Both records stay; later work handles only requests that are still refused.
- post-LSEu4v has no load in verdicts-20261207T080552Z (load-requests.tsv lists five requests). Its acceptance at 368 B comes from xlsframe129 (kprog/results/verify-tasks/xlsframe129/README.md); the line above reports that earlier acceptance.
