import collections,json,re,subprocess,resource
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe224'); source='/workspaces/kprog-raw/aframe222/trusted_arm64.bpf.bounds.bc'
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
p=subprocess.Popen(['/usr/lib/llvm-18/bin/llvm-dis',source,'-o','-'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,text=True)
functions={};f=None;block='';last_native=None;selected={};natives={}
for line in p.stdout:
 if line.startswith('define '):
  f=re.search(r'@([^ (]+)',line).group(1);functions[f]=dict(instructions=0,opcodes=collections.Counter(),blocks={},large_block_native={});block='entry'
 elif line.startswith('}'):
  f=None
 elif f:
  label=re.match(r'^([^ ;][^:]*):(?:\s|$)',line)
  if label:
   block=label.group(1)
   if block.startswith('arm64_l_'):last_native=block
   functions[f]['blocks'].setdefault(block,collections.Counter())
  elif line.startswith('  ') and not line.lstrip().startswith((';','!','[',']')):
   stripped=line.strip();op=stripped.split(' = ',1)[-1].split(' ',1)[0]
   if op in {'i32','i64','label','switch','%'} or stripped in {']','}'}:continue
   d=functions[f];d['instructions']+=1;d['opcodes'][op]+=1;d['blocks'].setdefault(block,collections.Counter())[op]+=1
   d['large_block_native'].setdefault(block,last_native)
rc=p.wait()
if rc:raise RuntimeError(rc)
output={}
for name,d in functions.items():
 largest=sorted(d['blocks'].items(),key=lambda x:sum(x[1].values()),reverse=True)[:5]
 output[name]=dict(instructions=d['instructions'],opcodes=d['opcodes'],largest_blocks=[dict(block=b,instructions=sum(c.values()),opcodes=c,last_native_label_in_text=d['large_block_native'].get(b)) for b,c in largest])
(R/'instruction-evidence.json').write_text(json.dumps(dict(input=source,functions=output,note='IR text-order labels identify inspection locations, not control-flow provenance.'),indent=2)+'\n')
print('Functions inspected:',len(output))
for name,d in output.items():print(name,d['instructions'],[(x['block'],x['instructions']) for x in d['largest_blocks'][:2]])
