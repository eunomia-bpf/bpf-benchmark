import gzip,re,json,hashlib,subprocess
from pathlib import Path
R=Path('/workspaces/kprog-raw/agenerr44')
p=Path('/workspaces/kprog-raw/agenerr42/post-xKDiTz.c.gz')
instructions={}
for line in gzip.open(p,'rt'):
 for pc,text in re.findall(r'(0x[0-9a-f]+): ([^;*]+)',line):
  instructions[int(pc,16)]=text.strip()
pcs=range(0x3a68,0x3ab0,4)
tail={hex(pc):instructions[pc] for pc in pcs}; edges={}
for pc in pcs:
 text=instructions[pc]; op=text.split()[0]
 if op in ('tbz','tbnz'):
  target=int(text.split(',')[-1].strip().split()[0],16); successors=[pc+4,target]
 elif op=='b':successors=[int(text.split()[1],16)]
 else:successors=[pc+4]
 edges[hex(pc)]=[hex(t) for t in successors]
visited=set()
def visit(pc,active):
 if pc not in edges or pc in visited:return
 assert pc not in active,('cycle',pc)
 for target in edges[pc]:visit(target,active|{pc})
 visited.add(pc)
for pc in edges:visit(pc,set())
paths=[]
for seed in range(0,33,8):
 for bits in range(8):
  index=seed;stores=[]
  if bits&4:stores.append({'width':4,'index':index});index|=4
  if bits&2:stores.append({'width':2,'index':index});index+=2
  if bits&1:stores.append({'width':1,'index':index})
  paths.append({'entry_index':seed,'tail_bits':bits,'stores':stores,'exit_index':index})
observed=json.load(open('/workspaces/kprog-raw/agenerr43/distributions.json'))['distributions']['33007']['values']
offsets=sorted({s['index'] for p in paths for s in p['stores'] if s['width']==1})
assert offsets==list(range(0,40,2))==sorted(map(int,observed))
definitions={hex(pc):text for pc,text in instructions.items() if text in ['mov w9, wzr','mov w9, #0x8','mov w9, #0x10','mov w9, #0x18','mov w9, #0x20'] and 0x3400<=pc<=0x3a68}
e={'request':'post-xKDiTz','application':'tracee','architecture':'arm64','current_master':subprocess.check_output(['git','-C','/workspaces/repository','rev-parse','HEAD'],text=True).strip(),'retained_source_commit':'be46032e7401422cca9191fed09a53e72b95a186','landed_source_commit':'5393b3f0ca87a4eaea4f085f4f156caa49e936e1','retained_source_gzip':str(p),'source_gzip_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'instructions':tail,'edges':edges,'cycles':0,'entry_index_definitions':definitions,'tail_paths':paths,'byte_store_offsets':offsets,'captured_byte_store_index_visits':observed,'captured_byte_store_visits':sum(observed.values()),'scope':'Finite local tail enumeration; entry index and tail bits combined independently to explain the captured index set. Whole-program reachability is not inferred.','named_cohort':{'before':{'accepted':2,'refused':1},'after':{'accepted':2,'refused':1}},'new_generations':0,'new_verdict_loads':0,'production_changes':0}
(R/'tail-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print('tail instructions',len(tail),'cycles',0,'local cases',len(paths),'byte offsets',len(offsets),'captured visits',sum(observed.values()))
print('entry definitions',str(definitions))
