import sys, json, importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-aframe147')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py')
ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
directory=Path('/workspaces/kprog-raw/aframe145/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY')
a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
import verifier_shaping as vs
original=ts.gen.arm64_counted_region_plan
records=[]
def plan(insns,**kw):
    selected=vs.arm64_copy_tail_entries(insns,**kw)
    items=original(insns,**kw)
    records.append(dict(selected=[hex(insns[n].addr) for n in selected],
        measured=[dict(pc=hex(insns[x if isinstance(x,int) else x[1]].addr),kind='ordinary' if isinstance(x,int) else x[0])
                  for x in items if not isinstance(x,str) and 0x32e0<=insns[x if isinstance(x,int) else x[1]].addr<=0x3330]))
    return items
ts.gen.arm64_counted_region_plan=plan
text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
text=ts.arm64_masked_ranges(text,functions,isa=ts.gen)
p=Path('/var/tmp/kprog-tmp/aframe147');p.mkdir(parents=True,exist_ok=True);(p/'post-TNNfTY.c').write_text(text)
report=dict(plans=records,source_lines=len(text.splitlines()))
Path('/workspaces/kprog-raw/aframe147/trace.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
