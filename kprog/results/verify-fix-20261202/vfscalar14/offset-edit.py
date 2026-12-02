from pathlib import Path
import subprocess
for name in ('header','abi'):
    subprocess.run(['patch','--batch','--forward','-p1','-i',
                    'kprog/results/verify-fix-20261202/vfsleep/narrow-ghost-'+name+'.patch'],check=True)
p=Path('kprog/x86/x86_sim_local_bpf.h');s=p.read_text()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a),n)
    s=s.replace(a,b)
def region(start,end,fn):
    global s
    i=s.index(start);j=s.index(end,i+len(start));s=s[:i]+fn(s[i:j])+s[j:]
def macro(lines):return ''.join(x+' '+chr(92)+'\n' for x in lines)
# A STACK cell contains an entry-relative scalar offset. The pointer API
# materializes its address only for an actual memory or helper consumer.
rep('#define X86_SIM_L_READ_REG_PTR(REG)                                         '+chr(92)+'\n\tX86_SIM_L_REG_VALUE(REG)',macro([
'#define X86_SIM_L_READ_REG_PTR(REG)',
'    ({ void *__x86_materialized=X86_SIM_L_REG_VALUE(REG);',
'       if ((REG)!=X86_RSP && X86_SIM_L_REG_TAG(REG)==X86_SIM_TAG_STACK) {',
'           __s64 __x86_offset=(__s64)(long)__x86_materialized;',
'           X86_SIM_L_BARRIER_VAR(__x86_offset);',
'           __x86_materialized=X86_SIM_L_STACK_PTR(__x86_offset);',
'       } __x86_materialized; })']).rstrip(' '+chr(92)+'\n'))
rep('void *__x86_rd_ptr = X86_SIM_L_READ_REG_PTR(__x86_rd_reg);','void *__x86_rd_ptr = X86_SIM_L_REG_VALUE(__x86_rd_reg);')
rep('X86_SIM_L_STACK_NUMERIC_BITS_INTO(__x86_rd_value, __x86_rd_ptr);','__x86_rd_value += __x86_native_stack_base;')
rep('X86_SIM_L_STACK_NUMERIC_BITS_INTO(__x86_wr_stack_bits, __x86_wr_cell.ptr);','__x86_wr_stack_bits=(__u64)(long)__x86_wr_cell.ptr+__x86_native_stack_base;',2)
# Saved full-width values share the register representation, including RSP.
rep('(SRC)==X86_RSP ? X86_SIM_L_STACK_PTR((__s64)(long)X86_SIM_L_READ_REG_PTR(SRC)) : X86_SIM_L_READ_REG_PTR(SRC)','X86_SIM_L_REG_VALUE(SRC)',2)
region('#define X86_SIM_L_EXEC_CMOV_STEP(', '#define X86_SIM_L_EXEC_CMOV(', lambda x:x.replace('(SRC) == X86_RSP ? X86_SIM_L_STACK_PTR((__s64)(long)X86_SIM_L_READ_REG_PTR(SRC)) : X86_SIM_L_READ_REG_PTR(SRC)','X86_SIM_L_REG_VALUE(SRC)'))
region('#define X86_SIM_L_WRITE_MOV_REG_PTR(', '#define X86_SIM_L_EXEC_MOV_REG(', lambda x:x.replace('X86_SIM_L_STACK_ALIAS_OFFSET_INTO(__x86_mov_stack_offset, VALUE);','__x86_mov_stack_offset=(__s64)(long)(VALUE);').replace('X86_SIM_L_STACK_PTR(                       '+chr(92)+'\n\t\t\t\t\t(__s64)(long)X86_SIM_L_READ_REG_PTR(SRC))','X86_SIM_L_REG_VALUE(SRC)').replace('X86_SIM_L_READ_REG_PTR(SRC), __x86_mov_source_tag','X86_SIM_L_REG_VALUE(SRC), __x86_mov_source_tag'))
# Address arithmetic on an offset remains scalar arithmetic. Pointer cells
# with the other tags keep their existing pointer arithmetic.
region('#define X86_SIM_L_EXEC_LEA(', '/* Classic ROR', lambda x:x.replace('X86_SIM_L_READ_REG_PTR(SRC)','X86_SIM_L_REG_VALUE(SRC)').replace('X86_SIM_L_STACK_PTR(__x86_l_stack_off)','(void *)(long)__x86_l_stack_off').replace('X86_SIM_L_READ_REG_PTR(X86_MEM_AUX_INDEX(AUX))','X86_SIM_L_REG_VALUE(X86_MEM_AUX_INDEX(AUX))'))
region('#define X86_SIM_L_EXEC_ALU_IMM(', '#define X86_SIM_L_EXEC_ALU_MEM(',lambda x:x.replace('X86_SIM_L_READ_REG_PTR(DST)','X86_SIM_L_REG_VALUE(DST)').replace('X86_SIM_L_READ_REG_PTR(SRC)','X86_SIM_L_REG_VALUE(SRC)'))
# Common address metadata takes the scalar offset of the base rather than
# recovering it by subtracting two verifier-typed map pointers.
start=s.index('#define X86_SIM_L_STORE_ADDR_TAGGED(');end=s.index('\n\n',start)
body=s[start:end]
body=body.replace('#define X86_SIM_L_STORE_ADDR_TAGGED(ADDR, WIDTH, VALUE, TAG)','#define X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(ADDR, WIDTH, VALUE, TAG, OFFSET)')
body=body.replace('(__u64)(long)__x86_st_addr-(__u64)(long)&__x86_stack_mem.b[0]','X86_SIM_L_STACK_INDEX(OFFSET)')
body=body.replace('X86_SIM_L_STACK_ALIAS_OFFSET_INTO(__x86_st_off, __x86_st_addr);','__x86_st_off=(OFFSET);')
s=s[:start]+body+'\n'+macro([
'#define X86_SIM_L_STORE_ADDR_TAGGED(ADDR, WIDTH, VALUE, TAG)',
'    X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(ADDR,WIDTH,VALUE,TAG,X86_SIM_L_STACK_ALIAS_OFFSET(ADDR))']).rstrip(' '+chr(92)+'\n')+s[end:]
region('#define X86_SIM_L_EXEC_STORE(', '#define X86_SIM_L_EXEC_MOVBE_LOAD(', lambda x:x.replace('X86_SIM_L_STORE_ADDR_TAGGED(__x86_l_addr,','X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(__x86_l_addr,').replace('__x86_l_width,__x86_l_value,X86_SIM_L_REG_TAG(DST));','__x86_l_width,__x86_l_value,X86_SIM_L_REG_TAG(DST), (__s64)(long)X86_SIM_L_REG_VALUE(DST)+__x86_l_meta_disp);').replace('(__u64)(long)__x86_l_addr-(__u64)(long)&__x86_stack_mem.b[0]','X86_SIM_L_STACK_INDEX((__s64)(long)X86_SIM_L_REG_VALUE(DST)+__x86_l_meta_disp)'))
region('#define X86_SIM_L_EXEC_MOV_LOAD(', '#if defined(__COMPCERT__)\n#define X86_SIM_L_STORE_SELECTORS',lambda x:x.replace('(__u64)(long)__x86_l_addr-(__u64)(long)&__x86_stack_mem.b[0]','X86_SIM_L_STACK_INDEX((__s64)(long)X86_SIM_L_REG_VALUE(SRC)+__x86_l_meta_disp)'))
p.write_text(s)
