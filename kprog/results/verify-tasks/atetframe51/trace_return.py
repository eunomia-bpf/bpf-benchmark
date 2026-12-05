from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,gzip,hashlib,json,re,struct,subprocess,sys,types
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe51');OUT=Path('/workspaces/kprog-raw/atetframe51')
sys.path.insert(0,str(W/'kprog'));sys.path.insert(0,str(W/'kprog/arm64'))
for number,request,offset,commit,expected in [('45','JJoagQ',2976,'04a9690c12',2752),('48','BZEDvA',2880,'26cf83dd07',3205)]:
 raw=Path('/workspaces/kprog-raw/atetframe'+number);load=json.loads((raw/'load-results.json').read_text())[0]
 lines=gzip.decompress(Path(load['log']).read_bytes()).decode().splitlines()
 events=json.loads((OUT/('atetframe'+number+'-tag-word-writes.json')).read_text())
 loss=next(e for i,e in enumerate(events) if i and events[i-1]['tag']==10 and e['tag']==0)
 target=int(loss['instructions'][-1].split(':')[0]);ix=next(i for i,l in enumerate(lines) if l.startswith(str(target)+':'))
 stores=[(i,l) for i,l in enumerate(lines[:ix]) if re.search(r'\*\(u32 \*\)\(r\d+ \+'+str(offset)+r'\) = r\d+',l) and 'map=.bss.kprog_stac' in l]
 previous=stores[-1][1];loads=[l for l in lines[:ix] if re.search(r'r\d+ = \*\(u32 \*\)\(r\d+ \+'+str(offset)+r'\)',l)]
 report=json.loads((raw/'lifetimes-ext.json').read_text())[0];selected=[r for r in report['rows'] if r['scalar'] and not r.get('context_tag')];component=selected[offset//8]
 # Use the retained candidate's Python source in memory; no source checkout is made.
 source=subprocess.check_output(['git','-C',str(W),'show',commit+':kprog/verifier_shaping.py'],stdin=subprocess.DEVNULL).decode()
 module=types.ModuleType('verifier_shaping');module.__file__=str(W/'kprog/verifier_shaping.py');sys.modules['verifier_shaping']=module;exec(compile(source,module.__file__,'exec'),module.__dict__)
 sys.modules.pop('trusted_specializer',None)
 import trusted_specializer as s
 g=s.gen;row=(raw/'requests.tsv').read_text().strip().split('\t');output=raw/'ext/gen'/(row[0]+'-'+row[2]);meta=json.loads(Path(row[5]).read_text())
 functions,rodata=g.parse_native_linked_program(g.Bench('trusted_arm64',row[3],'raw'),output)
 functions=s.arm64_section_map_relocations(functions,Path(row[4]),meta['maps'],isa=g)
 rendered=g.render_program('trusted_arm64',row[3],functions,s.context_kind(meta['prog_type']),rodata16=rodata,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']])
 rendered=s.arm64_masked_ranges(rendered,functions,isa=g);rl=rendered.splitlines()
 obj=Path(load['B'])
 with obj.open('rb') as f:
  elf=ELFFile(f);b=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def string(n):return strings[n:strings.index(b'\0',n)].decode(errors='replace')
  ext=elf.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',ext);base=eh[3];lo,ll=eh[6:8];data=ext[base+lo:base+lo+ll];size=struct.unpack_from('<I',data)[0];pos=4;btf=[]
  while pos<len(data):
   section,num=struct.unpack_from('<II',data,pos);pos+=8
   for _ in range(num):
    insn,fn,ln,lc=struct.unpack_from('<IIII',data,pos);pos+=size
    if string(section)=='kprobe/trusted':btf.append(dict(B=insn//8,line=lc>>10,column=lc&1023))
 def mapping(insn):
  entry=btf[bisect.bisect_right([x['B'] for x in btf],insn)-1];n=entry['line'];labels=[l.strip() for l in rl[:n] if re.match(r'\s*/\* 0x[0-9a-f]+:',l)]
  return dict(**entry,statement=rl[n-1].strip(),native_label=labels[-1] if labels else '')
 loss_mapping=mapping(target)
 refusal=next(l for l in lines if re.match(r'^\d+: .*call unknown#-1',l));refusal_b=int(refusal.split(':')[0]);refusal_mapping=mapping(refusal_b)
 assert refusal_mapping['line']==expected and 'RET_TO' in refusal_mapping['statement'],refusal_mapping
 assert 'BPF_CALL_bpf_tail_call' in loss_mapping['statement'],loss_mapping
 body=(Path('/var/tmp/kprog-tmp/atetframe'+number)/(request+'.separate-ext.mir')).read_text().split('body:             |',1)[1].splitlines()
 slot=component['storage'];accesses=[i for i,l in enumerate(body) if re.search(r'%stack\.'+str(slot)+r'(?!\d)',l)]
 mir_reads=[dict(line=i,instructions=body[max(0,i-1):i+4]) for i in accesses if '= LDW32 ' in body[i]]
 data=dict(request='post-'+request,source_commit=load['source_commit'],verify_commit=load['verify_commit'],B=str(obj),B_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),retained_verdict='refused',log=load['log'],new_generations=0,new_loads=0,return_tag=10,tag_word_frame_offset=-160,tag_bits=[40,43],first_tag_loss=target,tag_loss_source=loss_mapping,predicate_map_offset=offset,last_predicate_store=previous,predicate_reload=loads[-1],tag_clear_trace=lines[ix-10:ix+1],predicate_component=component,predicate_mir_reads=mir_reads,return_dispatch=refusal_mapping,first_refusal=refusal_b,render_sha256=hashlib.sha256(rendered.encode()).hexdigest(),cause='The mapped release predicate reload has the full u32 interval; its nonzero branch clears saved-return tag bits before X30 restore. The preceding retained trace stores zero to that mapped predicate. The current physical spill dependency analysis tracks data dependencies and selected tests, but has no control-dependency edge from this predicate to the tag-word store.')
 (OUT/(request+'.return-cause.json')).write_text(json.dumps(data,indent=2)+'\n')
 print('post-'+request,'tag-clear B'+str(target),'predicate +'+str(offset),'return B'+str(refusal_b),'source',loss_mapping['native_label'])
