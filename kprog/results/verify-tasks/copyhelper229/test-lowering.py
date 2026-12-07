from pathlib import Path
import sys,types
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper229');r=Path('/workspaces/kprog-raw/copyhelper229');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g,verifier_shaping as s
ins,*_=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper224/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
c=s.x86_strided_copy_loops(ins,{},isa=g,native_counter=True)[0x1135]
def step(lines,i,indent='\t'):
 code={0x1138:'r[X86_RCX]=ld((void*)(uintptr_t)(r[X86_R15]+r[X86_RCX]));',0x113c:'st((void*)(uintptr_t)(r[X86_RDI]+r[X86_RSI]),r[X86_RCX]);',0x1148:'flags=cmpflags(r[X86_RSI],r[X86_RDX]);'}[i.addr];lines.append(indent+code)
fake=types.SimpleNamespace(**{k:getattr(g,k) for k in ['reg_info','parse_mem_terms','is_mem']},append_step=step)
lines=[];s.append_x86_native_counter_copy(lines,c,isa=fake,source_interval={'root':0x100,'residue_mask':4095})
body='\n'.join(lines).replace('x86_l_114d','done');(r/'emitted-loop.txt').write_text(body+'\n')
old=Path('/workspaces/kprog-raw/copyhelper224/semantic-check.c').read_text();prefix=old[:old.index('static void lowered')]
prefix=prefix.replace('enum {X86_RAX,X86_RCX,X86_RSI,X86_RDX,X86_RDI,X86_R10};','enum {X86_RAX,X86_RCX,X86_RSI,X86_RDX,X86_RDI,X86_R10,X86_R15};').replace('uint32_t a,uint32_t b','uint64_t a,uint64_t b').replace('(a)==X86_RDX?','(a)==X86_R15?')
prefix+='\n#define bpf_for(pos,start,end) for(pos=(start);pos<(end);++pos)\nstatic void lowered(char*src,char*dst,__u64 n,int mode,__u32 rem,__u64*out){__u64 r[7]={0,0,0,n,(uintptr_t)dst,0,(uintptr_t)src},flags=0;void *__x86_pair_copy_base_100=src-rem;__u32 __x86_pair_remaining_100=rem;\n'
ending=r'''
done:out[0]=r[X86_RCX];out[1]=r[X86_RSI];out[2]=flags;}
static void reference(char*src,char*dst,__u64 n,__u64*out){__u64 counter=0,index,value;do{index=counter;value=ld(src+counter);st(dst+index,value);counter=index+8;index+=16;}while(index<=n);out[0]=counter;out[1]=index;out[2]=cmpflags(index,n);}
int main(void){unsigned char a[8400],b[8400];__u64 x[3],y[3];int shifts[]={-16,-8,-1,0,1,8,16,4200};unsigned rems[]={0,1,7,31},cases=0;
for(unsigned n=8;n<=4095;n++)for(unsigned q=0;q<4;q++){unsigned rem=rems[q];if(rem+((n&~7U)-8)>4095)continue;for(unsigned k=0;k<8;k++)for(int mode=0;mode<4;mode++){
for(unsigned j=0;j<sizeof(a);j++)a[j]=b[j]=(j*73+n*31)&255;
char*as=(char*)a+64,*bs=(char*)b+64;reference(as,as+shifts[k],n,x);lowered(bs,bs+shifts[k],n,mode,rem,y);
if(memcmp(a,b,sizeof a)||memcmp(x,y,sizeof x)){printf("mismatch n=%u rem=%u shift=%d mode=%d\n",n,rem,shifts[k],mode);return 1;}cases++;}}
printf("differential cases=%u; ordered memory, final counter/index and defined comparison flags agree\n",cases);return 0;}
'''
(r/'semantic-check.c').write_text(prefix+body+ending)
