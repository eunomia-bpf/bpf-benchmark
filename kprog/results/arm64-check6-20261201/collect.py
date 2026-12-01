"""Collect per-program kprog-verdict lines of arm64 check 6 and classify first verifier errors."""
from pathlib import Path
from collections import Counter,defaultdict
import json,re
ROOT=Path('/workspaces/repository');OUT=ROOT/'kprog/results/arm64-check6-20261201'
RUNS=[('tetragon','tetragon__observer','arm64_qemu_corpus_19700101_000003_665543'),('tracee','tracee__monitor','arm64_qemu_corpus_19700101_000002_713901'),('katran','katran','arm64_qemu_corpus_19700101_000004_805924'),('cilium','cilium__agent','arm64_qemu_corpus_19700101_000003_297251'),('bcc','bcc__set','arm64_qemu_corpus_19700101_000002_938509'),('otel','otelcol-ebpf-profiler__profiling','arm64_qemu_corpus_19700101_000003_251076')]
SKIP=re.compile(r'^(verification time |stack depth |processed \d+ insns|\d+ insns|max_states|peak_states|mark_read)')
def errlines(v):return [l.strip() for l in v.get('verification_error','').splitlines() if l.strip() and not SKIP.match(l.strip())]
def first_error(lines):
 # the first line that is not a register-state or instruction listing line is the verifier message
 for i,l in enumerate(lines):
  if re.match(r'^(\d+: \(|\d+: R\d|from \d+ to \d+|R\d+=|;|func#|Validating|libbpf|-- BEGIN|-- END|BPF)',l) or re.match(r'^\d+: \(',l):continue
  if re.match(r'^\d+: ',l) and '(' in l[:8]:continue
  return l
 return lines[-1] if lines else 'missing verification error'
def norm(l):
 l=re.sub(r'R\d+ ','R# ',l);l=re.sub(r'off=-?\d+','off=N',l);l=re.sub(r'-?\d+','N',l);return l[:110]
progs=[];apps={}
for alias,stem,run in RUNS:
 d=ROOT/'corpus/results'/run/'details/shim-logs';text=(d/(stem+'.post_rejit.log')).read_text(errors='replace')
 starts=list(re.finditer('kprog-verdict ',text));rows=[];perr=0
 for i,m in enumerate(starts):
  frag=text[m.end():starts[i+1].start() if i+1<len(starts) else len(text)]
  try:v=json.JSONDecoder().raw_decode(frag)[0]
  except json.JSONDecodeError:
   frag=re.sub(r'\[[0-9.]+ pid=\d+ tid=\d+\][^\n]*(?:\n|$)','',frag).replace('\n','')
   try:v=json.JSONDecoder().raw_decode(frag)[0]
   except json.JSONDecodeError:perr+=1;continue
  names=set(re.findall(r'native-loader jit-info original fd=\d+ id='+str(v['source_prog_id'])+r' type=(\d+) name=(\S+)',text))
  v['name']=next(iter(names))[1] if len(names)==1 else '';v['prog_type']=next(iter(names))[0] if len(names)==1 else ''
  v['first_error']='';v['err_class']='';v['app']=alias;v['run']=run
  rows.append(v)
 reqs=sorted(p.name for p in (d/'kprog-verdicts').glob('post-*') if p.is_dir())
 ev={Path(v['evidence']).name for v in rows};pend=[r for r in reqs if r not in ev]
 for v in rows:v['evidence_dir']=Path(v['evidence']).name
 apps[alias]=dict(run=run,verdicts=len(rows),accepted=sum(v['b_stock_passed'] for v in rows),requests=len(reqs),requests_without_verdict=len(pend),pending=pend,parse_errors=perr,classes=[])
 progs+=rows

GROUPS=[ # (label, regex on the last verifier message, side)
 ('B generation: clang frontend killed (SIGKILL)',r'^B generation failed','B'),
 ('pointer += pointer (address of a ctx/map pointer plus the stack arena)',r'pointer \+= pointer prohibited','B'),
 ('map value offset beyond value size (bound lost)',r'max value is outside of the allowed memory range','B'),
 ('unbounded map-value index',r'unbounded min value is not allowed','B'),
 ('unbounded size/offset argument to a helper',r'unbounded memory access','B'),
 ('B frame above 512 bytes (write to R10 below -512)',r'invalid write to stack','B'),
 ('jump sequence too complex',r'jumps is too complex','B'),
 ('program too large (16777217 insns processed)',r'BPF program is too large','B'),
 ('store through trusted kernel pointer (only read is supported)',r'only read is supported','P'),
 ('packet access without range check',r'offset is outside of the packet','P'),
 ('load beyond the typed kernel struct',r'access beyond struct','P'),
 ('context access beyond the attach point arguments',r'invalid bpf_context access','P'),
]
def last_msg(v):
 e=v['verification_error']
 if e.startswith('B generation failed'):return 'B generation failed'
 L=[l.strip() for l in e.splitlines() if l.strip() and not re.match(r'^(verification time |stack depth |processed \d+ insns)',l.strip())]
 return L[-1] if L else ''
def failing_insn(v):
 L=[l.rstrip() for l in v['verification_error'].splitlines()]
 for i in range(len(L)-1,-1,-1):
  if re.match(r'^\d+: \(',L[i]):return re.sub(r'\s+;.*$','',L[i])
 return ''
for v in progs:
 if v['b_stock_passed']:v['group']='accepted';v['side']='';continue
 m=last_msg(v);v['first_error']=m;v['b_insn']=failing_insn(v)
 for lab,rx,side in GROUPS:
  if re.search(rx,m):v['group']=lab;v['side']=side;break
 else:v['group']='unclassified: '+m[:80];v['side']='?'
t=['app\tname\tprog_type\tsource_prog_id\tb_stock_passed\tgroup\tside\tb_insn\tlast_verifier_message\tevidence_dir']
for v in progs:t.append('\t'.join([v['app'],v['name'],v['prog_type'],str(v['source_prog_id']),str(v['b_stock_passed']),v['group'],v['side'],v.get('b_insn',''),v['first_error'].replace('\t',' '),v['evidence_dir']]))
(OUT/'programs.tsv').write_text('\n'.join(t)+'\n')
tot=Counter();ex={}
for a,x in apps.items():
 c=Counter(v['group'] for v in progs if v['app']==a and not v['b_stock_passed']);x['groups']=dict(c.most_common());tot.update(c)
 for v in progs:
  if v['app']==a and not v['b_stock_passed']:ex.setdefault(v['group'],(a,v['name'],v['b_insn'],v['first_error'],v['evidence_dir']))
for a,x in apps.items():del x['classes']
(OUT/'summary.json').write_text(json.dumps(dict(apps=apps,group_totals=dict(tot.most_common()),group_examples={k:dict(app=e[0],name=e[1],b_insn=e[2],verifier=e[3],evidence=e[4]) for k,e in ex.items()}),indent=1)+'\n')
for a,x in apps.items():print(a,x['accepted'],'/',x['verdicts'],x['requests'],x['requests_without_verdict'],x['groups'])
print(dict(tot))
