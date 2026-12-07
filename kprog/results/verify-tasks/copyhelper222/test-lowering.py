import sys,types,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper222');r=Path('/workspaces/kprog-raw/copyhelper222')
sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g,verifier_shaping as s
ins,*_=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper221/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
copy=s.x86_strided_copy_loops(ins,{},isa=g,native_counter=True)[0x1135]
lines=[];s.append_x86_native_counter_copy(lines,copy,isa=g,source_interval={'root':0})
(r/'emitted-loop.txt').write_text('\n'.join(lines)+'\n')
def step(lines,i,indent='\t'):
 code={0x1138:'r[X86_RCX]=ld((void*)(uintptr_t)(r[X86_R15]+r[X86_RCX]));',0x113c:'st((void*)(uintptr_t)(r[X86_RDI]+r[X86_RSI]),r[X86_RCX]);',0x1148:'flags=cmpflags(r[X86_RSI],r[X86_RDX]);'}[i.addr]
 lines.append(indent+code)
fake=types.SimpleNamespace(**{k:getattr(g,k) for k in ['reg_info','parse_mem_terms','is_mem']},append_step=step)
lines=[];s.append_x86_native_counter_copy(lines,copy,isa=fake,source_interval={'root':0})
body='\n'.join(lines).replace('x86_l_114d','done')
ending=r'''
done:out[0]=r[X86_RSI];out[1]=r[X86_RCX];out[2]=flags;
}
static void native(char*src,char*dst,__u64 n,__u64*out){__u64 a,c,f;
asm volatile("xor %%ecx,%%ecx;1:mov %%rcx,%%rsi;mov (%3,%%rcx),%%rcx;mov %%rcx,(%%rdi,%%rsi);lea 8(%%rsi),%%rcx;add $16,%%rsi;cmp %%rdx,%%rsi;jbe 1b;pushfq;pop %2":"=&S"(a),"=&c"(c),"=r"(f):"r"(src),"d"(n),"D"(dst):"cc","memory");out[0]=a;out[1]=c;out[2]=f&0x8d5;}
int main(void){unsigned char a[8400],b[8400];__u64 x[3],y[3];int shifts[]={-16,-8,-1,0,1,8,16,4200};unsigned cases=0;
for(unsigned n=8;n<=4095;n++)for(unsigned k=0;k<8;k++)for(int mode=0;mode<2;mode++){
for(unsigned j=0;j<sizeof(a);j++)a[j]=b[j]=(j*73+n*31)&255;
char*as=(char*)a+32,*bs=(char*)b+32;native(as,as+shifts[k],n,x);lowered(bs,bs+shifts[k],n,mode,y);
if(memcmp(a,b,sizeof a)||memcmp(x,y,sizeof x)){printf("mismatch n=%u shift=%d mode=%d\n",n,shifts[k],mode);return 1;}cases++;}
printf("differential cases=%u; memory, final registers and defined arithmetic flags agree\n",cases);return 0;}
'''
(r/'semantic-check.c').write_text((r/'harness-prefix.txt').read_text()+body+ending)
(r/'loop-evidence.json').write_text(json.dumps(dict(loop='0x1135',mask=4095,native_context=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in ins if 0x1120<=i.addr<=0x114d],identity='The existing cursor/count entry proof sets counter=0 and 8<=count<2**23. Every induction value and final value is below 2**23, so u32 equals u64; defined native arithmetic flags are still produced by the decoded final comparison.'),indent=2)+'\n')
print('Prepared native P0x1135 differential harness')
