import pathlib,json,struct,hashlib,subprocess,re,gzip
from elftools.elf.elffile import ELFFile
R=pathlib.Path('/workspaces/kprog-raw/atrframe3');old=R.parent/'atrframe2'
records=json.loads((old/'arm-records.json').read_text());sites=json.loads((old/'new-site-evidence.json').read_text());out=[]
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
for site in sites:
 rec=next(r for r in records.values() if r['request']==site['request']); b=pathlib.Path(site['B']);proof=b.with_name('trusted_arm64.proof.o');ctx=json.loads(pathlib.Path(rec['context']).read_text())
 proc=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(b),rec['context']],capture_output=True,text=True)
 assert proc.returncode==0,(site['request'],proc.stdout,proc.stderr)
 index=json.loads(proc.stdout);assert index['verdict']=='refused', index
 with proof.open('rb') as f:
  elf=ELFFile(f);text=elf.get_section_by_name('.text').data();ro=elf.get_section_by_name('.native_link_rodata').data()
 table=bytes.fromhex(ctx['globals']['type_size_table']);assert table==ro[8:72]
 dis=subprocess.run(['llvm-objdump-18','-dr',str(proof)],capture_output=True,text=True,check=True).stdout
 lines=dis.splitlines();instructions={}
 for l in lines:
  m=re.match(r'\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+)',l)
  if m: instructions[int(m[1],16)]=m[3].strip()
 assert 'ldrb' in instructions[0x1fcc] and 'x24, w8' in instructions[0x1fcc]
 pcset=[0x1020,0x1024]+list(range(0x1da4,0x1e44,4))+list(range(0x1f24,0x1fd8,4))
 item={'request':site['request'],'application':'tracee','source_commit':site['source_commit'],'B':str(b),'B_sha256':sha(b),'native_proof':str(proof),'native_proof_sha256':sha(proof),'native_text_sha256':hashlib.sha256(text).hexdigest(),'request_context':rec['context'],'context_sha256':sha(rec['context']),'index_lookup':index,'map':next(x for x in ctx['maps'] if x['name']=='task_info_map'),'type_size_table_u32':[v[0] for v in struct.iter_unpack('<I',table)],'source_instructions':{hex(pc):instructions[pc] for pc in pcset if pc in instructions},'retained_refusal':site,'tail_byte_bound':{'size_producers':[0,1,2,4,8,16,28,88],'condition':'w25 bit 0 is set','only_odd_size':1,'selector':6,'w8_at_byte_read':0,'x24_map_offset':152,'byte_offset':152},'source_copy_path':{'selector':14,'map_offset':152,'size':88,'earlier_selectors':0,'args_offset_before_copy':0,'destination_end':89,'eight_byte_read_indices':list(range(0,88,8)),'first_outside_map_read_index':48,'first_outside_map_bytes':[200,207],'P_pc':'0x1f80','scope':'native suffix permitted by unconstrained map values; no runtime reachability measurement'},'classification':'Current tail-byte offset 200 is an abstraction excess; P also permits an independent eight-byte read beyond the same map value. Preserve semantic refusal.'}
 out.append(item)
(R/'evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print('requests',len(out),'index retained refused',len(out),'native text groups',len(set(x['native_text_sha256'] for x in out)))
print('tail-byte P bound: size=1, index=0, map offset=152; map size=200')
print('P wider-copy suffix: size=88, index=48, map bytes=200..207 at 0x1f80')
