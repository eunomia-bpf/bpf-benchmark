"""Native affine publication obligations, evaluated on named instructions."""
import json
from pathlib import Path
ROOT = Path('/workspaces/kprog-raw/xtetlimit187')
native = json.loads(Path('/workspaces/kprog-raw/xtetlimit185/native-program.json').read_text())
pcs = {0x45b, 0x50f, 0x516, 0x58e, 0x595, 0x599, 0x5a0, 0x5a3,
       0x5ba, 0x5bd, 0x5c3, 0x5fa, 0x61a, 0x61f, 0x624, 0x62b,
       0x9cf, 0x9d1, 0x9d5, 0x9d8, 0x9de, 0x9e5, 0xa3d, 0xa40,
       0x2b3c, 0x2b3f, 0x2b47, 0x2b4a, 0x2b50, 0x2b57, 0x2b6a, 0x2bb9}
rows = [i for i in native if int(i['pc'],16) in pcs]
# Exact integer forms on the proven unsigned interval. A is the native
# min(length,C) + int(length<C); its defining inequality is a premise here.
initial = [dict(path='unchanged', count=4096, pointer_offset=4096),
           dict(path='ten-byte suffix', count=4086, pointer_offset=4086)]
publication = [
 dict(point='before count store', position='base + C', count='C', residual='0'),
 dict(point='after P0x9d1 / P0x2b3f', position='base + C', count='C - A', residual='A'),
 dict(point='after P0xa40 / P0x2bb9', position='base + C - A', count='C - A', residual='0')]
# This input distinguishes an equality-only fact from the bounded fact.
# It is an abstract-domain unit input, not a claim of source reachability.
c, length = 4097, 0
a = min(length,c) + int(length<c)
count = (c-a) & 0xffffffff
pointer_after_guard = c  # updated offset c-a == 4096 takes JA 0xfff
report = dict(
 source_candidate='5e05f2732a',
 native_instructions=rows,
 initialization_paths=initial,
 initialization_meet=dict(independent_count_constant=None,
                          independent_pointer_offset=None,
                          common_relation='position = base + zext32(count)',
                          common_interval=[0,4096]),
 split_publication=publication,
 guard_obligation=dict(premise='0 <= C <= 4096; A=min(length,C)+int(length<C)',
                       implication='0 <= A <= C; 0 <= C-A <= 4095',
                       exceptional_case='C=0,length=0 gives C-A=0',
                       branch_result='neither borrow nor above-4095 guard is taken'),
 equality_only_unit_input=dict(reachable_source_input='not established',
                               entry_count=c, entry_position_offset=c,
                               length=length, amount=a,
                               count_after_store=count,
                               candidate_position_offset=c-a,
                               upper_guard_taken=True,
                               published_position_offset=pointer_after_guard,
                               exit_relation_holds=pointer_after_guard==count),
 required_state=dict(stable_relation='position-base-zext32(count)=0 with count interval',
                     pending_witness='position-base-zext32(count)=A between count and position stores',
                     join='intersection of relations from every predecessor',
                     invalidation='any unaccounted overlapping write',
                     callback='project caller cells and pending witness; remove callback-local cells'),
 scope='Instruction and abstract-domain evidence; no whole-program relational proof or endpoint rewrite.')
(ROOT/'relation-transition.json').write_text(json.dumps(report,indent=2)+'\n')
print('initialization paths:',len(initial))
print('split-publication residual: 0 -> A -> 0')
print('equality-only unit input: upper guard taken; relation preserved:',pointer_after_guard==count)
