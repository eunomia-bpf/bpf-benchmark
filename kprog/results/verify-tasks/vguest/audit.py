import csv, datetime as dt, gzip, hashlib, importlib.util, io, json, re, struct, subprocess, sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
ROOT = Path('/workspaces/kprog-raw/vguest')
TOOLS = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
spec=importlib.util.spec_from_file_location('vi',TOOLS/'vindex.py');vi=importlib.util.module_from_spec(spec);spec.loader.exec_module(vi)
rows=json.loads((ROOT/'audit-input.json').read_text())
allrows=json.loads((ROOT/'index-snapshot.json').read_text())
manifests=[]
for d in ['copyhelper18','copyhelper21','copyhelper22','copyhelper23','arefresh','aregen']:
 for p in (Path('/workspaces/kprog-raw')/d).glob('*identity.json'):
  v=json.loads(p.read_text()); manifests.append((p,v.get('files',{})))
report=[]
for r in rows:
 ctx=json.loads(r['context']); obj=Path(r['object']); log=Path(r['log'])
 objbytes=obj.read_bytes() if obj.exists() else subprocess.check_output(['zstd','-dcq',str(obj)+'.zst'],stdin=subprocess.DEVNULL)
 sha=hashlib.sha256(objbytes).hexdigest()
 key,bd,cd=vi.identity(str(obj),ctx)
 result={k:r[k] for k in ['task','request','verdict','log','object','time']}
 result['index_identity_matches']=(key==r['key'] and bd==r['B_digest'] and cd==r['context_digest'])
 result['input_manifests']=[str(p) for p,fs in manifests if fs.get(str(obj.relative_to('/workspaces')))==sha]
 rec=json.loads(log.with_suffix('').with_suffix('.json').read_text())
 result['record_matches']=(rec['key']==r['request'] and rec['status']==r['verdict'] and rec['app']==ctx['app'])
 text=gzip.open(log,'rt',errors='replace').read()
 elf=ELFFile(io.BytesIO(objbytes));symtab=elf.get_section_by_name('.symtab')
 syms=[s for s in symtab.iter_symbols() if s.name==ctx['simulator_program']]
 sec=elf.get_section(syms[0]['st_shndx']); code=sec.data()
 # libbpf appends any referenced .text routines after the selected program.
 extra=elf.get_section_by_name('.text')
 if extra and extra.name!=sec.name: code+=extra.data()
 observed=re.findall(r'^(\d+): \(([0-9a-f]{2})\) (.*)$',text,re.M)
 mismatches=[]; checked=0; offsets=0
 for istr,op,ins in observed:
  i=int(istr);pos=i*8
  if pos+8>len(code):mismatches.append([i,'outside object']);continue
  opcode,regs,off,imm=struct.unpack_from('<BBhi',code,pos); checked+=1
  if opcode!=int(op,16):mismatches.append([i,'opcode',op,hex(opcode)])
  if opcode & 7 in (4, 7):
   left=re.match(r'[rw](\d+) ',ins)
   if left and int(left[1])!=(regs & 15):mismatches.append([i,'destination register',left[1],regs & 15])
   if opcode & 8:
    right=re.search(r' [rw](\d+)(?: |$)',ins)
    if right and int(right[1])!=(regs >> 4):mismatches.append([i,'source register',right[1],regs >> 4])
   else:
    value=re.search(r' ([-]?(?:0x[0-9a-f]+|[0-9]+))(?: |$)',ins.split(';')[0])
    if value and int(value[1],0) & 0xffffffff != imm & 0xffffffff:mismatches.append([i,'immediate',value[1],imm])
  jump=re.search(r'goto pc([+-]\d+)',ins)
  if jump:
   offsets+=1
   if int(jump[1])!=off:mismatches.append([i,'branch offset',jump[1],off])
 result.update(log_instruction_observations=checked,branch_offsets=offsets,instruction_mismatches=mismatches[:20],total_instruction_mismatches=len(mismatches))
 result['same_log_other_B']=[dict(task=x['task'],request=x['request'],log=x['log']) for x in allrows if x['request']==r['request'] and x['B_digest']!=r['B_digest'] and Path(x['log']).is_file() and gzip.decompress(Path(x['log']).read_bytes())==text.encode()]
 report.append(result)
(ROOT/'audit-results.json').write_text(json.dumps(report,indent=2)+chr(10))
from collections import Counter
print('audited',len(report),'index identity matches',sum(r['index_identity_matches'] for r in report),'records match',sum(r['record_matches'] for r in report))
print('manifest B matches',sum(bool(r['input_manifests']) for r in report),'instruction mismatches',sum(r['total_instruction_mismatches'] for r in report),'duplicate logs across B',sum(bool(r['same_log_other_B']) for r in report))
for r in report:
 if r['total_instruction_mismatches'] or not r['input_manifests'] or r['same_log_other_B']:print(r['task'],r['request'].split('-post-')[-1], 'manifest',len(r['input_manifests']),'checked',r['log_instruction_observations'],'issues',r['instruction_mismatches'][:2],'same_log',len(r['same_log_other_B']))
