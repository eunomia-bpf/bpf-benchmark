"""Check high-word proofs at spills and control-flow joins."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1] if len(sys.argv)>1 else '/workspaces/repository')/'kprog'))
from frame_webs import private_word_sources_zero_extended as proof
cases=[('word_load',['$w1 = LDW32 %stack.0, 0'],True),('wide_unknown',['$r1 = LDD %stack.0, 0'],False),('copy_wide',['$r2 = LDD %stack.0, 0','$w1 = COPY $w2'],False),('copy_word',['$w2 = LDW32 %stack.0, 0','$w1 = COPY $w2'],True),('pseudo_unknown',['$w1 = IMPLICIT_DEF'],False),('alu32_move',['$r2 = LDD %stack.0, 0','$w1 = MOV_rr_32 $w2'],True),('wide_constant',['$r1 = LD_imm64 4294967296'],False)]
results=[]
for name,defs,want in cases:
 lines=defs+['STW32 $w1, %stack.1, 0'];blocks={0:dict(lines=lines)}
 got=proof(blocks,{0:set()},[(0,len(defs),True,0,4)])
 assert got==want,(name,got,want)
 results.append(dict(name=name,passed=True))
for wide,want in [(False,True),(True,False)]:
 blocks={0:dict(lines=[]),1:dict(lines=['$w1 = MOV_ri_32 6']),2:dict(lines=['$r1 = LDD %stack.0, 0'] if wide else ['$w1 = LDW32 %stack.0, 0']),3:dict(lines=['STW32 $w1, %stack.1, 0'])}
 got=proof(blocks,{0:set(),1:{0},2:{0},3:{1,2}},[(3,0,True,0,4)])
 assert got==want,(wide,got,want)
 results.append(dict(name='mixed_join' if wide else 'word_join',passed=True))
Path('/workspaces/kprog-raw/vfhist23/unit.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(dict(passed=len(results),failed=0)))
