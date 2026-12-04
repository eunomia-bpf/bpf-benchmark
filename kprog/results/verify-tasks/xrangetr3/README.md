# Tracee local string source facts

Generated source b45e7a3e93. Named Tracee cohort: 5/8 accepted before, 5/8 accepted after; accepted losses: 0. Production changes: 0 lines. Eight changed B received eight first loads and eight durable index verdicts. Each retained P proof object is byte-identical to its predecessor. programs.tsv preserves each B, source revision, verdict, context, log, processed count and stack size. census-comparisons.tsv compares all eight with the fixed 252f7ed982 census; every comparison differs. The load decisions also compare against the more recent xrangetr2 objects.

Verification implementation: source b45e7a3e93; last kprog/verify change 508fd438b146880fc4b7de0b44b8087745cb7257. baseline-verification-identity.json records checker, kernel and verification file hashes. baseline-vindex.jsonl contains eight successful claims and eight adds. Raw retained B and P objects are in /workspaces/kprog-raw/xrangetr3/baseline/.

## Source observations

| Request | Current first refusal | Corresponding P read | Source | Missing fact |
|---|---|---|---|---|
| post-1JRXvY | B33211: r4 = *(u8 *)(r2 +0) | P0x1718: movzx esi,[rcx+rdx] | RSP+160, 64 bytes | Indexed initialization writes a zero on its copy exits; later destination writes need frame-disjoint provenance. |
| post-nQ2pqw | B22172: r4 = *(u8 *)(r4 +0) | P0x1244: movzx esi,[rcx+rdx] | RSP+208, 64 bytes | The P0xd20..0xd38 copy exits on zero or writes zero at P0xd3c; later destination writes need frame-disjoint provenance. |
| post-6ZvgvX | B19953: r2 = *(u8 *)(r2 +0) | P0xdf8: movzx esi,[rcx+rdx] | RSP+64 | P0xcad/P0xcb0 save a kernel qword; P0xddb selects this local source. The finite terminating-zero fact remains unestablished. P retains its 4095 iteration bound. |

For post-1JRXvY, the four indexed initializer zero exits are P0xf76, P0x100b, P0x10de and P0x11fe. Immediate terminating writes include P0x1071, P0x1207 and P0x14de. For post-nQ2pqw the indexed zero exit is P0xd38 and the explicit last-byte zero write is P0xd3c. These loops initialize their counter to zero, stop at 63, store the byte before testing it, and exit when that byte is zero.

source-facts.py is an analysis experiment, with no generation or loading. It recognizes the initializer zero exits, preserves facts across disjoint memory RMW, and treats register arithmetic with a memory source as a memory read. With the conservative provenance test retained, the later source-zero must facts remain false. The first remaining kills are P0x140e/P0x141c/P0x14ad and P0xf34/P0xf42/P0xfe5: destination RDI has alias False and may-tags 83, including the stack tag. The native-evidence and spill-evidence files record those states. The fixed spill at RSP+16 is a useful starting point; CellTags uses a global unknown-store union when classifying later reloads.

The explicitly conditional --assume-frame-disjoint analysis establishes the 64-byte zero fact at both P0x1718 and P0x1244. conditional-source-facts.log records this implication. That assumption was used only to isolate the missing fact in an analysis experiment. It supplied no generated B and no acceptance. The original conservative checker verdicts above remain the results of all actual loads.

The five accepted requests retain acceptance in this generation: post-9DzzgJ, post-AbkoOn, post-MvJzrl, post-nSmuIH and post-wupDSy. Their earlier B/P refusal analyses remain in the xrangetr2 and predecessor receipts. Application-wide counts belong to the coordinator's census.
