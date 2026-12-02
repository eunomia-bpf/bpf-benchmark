# Native ancestry of the ten open raw-address reads

The ten retained verifier outcomes and B instruction mappings come from
../vfmin5/retained-classification.tsv. Each native proof object matches the
canonical P SHA-256 in that table. raw-address-native.txt.gz retains its
complete native disassembly, and raw-address-classification.tsv binds the
source of the address to the original native memory read.

Nine programs read the task address as raw bytes from a map value at offset
0x7dd0, then derive and dereference a kernel address. The four execve variants
and trace_check_map_func_compatibility add 0xd70 before the mapped read.
The three uprobe fallback programs add 0xb30. syscall__accept4 derives RBP
from the task address plus 0xd70 and dereferences it at P 0x195b.

trace_check_helper_call saves entry RDI in R14 and then at native stack slot
RSP+0x90. It reloads that saved entry context at P 0x110f, reads its field at
+0x68, adds four and dereferences the resulting address at P 0x1127. The
context field supplies the raw register value; it is not a lost map pointer.

These are native raw-address dereferences. Their recorded refusals remain.
This classification performs no new verifier load and changes no production
source. The ongoing PUSH/POP trial concerns the separate Tetragon map-pointer
preservation group.
