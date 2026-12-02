import sys,json,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,'/workspaces/repository/kprog/x86')
import trusted_specializer as ts
g=ts.gen
original=g.check_definedness
out=Path(sys.argv[1]);requests=Path(sys.argv[2]);records=[]
for row in requests.read_text().splitlines():
 r=row.split('\t');key=r[0]+'-'+r[2]
 proof=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall17/rotate/gen')/key
 reads=set();writes=set();states={};unknown=[]
 def profile(frame,event,arg):
  if event=='call' and frame.f_code.co_name=='read_alias':
   local=frame.f_locals;p=local['location']
   if type(p) is int:reads.add(p)
   elif p is None:
    parent=frame.f_back
    while parent and parent.f_code.co_name!='_check_definedness':parent=parent.f_back
    if parent:
     loc=parent.f_locals;pc=loc.get('current_pc');operand=frame.f_back.f_locals.get('operand')
     base,ix,scale,disp=g.parse_mem_terms(operand) if operand else ('X86_REG_NONE','X86_REG_NONE',0,0)
     incoming=loc['incoming'];idx=loc['index']
     if any(reg!='X86_REG_NONE' and incoming.tags[idx[reg]] & (1<<4) for reg in (base,ix)):unknown.append(pc)
   elif hasattr(p,'offsets'):reads.update(p.offsets)
 def checked(*a,**kw):
  kw.update(incoming_states=states)
  sys.setprofile(profile)
  try:extent=original(*a,**kw)
  finally:sys.setprofile(None)
  writes.update(kw['stack_value_offsets'])
  return extent
 g.check_definedness=checked
 ins,fn,end,rd=g.parse_native_linked_program('trusted_x86',proof)
 allins={i.addr:i for i in ins+sum(fn.values(),[])}
 text=g.render_program('trusted_x86',ins,fn,kind='raw',exit_addr=end,rodata16=rd,program_section='kretprobe')
 rsp=tuple(dict.fromkeys(x[0] for x in g.REGS.values())).index('X86_RSP')
 for (_,pc),state in states.items():
  i=allins.get(pc)
  if i is not None and i.mnemonic in {'pop','ret'}:
   p=state.aliases[rsp]
   if type(p) is int:reads.add(p)
   elif p is not False:unknown.append(pc)
 rec=dict(entry=r[3],app=r[1],states=len(states),written=sorted(x for x in writes if x is not None),unknown_write=None in writes,aligned_unread_written=sorted(x for x in writes if x is not None and x%8==0 and x not in reads),read=sorted(reads),unknown_read_sites=sorted(set(hex(x) if x is not None else '?' for x in unknown)),unread_written=sorted(x for x in writes if x is not None and x not in reads),proof_sha256=hashlib.sha256((proof/'trusted_x86.proof.o').read_bytes()).hexdigest())
 records.append(rec);print({k:v for k,v in rec.items() if k not in {'written','read'}},flush=True)
 out.write_text(json.dumps(dict(parent=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),records=records),indent=2)+'\n')
