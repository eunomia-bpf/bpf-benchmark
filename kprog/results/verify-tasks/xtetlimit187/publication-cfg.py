"""Record paths from native count stores to first position publications.

The two count guards use the separately stated bounded-relation premise.
Calls remain call/return edges; their memory effects require the compiler's
existing effect summaries and are not proved by this control-flow traversal.
"""
import json
from pathlib import Path
raw=Path('/workspaces/kprog-raw/xtetlimit187')
program=json.loads(Path('/workspaces/kprog-raw/xtetlimit185/native-program.json').read_text())
D={int(r['pc'],16):r for r in program}
F={int(a['pc'],16):int(b['pc'],16) for a,b in zip(program,program[1:])}
reports=[]
for name,start,stores,guards,lo,hi in [
    ('inline',0x9d1,{0xa40,0xa57,0xa72,0xab1},{0x9d8,0x9e5},0x9d1,0xb22),
    ('callback',0x2b3f,{0x2bb9,0x2c02,0x2c4d},{0x2b4a,0x2b57},0x2b3f,0x2c68)]:
    pending=[F[start]];seen=set();published=set();exits=set();calls=set()
    while pending:
        pc=pending.pop()
        if pc in seen:continue
        seen.add(pc)
        if pc in stores:published.add(pc);continue
        if pc not in D or pc<lo or pc>hi:exits.add(pc);continue
        row=D[pc];op=row['op'];args=row['args']
        if op=='call':calls.add((hex(pc),row['helper'] or args[0]))
        if op=='ret':exits.add(pc);continue
        if op.startswith('j'):
            try:target=int(args[0].split()[0],16)
            except ValueError:
                exits.add(pc);continue
            if pc not in guards:pending.append(target)
        if op!='jmp' and pc in F:pending.append(F[pc])
    reports.append(dict(region=name,count_store=hex(start),
                        entry_premise='position=base+count; 0<=count<=4096',
                        excluded_guard_taken_edges=[hex(pc) for pc in sorted(guards)],
                        first_publications=[hex(pc) for pc in sorted(published)],
                        reached_exits_without_publication=[hex(pc) for pc in sorted(exits)],
                        call_memory_effects_to_compose=sorted(calls),visited_instructions=len(seen)))
(raw/'publication-cfg.json').write_text(json.dumps(reports,indent=2)+'\n')
for report in reports:
 print(report['region'],'publications',','.join(report['first_publications']),
       'exits without publication',','.join(report['reached_exits_without_publication']) or 'none',
       'calls',len(report['call_memory_effects_to_compose']))
