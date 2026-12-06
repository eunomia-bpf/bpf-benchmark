from pathlib import Path
import re,json,collections
R=Path('/workspaces/kprog-raw/aframe151');text=Path('/var/tmp/kprog-tmp/aframe151/post-TNNfTY.c').read_text()
native=json.loads((R/'native-insns.json').read_text());ins={int(k,16):v['raw'] for k,v in native.items()}
# Each native instruction is one 4-byte instruction. Branch targets are parsed
# from the disassembler's explicit hexadecimal operand, never from a comment.
pred=collections.defaultdict(set)
for pc,raw in ins.items():
 op,_,args=raw.partition(' '); dest=[]
 if op=='b' or op.startswith('b.') or op in {'cbz','cbnz','tbz','tbnz'}:
  target=args.split(',')[-1].strip().split()[0]
  if re.fullmatch('[0-9a-f]+',target):dest.append(int(target,16))
 if op not in {'b','ret','br'}:dest.append(pc+4)
 for d in dest:
  if d in ins:pred[d].add(pc)
seen=set();todo=list(pred[0x33d8]);defs=[]
while todo:
 pc=todo.pop()
 if pc in seen:continue
 seen.add(pc);raw=ins[pc];op,_,args=raw.partition(' ')
 writes=op in {'bl','blr'} or (op not in {'str','strb','strh','stp','cmp','cmn','tst','cbz','cbnz','tbz','tbnz','b','ret','br'} and not op.startswith('b.') and re.match(r'[xw]0(?:,|$)',args))
 if writes:defs.append({'P':hex(pc),'instruction':raw});continue
 todo.extend(pred[pc])
report={'target':'0x33d8','register':'x0','visited_native_instructions':len(seen),'reaching_definitions':sorted(defs,key=lambda x:int(x['P'],16)), 'definition_rule':'native direct CFG; calls define x0; stores and branches do not define x0'}
(R/'x0-reaching-definitions.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
seen=set();todo=[(pc,'x0') for pc in pred[0x33d8]];origins=[];moves=[]
while todo:
 pc,reg=todo.pop()
 if (pc,reg) in seen:continue
 seen.add((pc,reg));n=native[hex(pc)];op=n['mnemonic'];args=n['operands'];raw=n['raw']
 dests=[]
 if op in {'bl','blr'}:
  if int(reg[1:])<=18:
   origins.append({'P':hex(pc),'register':reg,'instruction':raw,'reloc_symbol':n['reloc_symbol']});continue
 elif op not in {'str','strb','strh','stp','cmp','cmn','tst','cbz','cbnz','tbz','tbnz','b','ret','br'} and not op.startswith('b.'):
  dests=args[:2] if op=='ldp' else args[:1]
 if any(d in {reg,'w'+reg[1:]} for d in dests):
  if op=='mov' and args[0]==reg and re.fullmatch('x[0-9]+',args[1]):
   moves.append({'P':hex(pc),'instruction':raw});reg=args[1]
  else:
   origins.append({'P':hex(pc),'register':reg,'instruction':raw});continue
 todo.extend((p,reg) for p in pred[pc])
report.update(transitive_origins=list({(x['P'],x['register']):x for x in origins}.values()),copy_chain=list({x['P']:x for x in moves}.values()),transitive_visited_states=len(seen))
(R/'x0-reaching-definitions.json').write_text(json.dumps(report,indent=2)+'\n')
print('transitive',json.dumps({k:report[k] for k in ['transitive_origins','copy_chain','transitive_visited_states']}))
