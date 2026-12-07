"""Record native CFG applicability obligations for the buffer relation."""
import collections
import hashlib
import json
import sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / 'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as isa
source = Path('/workspaces/kprog-raw/xtetlimit178/proof-native.txt')
insns = isa.parse_asm_text(source.read_text())
D = {i.addr: i for i in insns}
F = {a.addr: b.addr for a,b in zip(insns,insns[1:])}
G = {}
for i in insns:
    children = [] if i.mnemonic in {'ret','jmp'} else [F.get(i.addr)]
    if i.mnemonic.startswith('j') and i.operands and isa.has_direct_branch_target(i.operands[0]):
        children.append(i.reloc_target if i.reloc_target is not None else isa.branch_target(i.operands[0]))
    G[i.addr] = [x for x in children if x in D]
def path(start, end, forbidden=()):
    Q = collections.deque([start]); parents = {start: None}
    while Q:
        p = Q.popleft()
        if p == end:
            answer=[]
            while p is not None: answer.append(p); p=parents[p]
            return [hex(p) for p in answer[::-1]]
        for c in G[p]:
            if c not in parents and c not in forbidden:
                parents[c] = p; Q.append(c)
    return None
locations = {('X86_RSP',0x50):'base',('X86_RSP',0x70):'position',('X86_RSP',0x78):'remaining',
             ('X86_RBX',0x30):'callback_position',('X86_RBX',0x38):'callback_remaining',
             ('X86_R14',0x6410):'published_count'}
writes=[]
for i in insns:
    if i.mnemonic not in {'mov','movabs'} or not i.operands or not isa.is_mem(i.operands[0]): continue
    b,x,s,d=isa.parse_mem_terms(i.operands[0])
    if x!='X86_REG_NONE' or (b,d) not in locations: continue
    writes.append({'pc':hex(i.addr),'location':locations[b,d],'operation':i.raw})
paths = {
 'no_progress_bypasses_positive_arm': path(0xaff,0xccb,{0xb55,0xb5a,0xb5d,0xb64}),
 'positive_arm':path(0xb55,0xccb),
 'zero_remaining_bypasses_positive_arm':path(0xb67,0xccb,{0xb55,0xb5a,0xb5d,0xb64}),
 'inline_count_to_guard_exit':path(0x9d1,0xb22,{0xa40,0xa57,0xa72,0xab1}),
 'callback_count_to_return':path(0x2b3f,0x2bde,{0x2bb9,0x2c02,0x2c4d}),
}
result={'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'candidate_commit':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),
 'native_cfg_scope':'intraprocedural direct branches; helper calls opaque; no feasibility inference',
 'writes':writes,'paths':paths,
 'publication_obligations':{
 'inline':{'count':'0x9d1','position':['0xa40','0xa57','0xa72','0xab1'],'underflow_exit':'0x9d8','capacity_exit':'0x9e5'},
 'callback':{'count':'0x2b3f','position':['0x2bb9','0x2c02','0x2c4d'],'underflow_exit':'0x2b4a','capacity_exit':'0x2b57'}},
 'unconditional_rewrite_counterexample':{'path':'no_progress_bypasses_positive_arm','cursor_offset':4086,'used':0,'kept':0,'native_result':4086,'unconditional_result':4096},
 'required_fact_forms':['position=base+remaining at loop boundaries',
  'position=base+remaining+pending_amount between count and cursor publication',
  'position+used=base+4096 only on the positive output arm',
  'used=0 and retained original cursor on no-progress arm'],
 'status':'CFG obligations recorded; affine transfer and lowering outstanding'}
out=Path('/workspaces/kprog-raw/xtetlimit181/native-cfg.json')
out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'stores':len(writes),'inline_pointer_stores':4,'callback_pointer_stores':3,
 'path_lengths':{k:len(v) if v else None for k,v in paths.items()},'output':str(out)}))
