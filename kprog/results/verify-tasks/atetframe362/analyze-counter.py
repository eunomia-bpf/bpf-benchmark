from pathlib import Path
import gzip,re,json,collections,struct,bisect,hashlib,subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe362')
V=json.loads(Path('/workspaces/kprog-raw/atetframe360/load-results.json').read_text())[0]
B=Path(V['B'])
rows=json.loads((R/'source-map.json').read_text()); keys=[x['B'] for x in rows]
def loc(n):
 x=rows[max(0,bisect.bisect_right(keys,n)-1)]
 return dict(B=n,P=x['P'],source_line=x['line'],source_line_matches=x['source_line_matches'])
heads=[56782,56803]
values={n:collections.defaultdict(collections.Counter) for n in heads}; visits=collections.Counter()
for line in gzip.open(V['log'],'rt',errors='replace'):
 m=re.match(r'^(\d+): \(',line)
 if not m or int(m[1]) not in heads: continue
 n=int(m[1]);visits[n]+=1
 if ';' in line:
  for name,val in re.findall(r'(R\d+|fp-\d+)=([^;]*?)(?= (?:R\d+|fp-\d+)=|$)',line.split(';',1)[1].strip()):values[n][name][val]+=1
with B.open('rb') as f:
 e=ELFFile(f); code=e.get_section_by_name('kprobe/trusted').data()
 decoded=[]
 for n in range(56782,56804):
  op,regs,off,imm=struct.unpack_from('<BBhi',code,n*8)
  decoded.append(dict(**loc(n),opcode=op,dst=regs&15,src=regs>>4,offset=off,immediate=imm))
summary=[]
for n in heads:
 out=dict(**loc(n),printed_visits=visits[n],fields={})
 for name,c in values[n].items():
  nums=[int(v) for v in c if re.fullmatch(r'-?\d+',v)]
  out['fields'][name]=dict(distinct=len(c),numeric_min=min(nums) if nums else None,numeric_max=max(nums) if nums else None,first_values=list(c.items())[:4],last_values=list(c.items())[-4:])
 summary.append(out)
report=dict(request='post-JJoagQ',source_commit=V['source_commit'],verify_commit=V['verify_commit'],B_sha256=hashlib.sha256(B.read_bytes()).hexdigest(),verdict='refused',processed=9760705,jump_sequence=65537,frame=368,rounded_chain=384,endpoint=loc(56803),head_states=summary,instructions=decoded,scope='Existing first-load log only; no regenerated B, claim, load or diagnostic capture.')
(R/'outer-counter-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for h in summary:
 print('head',h['B'],h['P'],'visits',h['printed_visits'])
 for k,v in h['fields'].items():
  if k in ['R1','R6','fp-232']:print(k,json.dumps(v))
