"""Record native read and write offsets using retained linked native objects."""
from pathlib import Path
import hashlib,json,re,subprocess,sys
sys.path.insert(0,'/workspaces/repository/kprog/x86')
import trusted_specializer as ts
g=ts.gen
original=g.check_definedness
root=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall17/rotate/gen')
rows=Path('/workspaces/kprog-raw/verify-separate-20261201/requests.tsv').read_text().splitlines()
records=[]
for line in rows:
 r=line.split('\t')
 if r[3] not in ('event_execve','perf_unwind_hotspot'):continue
 proof=root/(r[0]+'-'+r[2]);reads=set();writes=set();states={}
 def checked(*args,**kwargs):
  kwargs.update(incoming_states=states)
  extent=original(*args,**kwargs)
  writes.update(kwargs['stack_value_offsets'])
  reads.update(kwargs['stack_value_reads'])
  return extent
 g.check_definedness=checked
 ins,fn,end,rd=g.parse_native_linked_program('trusted_x86',proof)
 text=g.render_program('trusted_x86',ins,fn,kind='raw',exit_addr=end,rodata16=rd,program_section='kprobe')
 define=next(l for l in text.splitlines() if l.startswith('#define X86_SIM_STACK_VALUE_WORDS'))
 rec=dict(entry=r[3],key=r[0]+'-'+r[2],proof=str(proof/'trusted_x86.proof.o'),proof_sha256=hashlib.sha256((proof/'trusted_x86.proof.o').read_bytes()).hexdigest(),states=len(states),instructions=len(ins)+sum(map(len,fn.values())),written=sorted(x for x in writes if x is not None),unknown_write=None in writes,read=sorted(x for x in reads if x is not None),unknown_read=None in reads,auxiliary_cells=list(map(int,re.findall(r'M\((\d+)\)',define))))
 records.append(rec)
 Path(sys.argv[1]).write_text(json.dumps(records,indent=2)+'\n')
 print(rec['entry'],rec['instructions'],rec['states'],'auxiliary-cells',len(rec['auxiliary_cells']),'unknown-read',rec['unknown_read'],flush=True)
