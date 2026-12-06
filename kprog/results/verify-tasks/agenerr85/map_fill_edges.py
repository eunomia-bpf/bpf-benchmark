import subprocess,re,json,bisect
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr85');B='/workspaces/kprog-raw/agenerr82/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.bpf.o'
s=json.loads(Path('/workspaces/kprog-raw/agenerr83/source-mapping.json').read_text());rows=s['sections']['kprobe/trusted'];ks=[x['B'] for x in rows];edges=[];section=''
p=subprocess.Popen(['llvm-objdump-18','-d',B],stdout=subprocess.PIPE,text=True,stdin=subprocess.DEVNULL)
for line in p.stdout:
 if line.startswith('Disassembly of section '):section=line.strip().split('section ')[1].rstrip(':')
 m=re.match(r'\s*(\d+):\s',line)
 if not m or section!='kprobe/trusted':continue
 n=int(m[1]);g=re.search(r'goto ([+-])0x([0-9a-f]+)',line)
 if not g:continue
 dest=n+1+(1 if g[1]=='+' else -1)*int(g[2],16)
 if 18876<=dest<=18925 and not 18876<=n<=18925:
  x=rows[bisect.bisect_right(ks,n)-1];edges.append({'B':n,'target':dest,'instruction':line.strip().split('\t')[-1],'source':{k:v for k,v in x.items() if k!='file'}})
assert p.wait()==0
(R/'fill-incoming-edges.json').write_text(json.dumps({'source_commit':s['source_commit'],'edges':edges},indent=2)+'\n')
print('External edges',len(edges))
for e in edges[:24]:print(e['B'],'->',e['target'],e['source'].get('P',e['source'].get('P_expansion')),e['source']['text'][:120])
