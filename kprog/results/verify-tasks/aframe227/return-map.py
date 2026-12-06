from pathlib import Path
import bisect,gzip,importlib.util,json,re,struct,sys
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe219');W=Path('/var/tmp/kprog-worktrees/kprog-aframe227')
spec=importlib.util.spec_from_file_location('arm64_candidate',W/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
rows={r.split('\t')[0]+'-'+r.split('\t')[2]:r.split('\t') for r in ((Path('/workspaces/kprog-raw/aframe206')/'requests.tsv').read_text()+(Path('/workspaces/kprog-raw/aframe206')/'table-requests.tsv').read_text()).splitlines()}
out=[]
for key,r in json.loads((R/'candidate-records.json').read_text()).items():
 if r.get('mode')!='one-changed-B-load' or r['status']!='refused':continue
 d=Path(r['B']).parent;g=json.loads((d/'gen.json').read_text());md=json.loads(Path(rows[key][5]).read_text())
 log=gzip.open(r['log'],'rt').read().splitlines();vi=next((i for i,l in enumerate(log) if any(t in l for t in ('outside of the allowed memory range','invalid access','invalid indirect','unbounded','math between','type=','R1 type','R2 type'))),None)
 stop=int(next(re.match(r'\s*(\d+):',l).group(1) for l in reversed(log[:vi]) if re.match(r'\s*\d+:',l))) if vi else None
 if stop is None:
  last=[(i,l) for i,l in enumerate(log) if re.match(r'\s*\d+:',l)];vi=last[-1][0]+1;stop=int(re.match(r'\s*(\d+):',last[-1][1]).group(1))
 stop=1945
 with open(r['B'],'rb') as s:
  e=ELFFile(s);main=next(s.name for s in e.iter_sections() if s['sh_flags']&4 and s.name!='.text');md['section']=main
  btf=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
  def string(a):return strings[a:strings.index(b'\0',a)].decode(errors='replace')
  ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',ext);at,end=h[3]+h[6],h[3]+h[6]+h[7];size=struct.unpack_from('<I',ext,at)[0];at+=4;sections={}
  while at<end:
   name,count=struct.unpack_from('<II',ext,at);at+=8;lines=[]
   for _ in range(count):
    off,file,src,col=struct.unpack_from('<IIII',ext,at);at+=size;lines.append(dict(offset=off//8,file=string(file),text=string(src),line=col>>10))
   sections[string(name)]=lines
  base=e.get_section_by_name(main).data_size//8;section='.text' if stop>=base else main;offset=stop-base if section=='.text' else stop
  lines=sections[section];pos=bisect.bisect_right([x['offset'] for x in lines],offset)-1;anchor=lines[pos]
 functions,rodata=m.gen.parse_native_linked_program(m.gen.Bench('trusted_arm64',g['entry'],'raw'),d)
 functions=m.arm64_section_map_relocations(functions,Path(rows[key][4]),md['maps'],isa=m.gen)
 text=m.gen.render_program('trusted_arm64',g['entry'],functions,m.context_kind(md['prog_type']),rodata16=rodata,linked_exit=True,program_section=main,trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in md['maps']])
 text=m.arm64_masked_ranges(text,functions,isa=m.gen).splitlines();(Path('/workspaces/kprog-raw/aframe227')/'rendered-source.txt').write_text('\n'.join(text)+'\n');line=anchor['line']-1;anchor['matches']=text[line].strip()==anchor['text'].strip();anchor['P']=next((s.strip() for s in reversed(text[:line+1]) if re.search(r'/\* 0x[0-9a-f]+:',s)),None)
 out.append(dict(request=key,B=r['B'],source_commit=r['source_commit'],log=r['log'],B_instruction=stop,anchor=anchor,instruction_context=log[vi-8:vi+1]))
(Path('/workspaces/kprog-raw/aframe227')/'return-restore-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
for r in out:print(r['request'].split('-post-')[-1], 'B'+str(r['B_instruction']),r['anchor']['P'],'anchor matches',r['anchor']['matches'])
