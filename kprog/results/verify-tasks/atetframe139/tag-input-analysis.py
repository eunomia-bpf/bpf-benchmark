import sys,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe139');R=Path('/workspaces/kprog-raw/atetframe139');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/arm64')]
import trusted_specializer as spec
import verifier_shaping as v
from trusted_service import normalize
row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');meta=normalize(json.loads(Path(row[5]).read_text()));isa=spec.gen;G=Path('/workspaces/kprog-raw/atetframe133/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA');fns,rodata=isa.parse_native_linked_program(isa.Bench('trusted_arm64',row[3],'raw'),G);fns=v.arm64_section_map_relocations(fns,Path(row[4]),meta['maps'],isa=isa);target=spec.configured_target();out=[]

from collections import Counter
old=v.Arm64RangeProvenance.append_pointer_tags
counts=Counter();examples=[]
def inspect_tags(self,lines,insn):
 before=len(lines);old(self,lines,insn)
 emitted=lines[before:]
 pure={'mov','add','sub','adds','subs','and','orr','eor','bic','orn','ands','bics','adr','adrp','ldr','ldur','ldrb','ldurb','ldrh','ldurh','ldrsb','ldrsh','ldrsw','ldp','csel','cset','csetm','lsl','lsr','asr','ror','mul','madd','msub','ubfx','sbfx','ubfiz','sxtb','sxth','sxtw','mvn','neg','rev','rev16'}
 if insn.mnemonic not in pure or not insn.operands:return
 destinations=insn.operands[:2] if insn.mnemonic=='ldp' else insn.operands[:1]
 sources=set()
 for k,operand in enumerate(insn.operands[len(destinations):],len(destinations)):
  if operand.startswith('['):
   mem=isa.parse_mem(insn.operands,k);sources.update((mem.base,mem.index))
  else:
   try:sources.add(isa.reg_const(operand))
   except ValueError:pass
 for operand in destinations:
  reg=isa.reg_const(operand)
  selected=[line for line in emitted if ('KPROG_ARM64_GPR_CELL('+reg+')') in line]
  if reg not in sources and selected:
   counts[insn.mnemonic]+=len(selected)
   if len(examples)<20:examples.append(dict(P=hex(insn.addr),op=insn.mnemonic,register=reg,proof=self.intervals.get(insn.addr,{}).get(reg),emitted=selected))
v.Arm64RangeProvenance.append_pointer_tags=inspect_tags
isa.render_program('trusted_arm64',row[3],fns,spec.context_kind(meta['prog_type']),rodata16=rodata,linked_exit=True,program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size'],allocator_target=target) for m in meta['maps']])
(R/'destination-input-facts.json').write_text(json.dumps(dict(total=sum(counts.values()),by_opcode=dict(counts),examples=examples),indent=2)+'\n')
print('overwritten destination tag proofs',sum(counts.values()),dict(counts))
