import sys,json,inspect
from pathlib import Path
from collections import deque
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xrangetr3/kprog/x86')
import trusted_specializer as a
from verifier_shaping import x86_scalar_copy_loops,x86_stack_string_zero_tails
code=inspect.getsource(x86_stack_string_zero_tails)
# Diagnostic mode isolates source-zero propagation from destination provenance.
code=code.replace('or not external(state, destination)', 'or False')
if '--assume-frame-disjoint' in sys.argv:
 code=code.replace('s.aliases[ri[reg]] is False and not s.tags[ri[reg]] & (1 << 4)','s.aliases[ri[reg]] is False')
 print('Conditional diagnostic: frame-disjoint destinations assumed; no generation or load',flush=True)
code=code.replace("                if i.mnemonic not in {'mov', 'movabs'}: return False", """                if i.mnemonic not in {'mov', 'movabs'}:
                    at = location(i, i.operands[0]); size = isa.operand_width(i.operands[0]) // 8
                    return fact if not overlaps(at,size) else False""")
code=code.replace("{'mov', 'movabs', 'movzx', 'movsx', 'movsxd'}","{'mov', 'movabs', 'movzx', 'movsx', 'movsxd', 'add', 'adc', 'sub', 'sbb', 'and', 'or', 'xor', 'imul'}")
code=code.replace('    folds = {}', '''    zero_edges = {}
    for n in range(7,len(insns)):
        init,cmp,jump,load,store,inc,test,back=insns[n-7:n+1]
        if [x.mnemonic for x in (init,cmp,jump,load,store,inc,test,back)] != ['xor','cmp','je','movzx','mov','inc','test','jne']:continue
        print('match-shape',hex(init.addr),init.operands,isa.reg_info(init.operands[0]),isa.parse_mem_terms(store.operands[0]),flush=True)
        cursor=isa.reg_info(init.operands[0]); byte=isa.reg_info(store.operands[1])
        if cursor is None or byte is None or init.operands[0]!=init.operands[1] or cursor[1] not in {32,64}:continue
        if isa.reg_info(cmp.operands[0])!=(cursor[0],64,0) or cmp.operands[1]!='0x3f' or isa.reg_info(inc.operands[0])!=(cursor[0],64,0):continue
        if test.operands!=(store.operands[1],store.operands[1]) or isa.reg_info(load.operands[0])[0]!=byte[0] or isa.operand_width(store.operands[0])!=8:continue
        base,index,scale,off=isa.parse_mem_terms(store.operands[0]);s=states[store.addr]
        if base!='X86_RSP' or index!=cursor[0] or scale!=0 or type(s.aliases[ri[base]]) is not int:continue
        if isa.branch_target(back.operands[0])!=cmp.addr or parents[cmp.addr]!={init.addr,back.addr}:continue
        window=[cmp,jump,load,store,inc,test,back]
        if any(parents[y.addr]!={x.addr} or x.end_addr!=y.addr for x,y in zip(window,window[1:])):continue
        zero_edges[back.addr]=(s.aliases[ri[base]]+off,63)
    print('source-zero-edges', {hex(pc):v for pc,v in zero_edges.items()},flush=True)
    folds = {}''')
code=code.replace('                    merged = value if dest not in facts else facts[dest] and value', '''                    if pc in zero_edges and dest == next_.get(pc):
                        at,size=zero_edges[pc]
                        if origin<=at and at+size<=origin+last+1:value=True
                    merged = value if dest not in facts else facts[dest] and value''')
code=code.replace('            if facts.get(load.addr):', '''            if last==63:
                print('source-must-zero',hex(load.addr),facts.get(load.addr),'origin',origin,'last',last,flush=True)
                print('fact-kills',[(hex(pc),by[pc].mnemonic,by[pc].operands) for pc,fact in facts.items() if fact and not transfer(by[pc],True)],flush=True)
            if facts.get(load.addr):''')
scope={'deque':deque};exec(code,scope)
for post in ('post-1JRXvY','post-nQ2pqw','post-6ZvgvX'):
 root=Path('/workspaces/kprog-raw/xrangetr3/baseline')/('x86_kvm_corpus_20261201_143829_608812-'+post)
 insns,_,exit_,_=a.gen.parse_native_linked_program('trusted_x86',root)
 states={};a.gen.check_definedness(insns,{},exit_,a.gen,incoming_states=states,packet_abi=False)
 print(post,flush=True)
 print('diagnostic-folds',scope['x86_stack_string_zero_tails'](insns,x86_scalar_copy_loops(insns,isa=a.gen),states,isa=a.gen),flush=True)
