"""Map retained sleep-helper requests to native instructions and entry contracts."""
from pathlib import Path
import csv,gzip,json,hashlib,re,subprocess
D=Path(__file__).parent
requests=[r.split('\t') for r in Path('/workspaces/kprog-raw/verify-separate-20261201/requests.tsv').read_text().splitlines() if r.split('\t')[3]]
objects={r['key']:r for r in csv.DictReader(open('kprog/results/verify-fix-20261202/vfsmall8/objects.tsv'),delimiter='\t')}
verdicts={r['run']+'-'+r['post']:r for r in csv.DictReader(open('kprog/results/verify-fix-20261202/vfsmall8/verdicts.tsv'),delimiter='\t')}
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
windows={};out=[]
for r in requests:
 if r[3]!='generic_kprobe_process_event':continue
 key=r[0]+'-'+r[2];ident=objects[key];old=verdicts[key];meta=json.loads(Path(r[5]).read_text())
 native_hash=sha(r[4]);assert native_hash==ident['P_sha256']
 if native_hash not in windows:
  lines=subprocess.check_output(['objdump','-dr','--disassemble='+r[3],r[4]],text=True).splitlines()
  anchors=[i for i,l in enumerate(lines) if 'bpf_copy_from_user-0x4' in l or 'bpf_get_current_task-0x4' in l or l.strip().startswith(('43f:','4a6:'))]
  windows[native_hash]=['\n'.join(lines[max(0,i-8):i+13]) for i in anchors]
 source=ident['generation_input'];bp=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/gen')/source/'trusted_x86.bpf.o'
 assert sha(bp)==ident['B_sha256']
 record=dict(key=key,entry=r[3],native_object=r[4],native_sha256=native_hash,
     metadata=r[5],prog_type=meta['prog_type'],CONFIG_ITER_NUM=meta['globals']['CONFIG_ITER_NUM'],
     native_copy_from_user_pc='0x46e',native_copy_size_pc='0x469',native_copy_size=8,
     native_flag_store_pc='0x43f',native_flag_offset='rsp+0x88',native_flag_initial_value=0,native_flag_test_pc='0x4a6',native_flag_branch_pc='0x4ae',
     B_object=str(bp),B_sha256=ident['B_sha256'],B_generator_commit=ident['source_parent'],
     retained_status=old['status'],B_instruction=old['insn'],error=old['error'],
     verdict_receipt='kprog/results/verify-fix-20261202/vfsmall8/verdicts.tsv',
     classification='P contains the sleeping-helper call behind a stack-byte flag initialized to zero; B flag/address preservation remains a representation issue. P also has a later legacy task-result raw read')
 out.append(record)
assert len(out)==14
(D/'sleep-programs.json').write_text(json.dumps(out,indent=2)+'\n')
(D/'native-sleep-windows.json').write_text(json.dumps(windows,indent=2)+'\n')
unique={r['B_sha256']:r for r in out};bw=[]
for h,r in unique.items():
 lines=subprocess.check_output(['llvm-objdump-18','-d','--no-show-raw-insn','--line-numbers',r['B_object']],text=True).splitlines()
 anchors=[i for i,l in enumerate(lines) if re.search(r'^\s*\d+:\s+call 0x94$',l)]
 assert len(anchors)==1
 bw.append(dict(B_sha256=h,representative_key=r['key'],instruction_windows=['\n'.join(lines[max(0,i-9):i+5]) for i in anchors]))
(D/'B-sleep-windows.json').write_text(json.dumps(bw,indent=2)+'\n')
contracts={}
for file,name in [('vendor/linux-framework/kernel/bpf/helpers.c','bpf_copy_from_user_proto'),('vendor/linux-framework/kernel/trace/bpf_trace.c','bpf_get_current_task_proto')]:
 s=Path(file).read_text();start=s.index('const struct bpf_func_proto '+name+' = {');end=s.index('\n};',start)+3
 contracts[name]=dict(source=file,sha256=sha(file),declaration=s[start:end])
contracts['kernel_commit']=subprocess.check_output(['git','-C','vendor/linux-framework','rev-parse','HEAD'],text=True).strip()
contracts['translation']=dict(source='kprog/x86/x86_sim_local_bpf.h',macro='X86_SIM_BPF_CALL_bpf_copy_from_user',helper_id=148)
(D/'helper-contracts.json').write_text(json.dumps(contracts,indent=2)+'\n')
# Each native SKB entry keeps the physical entry layout and original widths.
out=[]
for r in requests:
 if r[3] not in {'cgroup_skb_ingress','cgroup_skb_egress'}:continue
 old=verdicts[r[0]+'-'+r[2]]
 lines=subprocess.check_output(['objdump','-dr','--disassemble='+r[3],r[4]],text=True).splitlines()
 pcs={'11','28'}
 excerpt=[l for l in lines if l.strip().split(':')[0] in pcs]
 out.append(dict(key=r[0]+'-'+r[2],entry=r[3],native_object=r[4],native_sha256=sha(r[4]),
     native_entry_instructions=excerpt,retained_status=old['status'],B_instruction=old['insn'],error=old['error'],
     entry_macro='X86_SIM_ENTRY_SKB',entry_address='bpf_cast_to_kern_ctx(ctx): physical struct sk_buff',
     public_sk_offset=168,physical_sk_offset=24,physical_offset_168_member='u32 mark / reserved_tailroom',
     correspondence_receipt='kprog/results/verify-fix-20261202/vfsmall10/skb-entry-abi.json',
     classification='Frozen P public-layout access under the physical native entry contract'))
assert len(out)==2
(D/'skb-programs.json').write_text(json.dumps(out,indent=2)+'\n')
print('sleep requests',14,'native identities',len(windows),'B identities',len(unique),'SKB entries',len(out))
