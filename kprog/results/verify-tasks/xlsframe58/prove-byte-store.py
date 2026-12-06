"""Prove the memory-value part of a proposed packed-byte MIR transformation.

This proof makes no claim about final stack layout or checker acceptance.
The original volatile tag read and store remain separate source observations.
"""
import json
from pathlib import Path
from z3 import BitVec, BitVecVal, Extract, Concat, Solver, ZeroExt, unsat

word, source = BitVec('old_word', 64), BitVec('source_w', 32)
rows = []
for byte in range(8):
    shift = byte*8
    mask = ((1 << 64)-1) ^ (255 << shift)
    original = (word & BitVecVal(mask, 64)) | ((ZeroExt(32, source) & 255) << shift)
    pieces = [Extract(8*j+7, 8*j, source if j == byte else word) if j != byte else Extract(7, 0, source)
              for j in reversed(range(8))]
    direct_byte_store = Concat(*pieces)
    solver = Solver()
    solver.add(original != direct_byte_store)
    result = solver.check()
    assert result == unsat
    rows.append(dict(byte=byte, shift=shift, inequivalence=str(result)))
result = dict(request='post-LSEu4v', cases=rows, equivalent_for_all_words_and_source_w=True,
              byte_order='little endian', volatile_observations_changed=False,
              production_rewrite_applied=False,
              remaining='Restore or regenerate final MIR; replace each packed-word read/modify/write with a byte store at its byte offset; retain initialization and original reads; measure allocated frame and obtain a first indexed verdict for each changed B.')
Path('/workspaces/kprog-raw/xlsframe58/byte-store-proof.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(dict(byte_cases=len(rows), inequivalence='unsat for every byte', production_rewrite_applied=False)))
