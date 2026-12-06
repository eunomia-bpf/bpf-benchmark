import subprocess,re,json,bisect
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr85');B='/workspaces/kprog-raw/agenerr82/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.bpf.o'
s=json.loads(Path('/workspaces/kprog-raw/agenerr83/source-mapping.json').read_text());rows=s['sections']['kprobe/trusted'];ks=[x['B'] for x in rows];selected=[];window=[]
p=subprocess.Popen(['llvm-objdump-18','-d',B],stdout=subprocess.PIPE,text=True,stdin=subprocess.DEVNULL)
section=None
for line in p.stdout:
 if line.startswith('Disassembly of section '):section=line.strip().split('section ')[1].rstrip(':')
 m=re.match(r'\s*(\d+):\s',line)
 if not m or section!='kprobe/trusted':continue
 n=int(m[1]);x=rows[bisect.bisect_right(ks,n)-1]
 if re.search(r'\*\(u64 \*\)\(r10 - (?:0xe8|232)\) =',line):selected.append({'B':n,'instruction':line.strip(),'source':{k:v for k,v in x.items() if k!='file'}})
 if 18876<=n<=18925 or 26034<=n<=26045 or 26550<=n<=26561:window.append({'B':n,'instruction':line.strip(),'source':{k:v for k,v in x.items() if k!='file'}})
assert p.wait()==0
(R/'spill-source-mapping.json').write_text(json.dumps({'source_commit':s['source_commit'],'stores_fp232':selected,'windows':window},indent=2)+'\n')
print('fp-232 stores',len(selected))
for x in selected[:20]: print(x['B'],x['instruction'].split('\t')[-1],x['source'].get('P',x['source'].get('P_expansion')),x['source'].get('text','')[:200])
