import json,importlib.util,re,struct,bisect,hashlib,subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
W=Path('/var/tmp/kprog-worktrees/kprog-arange151');R=Path('/workspaces/kprog-raw/arange151');G=Path('/workspaces/kprog-raw/arange150/gen');S=Path('/var/tmp/kprog-tmp/arange151');S.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('ts',W/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
out=[]
for post,n in [('post-fSeJSO',60562)]:
 d=next(p for p in G.iterdir() if p.name.endswith(post));a=json.loads((d/'artifacts.json').read_text());g=json.loads((d/'gen.json').read_text())
 funcs,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),d)
 funcs=ts.arm64_section_map_relocations(funcs,d/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
 text=ts.gen.render_program('trusted_arm64',g['entry'],funcs,a['context_kind'],rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
 text=ts.arm64_masked_ranges(text,funcs,isa=ts.gen);(S/(post+'.c')).write_text(text);src=text.splitlines()
 with (d/'trusted_arm64.bpf.o').open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
  x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;rows={}
  while p<end:
   name,num=struct.unpack_from('<II',x,p);p+=8;v=[]
   for _ in range(num):
    off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;v.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
   rows[st(name)]=v
  main=next(s for s in rows if s!='.text');base=e.get_section_by_name(main).data_size//8;sec='.text' if n>=base else main;idx=n-base if n>=base else n;v=rows[sec];q=bisect.bisect_right([a['B'] for a in v],idx)-1;row=v[q]
  at=row['line'];matches=at<=len(src) and src[at-1]==row['text']
  nearby=v[max(0,q-4):q+5];checks=[dict(B=z['B'],line=z['line'],matches=0<z['line']<=len(src) and src[z['line']-1]==z['text']) for z in nearby if z['file'].endswith('.c') and z['line']]
  label=next((z.strip() for z in reversed(src[:at]) if re.search(r'arm64_l_[0-9a-f]+:',z)),None) if matches else None
  comment=next((z.strip() for z in reversed(src[:at]) if re.search(r'/\* 0x[0-9a-f]+:',z)),None) if matches else None
  instruction=e.get_section_by_name(sec).data()[idx*8:(idx+1)*8].hex()
  record=dict(request=post,B=n,source_commit='ffac362139579251c0146ea2e085df4b82ed36f9',B_sha256=hashlib.sha256((d/'trusted_arm64.bpf.o').read_bytes()).hexdigest(),proof_sha256=hashlib.sha256((d/'trusted_arm64.proof.o').read_bytes()).hexdigest(),source=row,source_line_matches=matches,nearby_line_checks=checks,native_label=label,native_instruction=comment,B_instruction_bytes=instruction)
  out.append(record);print(post,'B'+str(n),'line',at,'matches',matches,'P',label,comment)
(R/'new-instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')

line_map={};label=None;instruction=None
for ln,line in enumerate(src,1):
 if re.search(r'arm64_l_[0-9a-f]+:',line):label=line.strip()
 if re.search(r'/\* 0x[0-9a-f]+:',line):instruction=line.strip()
 line_map[str(ln)]=dict(sha256=hashlib.sha256(line.encode()).hexdigest(),native_instruction=instruction,native_label=label)
(R/'generated-line-map.json').write_text(json.dumps(line_map,separators=(',',':'))+'\n')
print('mapped source lines',len(line_map))
