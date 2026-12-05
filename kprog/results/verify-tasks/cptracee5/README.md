# Tracee private scalar widths

The candidate keeps four-byte and eight-byte private frame cells in separate graph-coloring groups. It retains low-word values and reuses cells of the same width. Candidate 7db62348b4 contains 531 added and 5 removed lines across verifier_shaping.py and its freeze record, including the restored predecessor candidate. It remains unlanded because post-3EJcuD has no acceptance gain.

The earlier B at 5cc926bd20 was refused at B135536 after 16,777,217 processed instructions with a 496 B stack frame. The B at 7db62348b4 differs under bsame.py and was loaded once after its index claim. It was refused at B138585 after 16,777,217 processed instructions with a 488 B frame and 140,027 bytecode instructions. The index add completed. The ordinary load ran outside the generation memory limit. Verification source commit: c65d03ba6587a59916d4e33853e8757c12664b10. source.json records object hashes and source blobs.

At the earlier B135115 join, the direct later reads at B135938 and B136232 use fp-288 bytes 0 through 3 for the return value and iterator count. The retained helper analysis records iterator writes at fp-16 through fp-9, single-byte kernel reads into fp-1 or fp-16, user copies into signal_data_map, and event output reading its source. The enumerated stack-address constructions address fp-1 and fp-16 rather than fp-288. byte-alias-evidence.json retains that evidence for B at 5cc926bd20; these instruction indices describe that earlier B.

Retained accepted/total scope counts from cptracee3, with no census refresh: x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2; copy/fill 33/43 -> 33/43; post-3EJcuD 0/1 -> 0/1. No previously accepted request was generated or loaded.

One state diagnostic for B at 7db62348b4 was interrupted by a Workspace container restart under /workspaces/kprog-raw/cptracee5/diagnostic/. This diagnostic keeps the indexed ordinary refusal and adds instruction-state evidence. result.md gives the continuation point.
