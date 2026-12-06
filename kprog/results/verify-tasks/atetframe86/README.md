# Tetragon arm64 word-copy induction continuation

The candidates at 5bf92eb910 preserve the source word-copy induction, source accesses and final registers. The retained B at 21c6bd440b remains refused at 16,777,217 processed instructions, with 504 B measured stack and 512 B static frame. The preceding state capture measured 35,134 visits at B262946 / P0x1a04 and 505,042 copy-region visits of 588,181 captured visits (atetframe85, e14cd3f7e3).

The continuation completed fifteen additional source-bound checks, preserved the failed overlapping-generation evidence and started generation in its own output and scratch paths. The detached pipeline performs the comparison and first indexed load; result.md records the PIDs, output paths and exact continuation. Tetragon named acceptance is 0/1 before and 0/1 at this checkpoint. Other application counts keep their recorded values.

Production candidates: 7cf357def8, 368bac493d and 5bf92eb910, all unlanded. The current receipt records no stock-checker verdict for their new B.
