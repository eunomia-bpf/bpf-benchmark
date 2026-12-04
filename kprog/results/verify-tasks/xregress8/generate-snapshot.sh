#!/bin/bash
set -e
ulimit -v 6291456
R=/workspaces/kprog-raw/xregress8; W=/var/tmp/kprog-worktrees/kprog-xregress8
rev=$1
python3 "$R/snapshot.py" "$rev"
python3 - "$rev" <<'COUNTER'
from pathlib import Path
import sys
p=Path('/var/tmp/kprog-worktrees/kprog-xregress8/kprog/x86/packet_bounds_ir.cpp');s=p.read_text()
if s.count('unsigned low_words=') > 1:
 s=s.replace('unsigned low_words=carry_low_word_comparisons(*module);','unsigned lane_identities=carry_low_word_comparisons(*module);').replace('<<"low-word comparison identities="<<low_words','<<"low-word comparison identities="<<lane_identities')
 p.write_text(s)
 Path('/workspaces/kprog-raw/xregress8/'+sys.argv[1]+'-build-note.txt').write_text('Applied counter-only rename from 47aa8cd557 to compile the historical source.'+chr(10))
COUNTER
g++ -isystem /usr/lib/llvm-18/include -O3 -DNDEBUG -std=gnu++20 "$W/kprog/x86/packet_bounds_ir.cpp" -o "$W/runner/build-llvmbpf/native_loader/packet-bounds" /usr/lib/llvm-18/lib/libLLVM-18.so
python3 "$W/kprog/verify/gen.py" "$R/representatives.tsv" "$R/$rev" "/var/tmp/kprog-tmp/xregress8/$rev" 3
