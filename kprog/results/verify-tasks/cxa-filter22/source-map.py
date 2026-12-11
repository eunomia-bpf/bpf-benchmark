import csv,gzip,importlib.util,json,pathlib,re,shutil,sys
work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-event18');sys.path[:0]=[str(work/'kprog'),str(work/'kprog/arm64/micro-prog')]
spec=importlib.util.spec_from_file_location('arm64_retained_source_map',work/'kprog/arm64/trusted_specializer.py');module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
raw=pathlib.Path('/workspaces/kprog-raw/cxa-filter22');key='arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2';row=next(r for r in csv.reader(open('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv'),delimiter='\t')if r[0]+'-'+r[2]==key);directory=pathlib.Path('/workspaces/kprog-raw/cxa-loop14/stride/gen')/key;metadata=json.loads(pathlib.Path(row[5]).read_text());functions,rodata=module.gen.parse_native_linked_program(module.gen.Bench('trusted_arm64',row[3],'raw'),directory);functions=module.arm64_section_map_relocations(functions,pathlib.Path(row[4]),metadata['maps'],isa=module.gen)
text=module.gen.render_program('trusted_arm64',row[3],functions,module.context_kind(metadata['prog_type']),rodata16=rodata,linked_exit=True,program_section=re.search(r'^Disassembly of section (.+):$', (raw/'b-disassembly.log').read_text(), re.M)[1],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size'])for m in metadata['maps']]);text=module.arm64_masked_ranges(text,functions,isa=module.gen);source=pathlib.Path('/var/tmp/kprog-tmp/cxa-filter22/retained.bpf.c');source.write_text(text);lines=text.splitlines();locations=[]
for number in [6533,8060]:
 label=None
 for line in lines[:number]:
  if re.fullmatch(r'arm64_l_[0-9a-f]+:',line):label=line[:-1]
 locations.append(dict(line=number,native_label=label,source_lines=lines[max(0,number-2):number+2]))
with source.open('rb')as src,gzip.open(raw/'retained-source.c.gz','xb',compresslevel=3)as dst:shutil.copyfileobj(src,dst)
source.unlink();source.parent.rmdir();(raw/'source-map.json').write_text(json.dumps(dict(source_commit='83380f40242880294b8549603012a6ba51d83bb4',retained_B_commit='e4c7e798775616d9c0f7219ffb7ef91da899ecec',request=key,locations=locations,scope='source-only reconstruction; no bytecode generation or checker load'),indent=2)+'\n');print(json.dumps(locations),flush=True)
