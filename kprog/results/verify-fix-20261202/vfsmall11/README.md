# Small refusal groups, 2026-12-02

The read-cells candidate generated six new B objects from the source parent and
packet-bounds binary in read-cells-source.txt. Their stock-checker verdicts and
frame offsets are in read-cells-programs.tsv; full logs are in read-cells-logs.tar.
Five completed objects were loaded while event_execve generation continued,
then event_execve was loaded. Each object was loaded once. All six remain refused.
The candidate was removed inside its writer window.

kernel_write_magic_return has one unknown auxiliary read, native PC 0x2dd1,
mov rdx,[rax+rcx]. Its specialization still enumerates all 45 cells. read-origin.json
and read-sites.json record the read locations. cell-tags.json records unknown tag
bits 67 and helper-tag-origin.json identifies the five copy-helper sites that
merge these facts into the whole private-stack cell set. Their destination rdi
has external alias False and tag bits 67; their source rdx has a stack alias.

The current frozen native object hashes match the retained BCC and two SKB
identities in ../vfsmall10/native-identities.json. native-identities-current.json
keeps these hashes and native instruction windows. The BCC raw read at PC 0x42e
and the SKB offset-168 width-8 entry access remain the P-side findings documented
in ../vfsmall10/bcc-native-read.json and ../vfsmall10/skb-entry-abi.json.

counts.tsv is the retained 388-program census from ../vfsmall8/counts.tsv at
66570b3f89 (receipt 178c9dc880): 94 accepted. This record changes no production
source. Raw generation, diagnostics and scripts remain under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall11/.
