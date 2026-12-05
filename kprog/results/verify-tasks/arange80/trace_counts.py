from pathlib import Path
import json,re
R=Path('/workspaces/kprog-raw/arange79')
j=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/arange78/instruction-evidence.json').read_text())
evidence={'candidate':'7178e00202','retained_candidate':'d0692fb24cca411aa3175d57e30f6dffc46167c6','retained_B':'/workspaces/kprog-raw/arange76/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o','native_definitions':{'w21':'P0xae4 ldr w21,[sp,#196]','w24':'P0xaf4 ldr w24,[sp,#168]','w9':'P0xaf8 subs w9,w21,w24; P0xb00/P0xb04 select min(w24,w21)','x10':'P0xb98 w10=w9&0xf8; P0xbf0 ORR 4; P0xc00 ADD 2'},'B_definitions':{'R0':'w21, reloaded at B193971 from fp-384; its value was stored at B192656','R3_at_B194023':'w24, reloaded from fp-432; B192657 saved zero-extended B192628 count','fp-432':'w24 retained across the copy tail','R4':'native tail x10 offset, reloaded at B193976 from fp-328'},'post_copy':'P0xbc0 cmp w24,w21; P0xbc4 str x25,[sp,#160]; P0xbc8 b.ls 0xc44; byte exit P0xc10/P0xc14/P0xc18 has equivalent effects','observations':[],'transformation':'Capture CMP operands through the full STR effect and outgoing label specialization. Existing one-local-count byte tail remains in place. Both branch outcomes execute the original store exactly once after setting NZCV.'}
for b in [193985,193988,194026,194028]:
 h=next(h for h in j['hotspots'] if h['B']==b)
 evidence['observations'].append({'B':b,'visits':h['visits'],'families':{k:h.get('selected_normalized_values',{}).get(k,[]) for k in ['R0','R3','R4','fp-432']}})
(R/'count-provenance.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps({k:evidence[k] for k in ['native_definitions','B_definitions']}))
print('R4 families',evidence['observations'][0]['families']['R4'])
