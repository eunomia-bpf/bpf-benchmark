from pathlib import Path
import json,subprocess,re
r=Path('/workspaces/kprog-raw/aframe68');key='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY';g=r/'gen-copy-section'/key
assert (r/'generation-001.rc').read_text().strip()=='0'
meta=json.loads((g/'gen.json').read_text());assert meta['status']=='generated'
obj=g/'trusted_arm64.bpf.o';tool='/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py';comparisons={}
for task,parent in [('aframe67','gen-copy-frame'),('aframe64','gen-common-join')]:
 old=Path('/workspaces/kprog-raw')/task/parent/key/'trusted_arm64.bpf.o'
 comparisons[task]=subprocess.check_output(['python3',tool,str(old),str(obj)],text=True,stdin=subprocess.DEVNULL).strip()
s=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],text=True,stdin=subprocess.DEVNULL)
frames={};section='';function=''
for line in s.splitlines():
 m=re.match(r'Disassembly of section (.*):',line)
 if m: section=m[1]
 m=re.match(r'[0-9a-f]+ <([^>]+)>:',line)
 if m and not m[1].startswith('LBB'): function=m[1]
 m=re.search(r'r10\s*-\s*(0x[0-9a-f]+|[0-9]+)',line)
 if m:
  k=section+':'+function;frames[k]=max(frames.get(k,0),int(m[1],0))
summary={'source_commit':meta['source_commit'],'comparison':comparisons,'maximum_direct_stack_offset':max(frames.values()),'function_stack_offsets':frames,'cumulative_direct_stack_upper_bound':frames.get('kprobe/trusted:trusted_arm64_arm64_sim_xdp',0)+max((v for k,v in frames.items() if k.startswith('.text')),default=0)}
(r/'candidate-frame-summary.json').write_text(json.dumps(summary,indent=2)+chr(10));print(json.dumps(summary))
assert max(frames.values())<=512,'record frame and continue lowering before a load'
subprocess.run(['python3',str(r/'pack.py'),'batch-001',str(r/'gen-copy-section')],check=True,stdin=subprocess.DEVNULL)
