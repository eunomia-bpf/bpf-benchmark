import json,re
from pathlib import Path
raw=Path('/workspaces/kprog-raw/xtetlimit147')
native=json.loads(Path('/workspaces/kprog-raw/xtetlimit145/native-decoded.json').read_text())['native']
d={int(i['P'],16):i for i in native};pcs=list(d);fall=dict(zip(pcs,pcs[1:]));reports=[]
for name,start,stops,disabled in [('inline',0x9d1,{0xa40,0xa57,0xa72,0xab1},{(0x9d8,0xb22),(0x9e5,0xb22)}),('callback',0x2b3f,{0x2bb9,0x2c02,0x2c4d},{(0x2b4a,0x2bde),(0x2b57,0x2bde)})]:
 seen=set();pending=[start];edges=[];terminal=[];helpers=[];stores=[]
 while pending:
  pc=pending.pop()
  if pc in seen:continue
  seen.add(pc);i=d[pc];op=i['mnemonic']
  if pc in stops:continue
  if op=='ret':terminal.append(hex(pc));continue
  if op=='call':helpers.append(dict(P=hex(pc),helper=i['reloc_symbol']))
  if i['operands'] and 'PTR [' in i['operands'][0]:stores.append(dict(P=hex(pc),instruction=i['raw']))
  children=[]
  if op.startswith('j'):
   target=int(re.match(r'[0-9a-f]+',i['operands'][0])[0],16)
   children.append(target)
  if op not in ('ret','jmp') and pc in fall:children.append(fall[pc])
  for dst in children:
   if (pc,dst) in disabled:continue
   edges.append([hex(pc),hex(dst)])
   assert dst in d
   pending.append(dst)
 assert not terminal,(name,terminal)
 assert seen & stops == stops
 reports.append(dict(region=name,start_P=hex(start),reached_cursor_stores=sorted(hex(x) for x in seen & stops),source_instructions=len(seen),edges=len(edges),non_store_terminals=terminal,excluded_edges=[[hex(a),hex(b)] for a,b in sorted(disabled)],helper_calls=helpers,memory_stores=stores))
result=dict(regions=reports,meaning='With the two existing bound-failure edges excluded under the incoming paired invariant, every finite path after a count store reaches a matching cursor store before returning.',qualification='This graph check proves neither the initial paired invariant nor nonaliasing of opaque helper writes nor loop termination. It supplies no production bound assumption.',remaining_obligations=['prove initial pair through P0x45b..P0x62b, including helper effects on the map count','prove buffer and callback-context writes cannot alias the paired cells','summarize callback effects at bpf_loop P0xaf0','prove pair relation at final-copy ingress including early exits'])
(raw/'store-paths.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'regions':[{k:v for k,v in x.items() if k in ['region','source_instructions','reached_cursor_stores','non_store_terminals']} for x in reports],'whole_CFG_proof':False}))
