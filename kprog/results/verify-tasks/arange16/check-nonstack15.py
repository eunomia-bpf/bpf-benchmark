from pathlib import Path
r=Path('/workspaces/kprog-raw/arange14');s=(r/'check-fill.py').read_text().replace("s.index('#define ARM64_SIM_L_GROUPED_MEMSET()')","s.index('#define ARM64_SIM_L_NONSTACK_GROUPED_MEMSET()')").replace('ARM64_SIM_L_GROUPED_MEMSET();','ARM64_SIM_L_NONSTACK_GROUPED_MEMSET();').replace('transfer!=1','transfer!=0').replace('check-fill.c','check-nonstack15.c').replace("#define ARM64_SIM_L_HELPER_CLOBBERS()",r'''#define ARM64_SIM_L_STORE_ADDR(p,w,v) do { uint64_t value=(v); size_t pos=(unsigned char *)(p)-(actual+offset); if(pos>length || (w)>length-pos) abort(); memcpy((p), &value, (w)); } while(0)
#define ARM64_SIM_L_HELPER_CLOBBERS()''')
exec(compile(s,'check-nonstack15','exec'))
