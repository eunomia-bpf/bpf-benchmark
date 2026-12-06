from pathlib import Path
import hashlib, json, re, shutil, struct, subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe106')
OLD=Path('/workspaces/kprog-raw/atetframe105')
REPO=Path('/workspaces/repository')
key='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
source='03c2eab4edaabd1520184dd17b6b788063b6f37b'
B=OLD/'gen'/key/'trusted_arm64.bpf.o'
P=B.with_name('trusted_arm64.proof.o')
def run(*args):
 return subprocess.check_output(args,cwd=REPO,stdin=subprocess.DEVNULL,text=True)
state=json.loads((OLD/'pipeline-state.json').read_text())
load=json.loads((OLD/'load-results.json').read_text())[0]
assert state['state']=='complete' and state['verdict']=='refused'
assert load['source_commit']==source and load['index']['verdict']=='refused'
assert (OLD/'finalizer.done').exists()
assert not Path('/var/tmp/kprog-worktrees/kprog-atetframe105').exists()
with B.open('rb') as f:
 e=ELFFile(f); sec=e.get_section_by_name('kprobe/trusted'); data=sec.data()
 instructions={str(i):dict(zip(('opcode','registers','offset','immediate'),struct.unpack_from('<BBhi',data,i*8))) for i in (97077,97078,97079)}
 assert instructions['97079']==dict(opcode=133,registers=0,offset=0,immediate=-1)
 assert instructions['97077']==dict(opcode=86,registers=1,offset=-45,immediate=7)
 relocs=[]
 for s in e.iter_sections():
  if s['sh_type'] in ('SHT_REL','SHT_RELA') and e.get_section(s['sh_info']).name=='kprobe/trusted':
   relocs += [x['r_offset']//8 for x in s.iter_relocations() if x['r_offset']//8==97079]
 assert not relocs
native=run('llvm-objdump-18','-d',str(P)).splitlines()
hits=[x for x in native if re.search(r'ldr\tx19, \[x20, #0x60\]',x)]
assert len(hits)==1 and int(hits[0].split(':')[0],16)==0x3f8
with P.open('rb') as f:
 e=ELFFile(f); origins={}
 for s in e.iter_sections():
  if s['sh_type'] in ('SHT_REL','SHT_RELA'):
   syms=e.get_section(s['sh_link'])
   for rel in s.iter_relocations():
    if rel['r_offset'] in (0x24,0x2c,0x30):origins[hex(rel['r_offset'])]=syms.get_symbol(rel['r_info_sym']).name
assert origins=={'0x24':'process_call_heap','0x2c':'process_call_heap','0x30':'bpf_map_lookup_elem'}
header=run('git','show',source+':kprog/arm64/arm64_sim_local_bpf.h').splitlines()
evidence=dict(request=key,source_commit=source,verify_commit=load['verify_commit'],B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),native_proof_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),verdict='refused',processed=1852,first_refusal_B=97079,instructions=instructions,call_relocations=relocs,native_P='0x3f8',native_operation=hits[0].strip(),native_origin_relocations=origins,native_pointer_definition='P0x3c: mov x20, x0 after P0x30 bpf_map_lookup_elem',source_mapping=json.loads((OLD/'instruction-evidence.json').read_text())['line_record'],source_evidence=[dict(path='kprog/arm64/arm64_sim_local_bpf.h',first_line=a,last_line=b,text='\n'.join(header[a-1:b])) for a,b in [(138,142),(1399,1402),(1569,1572)]],interpretation='B97077 falls through only for relocation-address tag 7; B97079 is the existing unsupported-operation call. At P0x3f8 the displacement is 96, which the relocation-address read path rejects. The origin of the explored tag 7 in x20 remains to be traced against the native map-lookup result.',next_step='Restore the saved candidate chain in one task worktree; trace x20 tag and payload from P0x30/P0x3c through native calls and physical spills to P0x3f8. Establish the first mismatch with native map-value provenance before changing lowering. Keep existing semantic rejections and indexed verdicts. Generate only the changed post-JJoagQ B, compare with bsame.py, then claim and load only if different.')
(R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
for n in ('pipeline-state.json','comparison.txt','vlog.txt','native-proof-identity.json','emitted-frame.json','worktree-drop.log'):
 shutil.copyfile(OLD/n,R/n)
shutil.copyfile('/workspaces/.agent-state/kprog-lanes/coordinator/cxc/atetframe106/index-lookup.json',R/'index-lookup.json')
print('Recorded P0x3f8 mapping and relocation-address rejection evidence; no generation or load.')
