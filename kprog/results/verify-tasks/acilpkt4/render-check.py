from pathlib import Path
import sys,json
root=Path('/var/tmp/kprog-worktrees/kprog-acilpkt4')
sys.path[:0]=[str(root/'kprog'),str(root/'kprog/arm64')]
import trusted_specializer as s
m=s.gen
raw=Path('/workspaces/kprog-raw/acilpkt4')
for row in [l.split('\t') for l in (raw/'requests.tsv').read_text().splitlines()]:
 g=raw/'gen'/(row[0]+'-'+row[2]);md=json.loads(Path(row[5]).read_text())
 fs,rodata=m.parse_native_linked_program(m.Bench('trusted_arm64',row[3],'raw'),g)
 text=m.render_program('trusted_arm64',row[3],fs,s.context_kind(md['prog_type']),rodata16=rodata,linked_exit=True,program_section=md.get('section','classifier'),trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset')) for x in md['maps']])
 (raw/(row[2]+'.render.c')).write_text(text)
 insns=fs[row[3]]
 incoming={}
 for i in insns:
  if i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.'):
   if not i.reloc_symbol:incoming.setdefault(m.branch_target(i.operands[-1]),set()).add(i.addr)
 guards=m.skb_headlen_guards(insns,incoming,m.indirect_targets(insns))
 for guard in guards:
  segment=text.split(m.label(guard[0])+':\n')[1].split('\n'+m.label(guard[0]+4)+':')[0]
  assert 'Existing native headlen guard' in segment,(row[2],guard[0])
  assert 'ARM64_SIM_A64_CMP_BRANCH' not in segment
 print(row[2], 'recognized guard branches rendered:',[hex(g[0]) for g in guards])
