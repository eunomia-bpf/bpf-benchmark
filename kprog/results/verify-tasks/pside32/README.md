# Boot-bound type-table provenance and parser proof

Tracee named-request acceptance: x86 0/2 to 0/2; arm64 0/2 to 0/2.
Producer families remain 6 proved, 9 open, 0 failing. Production changes,
program generations, loads and claims: zero. All sixteen retained P, B,
context and log digests match pside31. Each earlier verdict remains with its B.

The arm64 launcher selects
`/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image`.
Its SHA256 is
`0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265`.
Its embedded banner identifies build #5, 2026-11-30 02:56:00 UTC.
The retained Image and retained BTF have identical complete BTF bytes:
`7480b3e2929d56059186bf117aa5121861354abd0e8d2f1f4253d19498566338`.
At ELF address offsets 0x19af808, 0x19b00b0 and 0x19b00c0, the Image
contains the three selected set headers and their entries. They decode to
arena IDs 69054/69056/69060 and skb IDs 69300/69301, with the intended
function names. The offset basis is the ELF's lowest allocated section,
0xffff800080000000; the complete BTF bytes independently bind this coordinate
check to the Image. Full table membership is retained in raw provenance.json.

The retained arm64 vmlinux contains that same older BTF, while its table
bytes match both `.tmp_vmlinux1.BTF_ids` and `vmlinux.unstripped` from the
2026-12-01 05:20 build artifacts. The latter's own BTF decodes 69311 as
bpf_dynptr_from_skb. Thus the selected name discrepancy comes from combining
older BTF with later table bytes in the retained ELF; raw decoding is
consistent within each corresponding pair. The exact historical mutation
command and Image source checkout are not recovered. Modification times
support the ordering and do not establish artifact identity by themselves.
All paths, complete artifact digests, section digests, commands and generated
build headers appear in evidence.json. The ten compared callback bodies have
identical Image and retained-ELF bytes despite whole-text differences.

The x86 bzImage was decompressed with the existing extract-vmlinux script,
without a build or boot. Its .text, .BTF and .BTF_ids match the retained x86
ELF section digests. Its selected sets decode as declared. This comparison
establishes no arm64-style selected-table discrepancy on x86.

Joining source registrations to the boot tables gives 133 cgroup, 214
tracing and 97 SK_SKB built-in candidates on each architecture. Corrected
function names/flags agree across architectures; counts alone did not expose
the earlier arm64 name differences across 33 sets. These remain candidate
supersets, subject to hook filters, typed argument permissions and modules.
The sole direct sk_buff-spelling parameter candidate in each group is
bpf_dynptr_from_skb. Its body and bpf_dynptr_init write the output descriptor,
not the packet header. This local effect does not exclude later descriptor
consumers or independent callback references to the same header.

88-parser remains open. Neither a complete alias/callback exclusion nor an
admitted failing history has been established. No pointer fact or lowering
change follows from this receipt. P still loads bytes [168,176); each retained
B still reaches the scalar argument refusal recorded in evidence.json.

Raw evidence: `/workspaces/kprog-raw/pside32/`. Reproduce provenance extraction
with its audit.py after extracting x86 bzImage to
`/var/tmp/kprog-tmp/pside32/x86-boot.elf`; no program load is involved.
