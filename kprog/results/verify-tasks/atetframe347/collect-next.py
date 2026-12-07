from pathlib import Path
import json,tarfile,subprocess,re,gzip,struct,bisect
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe347'); C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
phase='atetframe347-001'; key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
obj=R/'gen'/key/'trusted_arm64.bpf.o'; ctx=R/'next.context.json'
out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
with tarfile.open(R/(phase+'-result.tar.gz')) as t:
 for m in t:
  if m.isfile(): (out/Path(m.name).name).write_bytes(t.extractfile(m).read())
v=json.loads((out/(key+'.json')).read_text()); log=out/(key+'.log.gz')
p=subprocess.run(['python3',str(C/'tools/vindex.py'),'add',str(obj),str(ctx),v['status'],str(log),'atetframe347'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
(R/'next-index-add.stdout').write_text(p.stdout);(R/'next-index-add.stderr').write_text(p.stderr)
if p.returncode: raise RuntimeError('index add exit '+str(p.returncode))
summary=subprocess.check_output(['python3',str(C/'tools/vlog.py'),str(log)],stdin=subprocess.DEVNULL,text=True)
(R/'next-vlog.txt').write_text(summary)
m=re.search(r'\tB(\d+)\t',summary); proc=re.search(r'processed=(\d+)',summary)
evidence=dict(request='post-BZEDvA',production_commit='f48d41c66138d41a9b0cce3381d911d6aa47b288',source_commit='38d9aa56e153c2cefb166d5474210499176a434e',status=v['status'],processed=int(proc[1]) if proc else None,first_refusal=None,jumps=None,jump_log_lines=[],predecessor=dict(source_commit='f18d24b0deefe09106ac2662c5b4f3f30a7049f8',B=94715,P='0x1b64',processed=3700962),direct_frame=472,rounded_call_chain=480,log=str(log),index=json.loads(p.stdout))
if m:
 n=int(m[1])
 with obj.open('rb') as f:
  e=ELFFile(f); sec=e.get_section_by_name('kprobe/trusted');ins=list(struct.iter_unpack('<BBhi',sec.data()));b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def string(i):return strings[i:strings.index(b'\0',i)].decode()
  x=e.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',x);pos=eh[3]+eh[6];end=pos+eh[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;infos=[]
  while pos<end:
   name,num=struct.unpack_from('<II',x,pos);pos+=8
   for _ in range(num):
    off,filename,line,col=struct.unpack_from('<IIII',x,pos);pos+=size
    if string(name)=='kprobe/trusted':infos.append(dict(B=off//8,file=string(filename),source=string(line),line=col>>10,column=col&1023))
  infos.sort(key=lambda row:row['B']);i=bisect.bisect_right([row['B'] for row in infos],n)-1
  src=infos[i] if i>=0 else None
  op,regs,off,imm=ins[n];item=dict(B=n,opcode=op,registers=regs,offset=off,immediate=imm,source=src,P=None)
  prior=json.loads(Path('/workspaces/kprog-raw/atetframe342/predecessor-verdict-evidence.json').read_text())
  if src and src['source']==prior['first_refusal']['source']['source']:
   item.update(P=prior['native_P'],mapping_evidence='Same native register expression as the retained predecessor mapping; generated source file is absent.')
  mapping=json.loads((R/'next-source-pc-map.json').read_text()) if (R/'next-source-pc-map.json').exists() else {}
  if src and src['file']==mapping.get('source'):
   label=next((row for row in reversed(mapping['labels']) if row['line']<=src['line']),None)
   if label:item['P']=label['P']
  evidence['first_refusal']=item
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  if re.search(r'jump|back.?edge',line,re.I) and not re.match(r'^\d+:',line):
   evidence['jump_log_lines'].append(line.strip()[:500])
   j=re.search(r'(\d+) jumps?',line,re.I)
   if j:evidence['jumps']=int(j[1])
  if line.startswith('processed '):evidence['checker_processed_line']=line.strip()
evidence['jump_log_lines']=evidence['jump_log_lines'][-10:]
frame=json.loads((R/'next-frame-chain.json').read_text());evidence.update(production_commit=(R/'source-commit.txt').read_text().strip(),source_commit=json.loads((R/'gen'/key/'gen.json').read_text())['source_commit'],direct_frame=max((x['frame'] for x in frame['functions']),default=0),rounded_call_chain=frame['rounded_call_chain'],predecessor=json.loads((R/'instruction-evidence.json').read_text()))
(R/'next-instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
(R/'next-load-results.json').write_text(json.dumps(v,indent=2)+'\n')
print(json.dumps({'verdict':v['status'],'processed':evidence['processed'],'first_refusal_B':int(m[1]) if m else None}))
