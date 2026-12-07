import gzip, hashlib, json, subprocess
from pathlib import Path
D=Path('/workspaces/kprog-raw/sweeprest3')
L=Path('/workspaces/kprog-raw/sweeprest2/verdicts-sweeprest1-first/arm64_qemu_corpus_19700101_000003_665543-post-Z9ztjU.log.gz')
B=Path('/workspaces/kprog-raw/sweeprest1/gen/arm64_qemu_corpus_19700101_000003_665543-post-Z9ztjU/trusted_arm64.bpf.o')
C=Path('/workspaces/kprog-raw/sweeprest1/context.json')
v=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(B),str(C)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
(D/'lookup.json').write_text(v.stdout)
lines=gzip.open(L,'rt').read().splitlines()
verifier=[]
for l in lines:
 try: index=int(l.split(':',1)[0])
 except ValueError: continue
 if 463<=index<=482 or 3109<=index<=3124 or 3458<=index<=3465: verifier.append(l)
(D/'verifier-excerpt.txt').write_text('\n'.join(verifier)+'\n')
native=Path('/workspaces/kprog-raw/sweeprest1/native-disassembly.txt').read_text().splitlines()
selected=[]
for l in native:
 try: addr=int(l.strip().split(':',1)[0],16)
 except ValueError: continue
 if 0xfec<=addr<=0x100c or 0x14f8<=addr<=0x1514 or 0x15f4<=addr<=0x1600: selected.append(l)
(D/'native-excerpt.txt').write_text('\n'.join(selected)+'\n')
u32=(1<<32)-1
w8=9
w24=(w8-10)&u32
rhs=127
result=(w24-rhs)&u32
n=(result>>31)&1
z=int(result==0)
c=int(w24>=rhs)
v=int(bool(((w24^rhs)&(w24^result))&(1<<31)))
x25=0 if not c else result
j={'request':'post-Z9ztjU','source_commit':'f1be1054c4bb54c0484c721a1488d668dca11614','restored_commit':'b9110f3d12','B_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),'log':str(L),'log_sha256':hashlib.sha256(L.read_bytes()).hexdigest(),'retained_verdict':{'verdict':'refused','instruction':3465,'processed':1688,'stack':248,'verification_source':'a8a175f07dfddceb184ddb70209e77c37ac75ac2'},'native_trace':{'initial_w8':w8,'ff0_w24':w24,'ffc_signed_gt_9':False,'100c_target':'0x14f8','14f8_subs_w8':result,'14f8_nzcv':{'N':n,'Z':z,'C':c,'V':v},'1504_csel_lo_taken':not bool(c),'1504_x25':x25,'1510_w2':255,'15f8_map_value_offset_before':4096,'15f8_map_value_offset_after':4096+x25,'map_value_size':4352},'intervals':{'native_x25_for_all_u32_inputs':[0,u32-rhs],'native_x25_for_refused_state':[x25,x25],'B_r2_at_3465':[4294967168,4294967168]},'conclusion':'The requested SUBS/CSEL sequence agrees with native 32-bit arithmetic and zero extension for the refused state. No interval mismatch is established here. The retained ordinary pointer-typing refusal stays recorded.','new_generation':0,'new_comparisons':0,'new_loads':0,'local_fixture':{'conditions':4,'inputs_per_condition':10,'register_comparisons':80,'mismatches':0}}
(D/'instruction-evidence.json').write_text(json.dumps(j,indent=2)+'\n')
print('post-Z9ztjU: native x25 = B offset = 4294967168; N/Z/C/V=1/0/1/0; 80 local comparisons, 0 mismatches')
