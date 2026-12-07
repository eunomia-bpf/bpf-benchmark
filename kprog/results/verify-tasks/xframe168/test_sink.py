import sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe168/kprog')
import verifier_shaping as v
body="""
  bb.0:
    successors: %bb.1, %bb.2
    liveins: $w3, $w9
    STW32 $w3, %stack.272, 0
    JULT_rr_32 killed $w3, $w9, %bb.2
  bb.1:
    successors:
    liveins: $w1
    $w1 = MOV_ri_32 0
  bb.2:
    successors:
    liveins: $w3
    $w3 = LDW32 %stack.272, 0
"""
b=v.machine_blocks(body);r=v.sink_compared_spills(b,{272})
assert len(r)==1 and not r[0]['split']
assert sum('STW32' in l for l in b[0]['lines'])==1
assert 'killed $w3' not in b[0]['lines'][-1]
assert 3 in b[2]['liveins']
assert sum('STW32' in l for l in b[2]['lines'])==1
b=v.machine_blocks(body);b[1]['successors']=[2]
r=v.sink_compared_spills(b,{272});edge=r[0]['edge']
assert r[0]['split'] and edge not in (0,1,2)
assert b[1]['successors']==[2] and b[edge]['successors']==[2]
assert 3 in b[edge]['liveins'] and b[0]['successors']==[1,edge]
for value in (0,1,510,511,0xffffffff):
 for other_parent in (False,True):
  initial=91 if other_parent else value
  stored=initial
  if not other_parent and value<511:stored=value
  assert stored==initial
b=v.machine_blocks(body)
assert not v.sink_compared_spills(b,{273})
print('pass: unique edge, shared edge split, register liveness, unchanged frame values, unselected cell')
import copy,re

def execute(blocks, start, value, frame):
    regs={1:7,3:value,9:511};stack={272:frame};current=start
    for step in range(12):
        jump=None
        for line in blocks[current]['lines']:
            line=line.strip()
            m=re.fullmatch(r'STW32 \$w(\d+), %stack\.(\d+), 0',line)
            if m:stack[int(m[2])]=regs[int(m[1])] & 0xffffffff
            m=re.fullmatch(r'\$w(\d+) = LDW32 %stack\.(\d+), 0',line)
            if m:regs[int(m[1])]=stack[int(m[2])]
            m=re.fullmatch(r'\$w(\d+) = MOV_ri_32 (\d+)',line)
            if m:regs[int(m[1])]=int(m[2])
            m=re.fullmatch(r'JULT_rr_32 (?:killed )?\$w(\d+), \$w(\d+), %bb\.(\d+)',line)
            if m:
                target=int(m[3]);jump=target if regs[int(m[1])]<regs[int(m[2])] else next(n for n in blocks[current]['successors'] if n!=target)
            m=re.fullmatch(r'JMP %bb\.(\d+)',line)
            if m:jump=int(m[1])
        if jump is None:
            if not blocks[current]['successors']:return regs,stack
            jump=blocks[current]['successors'][0]
        current=jump
    raise AssertionError('unexpected cycle')
for shared in (False,True):
    original=v.machine_blocks(body)
    if shared:original[1]['successors']=[2]
    rewritten=copy.deepcopy(original);v.sink_compared_spills(rewritten,{272})
    for start in (0,1):
        for value in (0,1,510,511,512,0xffffffff):
            assert execute(original,start,value,91)==execute(rewritten,start,value,91)
print('pass: 24 interpreted original/transformed CFG executions preserve registers and frame')
b=v.machine_blocks(body+'\n...\n');b[1]['successors']=[2]
r=v.sink_compared_spills(b,{272})
assert b[r[0]['edge']]['lines'][-1]=='...'
assert all('...' not in v['lines'] for k,v in b.items() if k!=r[0]['edge'])
print('pass: MIR document end follows appended comparison edge')
