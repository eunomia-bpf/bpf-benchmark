import inspect,sys,re,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper69')
sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
import subprocess
baseline=subprocess.check_output(['git','-C',str(w),'show','8c1a57314e:kprog/verifier_shaping.py'],text=True)
s=baseline[baseline.index('def reuse_frame_storage('):baseline.index('\ndef reconstruct_scalar_selection')]
pre="""    indirect={}
    for number,block in machine_blocks(body).items():
        lines=block['lines']
        for i,line in enumerate(lines):
            address=re.fullmatch(r'\s*\$r1 = MOV_rr %stack\.(\d+)(?:, debug-location !\d+)?',line)
            if not address:continue
            slot=int(address[1])
            for j in range(i+1,len(lines)):
                candidate=lines[j].lstrip()
                if candidate.startswith('JAL '):
                    helper=candidate.split(',')[0][4:]
                    if helper in ('113','@bpf_iter_num_new','@bpf_iter_num_next','@bpf_iter_num_destroy') and sizes.get(slot)==8:
                        indirect[(number,i)]=(slot,helper=='@bpf_iter_num_new')
                        indirect[(number,j)]=(slot,False)
                    break
                if re.match(r'\$[rw]1 =',candidate) or re.search(r'%stack\.'+str(slot)+r'\b',candidate):break
    helper_blocks=machine_blocks(body)
    indirect_lines={helper_blocks[number]['lines'][index] for number,index in indirect}
    print('indirect-effects',len(indirect),flush=True)
"""
s=s.replace('    for line in body.splitlines():',pre+'    for line in body.splitlines():',1)
s=s.replace('        if match and all(', '        if line in indirect_lines:observed |= refs\n        elif match and all(',1)
old="""            if not match:continue
            slot=int(match[1] or match[2]);bit=bits.get(slot,0)
            if not bit:continue
            store=match[1] is not None
            full = store and (sizes[slot]==4 or line.lstrip().startswith(('STD ','STD_imm ')))"""
new="""            if (number,line_index) in indirect:
                slot,full=indirect[(number,line_index)];bit=bits.get(slot,0);store=full
            else:
                if not match:continue
                slot=int(match[1] or match[2]);bit=bits.get(slot,0)
                store=match[1] is not None
                full=store and (sizes[slot]==4 or line.lstrip().startswith(('STD ','STD_imm ')))
            if not bit:continue"""
assert old in s;s=s.replace(old,new)
s=s.replace('            if full and not live & bit:', '            if full and not live & bit and (number,line_index) not in indirect:')
# Keep declaration for address-bearing cell as representative; preserve callback/type guards elsewhere.
s=s.replace('key=lambda i:-sizes[slots[i]]','key=lambda i:(-sizes[slots[i]],slots[i])')
s=s.replace('    dead_stores = set()', '    dead_stores = set()')
s=s.replace('    while unknown:', '''    diagnostic_unknown=unknown
    diagnostic_edges={slot:neighbors[i].bit_count() for i,slot in enumerate(slots)}
    Path('/workspaces/kprog-raw/copyhelper73/liveness.json').write_text(json.dumps(dict(slots=slots,unknown=[slot for slot in slots if unknown & bits[slot]],degree=diagnostic_edges,slot0_neighbors=[slot for slot in slots if 0 in bits and neighbors[slots.index(0)] & bits[slot]],slot0_liveout=[number for number in blocks if after[number] & bits.get(0,0)],max_live=max(x.bit_count() for x in list(before.values())+list(after.values()))),indent=2))
    while unknown:''')
s=s.replace('        else:eligible -= refs', '        else:\n            if 0 in refs:print("excluded-slot0",line.strip()[:170],flush=True)\n            eligible -= refs')
s=s.replace('(?:STD|STW32)', '(?:STD|STW32|STB32)')
exec(s,v.__dict__)
p=Path('/var/tmp/kprog-tmp/copyhelper71-diagnostic/early-affine.packed.mir')

original=p.read_text();out,changes=v.reuse_frame_storage(original)
diag=json.loads(Path('/workspaces/kprog-raw/copyhelper73/liveness.json').read_text())
Path('/workspaces/kprog-raw/copyhelper73/unsplit-liveness.json').write_text(json.dumps(diag,indent=2))
head,body=original.split('body:             |',1)
blocks=v.machine_blocks(body);decl=re.search(r'^  - \{ id: 0,[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',head,re.M)[0]
next_id=max(map(int,re.findall(r'  - \{ id: (\d+),',head)))+1
splits=[]
for number,block in blocks.items():
 refs=[line for line in block['lines'] if re.search(r'%stack\.0\b',line)]
 if not refs or number in diag['slot0_liveout']:continue
 if not re.match(r'\s*(?:STD(?:_imm)? .*), %stack\.0, 0',refs[0]):continue
 # Constructor storage remains in its cross-block object.
 if any('bpf_iter_num_' in line for line in block['lines']):continue
 block['lines']=[re.sub(r'%stack\.0\b','%stack.'+str(next_id),line) for line in block['lines']]
 head=head.replace(decl,decl+decl.replace('id: 0,','id: '+str(next_id)+','),1)
 splits.append(dict(block=number,slot=next_id));next_id+=1
body='\n'+'\n'.join(block['label']+'\n'+'\n'.join(block['lines']) for block in blocks.values())+'\n'
Path('/workspaces/kprog-raw/copyhelper73/split-blocks.json').write_text(json.dumps(splits,indent=2))
print('split-blocks',len(splits),flush=True)
out,changes=v.reuse_frame_storage(head+'body:             |'+body)

Path('/var/tmp/kprog-tmp/copyhelper73').mkdir(exist_ok=True)
Path('/var/tmp/kprog-tmp/copyhelper73/lifetime.mir').write_text(out)
Path('/workspaces/kprog-raw/copyhelper73/lifetime-mapping.json').write_text(json.dumps(changes,indent=2))
print('mapping',len(changes),'to-slot0',sum(c['storage']==0 for c in changes),flush=True)

import subprocess
out=Path('/var/tmp/kprog-tmp/copyhelper73/lifetime.frame.mir')
with Path('/workspaces/kprog-raw/copyhelper73/lifetime-llc.log').open('w') as log:
 r=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog','/var/tmp/kprog-tmp/copyhelper73/lifetime.mir','-o',str(out)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
d=dict(exit=r.returncode)
if out.exists():d['frames']=re.findall(r'stackSize:\s*(\d+)',out.read_text())
Path('/workspaces/kprog-raw/copyhelper73/lifetime-frame.json').write_text(json.dumps(d))
print(json.dumps(d),flush=True)
