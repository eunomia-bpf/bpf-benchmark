import sys,json
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-aframe296');sys.path.insert(0,str(W/'kprog/arm64'));import trusted_specializer as t
from trusted_service import normalize
row=Path('/workspaces/kprog-raw/aframe294/requests.tsv').read_text().split('\t');meta=normalize(json.loads(Path(row[5]).read_text()));r=Path('/workspaces/kprog-raw/aframe294/generated')/(row[0]+'-'+row[2]);functions,rodata=t.gen.parse_native_linked_program(t.gen.Bench('trusted_arm64',row[3],'raw'),r);functions=t.arm64_section_map_relocations(functions,Path(row[4]),meta['maps'],isa=t.gen);s=t.gen.render_program('trusted_arm64',row[3],functions,t.context_kind(meta['prog_type']),rodata16=rodata,linked_exit=True,program_section=meta['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in meta['maps']]);s=t.arm64_masked_ranges(s,functions,isa=t.gen);Path('/var/tmp/kprog-tmp/aframe296/candidate.bpf.c').write_text(s)
def body(text):
 start=text.index('arm64_l_8c:');end=text.index('arm64_l_90:',start);return text[start:end]
before=body(Path('/var/tmp/kprog-tmp/aframe296/retained.bpf.c').read_text());after=body(s)
assert '#define ARM64_SIM_L_KNOWN_NONSTACK_BASE ARM64_X8' in after,after
store='ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_STORE, ARM64_X8, ARM64_XZR, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, ARM64_MEM_PRE), 8ULL);'
assert store in before and store in after
report=dict(request=row[0]+'-'+row[2],source_commit='2f5cb4d2f981fafbb2f731b7e842db5296b1622d',B_instruction=1977,P_offset='0x8c',P_instruction='str xzr, [x8, #8]!',generated_source_line=903,processed=1029,verdict='refused',reason='R3 bitwise operator &= on pointer prohibited',before=before,after=after,native_store_preserved=True)
Path('/workspaces/kprog-raw/aframe296/instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n');print('P+0x8c retains original preindexed store; existing nonstack fact now selects ordinary memory route')
