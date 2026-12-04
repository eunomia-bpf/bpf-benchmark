# Selected x86 compiler choices

The remaining three small x86 trials completed at source 5906dd48b0. The verification files came from commit 508fd438b146880fc4b7de0b44b8087745cb7257; their hashes accompany the receipt.

post-EFJCpH used pre-RA list-burr scheduling (944-byte unpacked MIR frame). The complete pipeline emitted B with maximum direct frame access 808 bytes, compared with 848 for its default B. post-MtIuQx used direct llc input (1016-byte unpacked MIR frame); the complete pipeline emitted B with maximum direct frame access 968 bytes, compared with 1000 for default. post-cFmuAG selected the default option.

Every emitted B was compared with its most recent retained B via bsame.py and queried against the shared verdict index. Two B were different and each had one first load; two retained verdicts were reused. The first-load results were added to the index.

| request | mode | verdict | instruction evidence | processed |
| --- | --- | --- | --- | ---: |
| post-EFJCpH | first load | refused | B2: R0=0, R10=fp0; store u64 at fp-640 | 3 |
| post-MtIuQx | first load | refused | B1: R0=0, R10=fp0; store u64 at fp-656 | 2 |
| post-Gx6qG2 | retained same | refused | B17: store u64 at fp-520 | 18 |
| post-cFmuAG | retained same | refused | B1: store u64 at fp-976 | 2 |

The four selected B have 0 accepted and 4 refused. The named retained request counts remain x86 Tetragon 1/3 and x86 Tracee 0/2. The historical accepted post-Gx6qG2 version retains its acceptance. Production changes: 0; no option set has met the size-rule landing condition. The post-JnVyYp default compilation and option matrix continue in the root result.md.
