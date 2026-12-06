from pathlib import Path
import importlib.util,sys,json,re,struct,bisect,hashlib
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/aframe178');D=Path('/var/tmp/kprog-tmp/aframe178')
spec=importlib.util.spec_from_file_location('trusted_specializer',ROOT/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
out=[]
for task,post,stop in [('aframe165','post-HZ4h1r',11999),('aframe168','post-zI4Shd',38282)]:
 G=next((Path('/workspaces/kprog-raw')/task/'gen').glob('*'+post));a=json.loads((G/'artifacts.json').read_text());g=json.loads((G/'gen.json').read_text());req=next(l.split('\t') for l in (Path('/workspaces/kprog-raw')/task/'requests.tsv').read_text().splitlines() if post in l);meta=json.loads(Path(req[5]).read_text())
 functions,ro=m.gen.parse_native_linked_program(m.gen.Bench('trusted_arm64',g['entry'],'raw'),G)
 functions=m.arm64_section_map_relocations(functions,Path(req[4]),meta['maps'],isa=m.gen)
 text=m.gen.render_program('trusted_arm64',g['entry'],functions,m.context_kind(meta['prog_type']),rodata16=ro,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset'),map_type=x['map_type'],value_size=x['value_size']) for x in meta['maps']])
 text=m.arm64_masked_ranges(text,functions,isa=m.gen);(D/(post+'.c')).write_text(text);lines=text.splitlines()
 with (G/'trusted_arm64.bpf.o').open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]];st=lambda i:ss[i:ss.index(b'\0',i)].decode(errors='replace')
  x=e.get_section_by_name('.BTF.ext').data();hh=struct.unpack_from('<HBBIIIIIII',x);o=hh[3]+hh[6];end=o+hh[7];sz=struct.unpack_from('<I',x,o)[0];o+=4;secs={}
  while o<end:
   name,num=struct.unpack_from('<II',x,o);o+=8;rows=[]
   for _ in range(num):
    off,fi,li,col=struct.unpack_from('<IIII',x,o);o+=sz;rows.append(dict(B=off//8,file=st(fi),text=st(li),line=col>>10))
   secs[st(name)]=rows
  main=next(s for s in secs if s!='.text');base=e.get_section_by_name(main).data_size//8
  ns=[stop]
  hp=R/post/'histogram.json'
  if hp.exists():ns+= [t['B'] for t in json.loads(hp.read_text())['top'][:12]]
  cp=R/post/'entry-classes.json'
  if cp.exists():ns += [v['B'] for v in json.loads(cp.read_text())['entries'][:6]]
  maps=[]
  for n in dict.fromkeys(ns):
   sec='.text' if n>=base else main;i=n-base if n>=base else n;rows=secs[sec];at=bisect.bisect_right([r['B'] for r in rows],i)-1;r=dict(rows[at]);r.update(B=n,section=sec)
   idx=r['line']-1;r['line_matches']=idx<len(lines) and lines[idx].strip()==r['text'].strip()
   if r['line_matches']:r['P']=next((v.strip() for v in reversed(lines[max(0,idx-200):idx+1]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
   maps.append(r)
  checked=[r for rows in secs.values() for r in rows if r['file'].endswith('trusted_arm64.bpf.c')]
  matching=sum(r['line']<=len(lines) and lines[r['line']-1].strip()==r['text'].strip() for r in checked)
  record=dict(source_line_records=len(checked),matching_source_line_records=matching,request=G.name,source_commit=g['source_commit'],B=str(G/'trusted_arm64.bpf.o'),B_sha256=hashlib.sha256((G/'trusted_arm64.bpf.o').read_bytes()).hexdigest(),main_size=base,mapping=maps)
  out.append(record)
  print(post,[(r['B'],r['line_matches'],r.get('P')) for r in maps[:3]])
(R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n')
