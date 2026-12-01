"""Compare executable sections and functions of two native object sets (05-29 build vs current stage)."""
import sys,hashlib,os,collections
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
def load(path):
    f=open(path,'rb');e=ELFFile(f);secs={}
    syms=e.get_section_by_name('.symtab')
    funcs=collections.defaultdict(list)
    if syms:
        for s in syms.iter_symbols():
            if s['st_info']['type']=='STT_FUNC' and s['st_size']>0:
                funcs[s['st_shndx']].append((s['st_value'],s['st_size'],s.name))
    relocs=collections.defaultdict(list)
    for sec in e.iter_sections():
        if isinstance(sec,RelocationSection):
            tgt=sec['sh_info']; symt=e.get_section(sec['sh_link'])
            for r in sec.iter_relocations():
                sym=symt.get_symbol(r['r_info_sym']).name if r['r_info_sym'] else ''
                relocs[tgt].append((r['r_offset'],r['r_info_type'],sym,r['r_addend']))
    for i,sec in enumerate(e.iter_sections()):
        if sec['sh_flags']&4 and sec['sh_size']>0:
            data=sec.data()
            secs[sec.name]=dict(idx=i,data=data,funcs=sorted(funcs.get(i,[])),relocs=sorted(relocs.get(i,[])))
    return secs
def fhash(sec,off,size):
    d=sec['data'][off:off+size]
    rl=tuple((o-off,t,s,a) for o,t,s,a in sec['relocs'] if off<=o<off+size)
    return hashlib.sha256(d).hexdigest()[:16],hashlib.sha256(repr(rl).encode()).hexdigest()[:16],len(rl)
def main(pairs,out):
    w=open(out,'w');w.write('app\tobject\tsection\tfunction\told_bytes\tnew_bytes\tstatus\n')
    summ=open(out.replace('functions','objects'),'w')
    summ.write('app\tobject\tstatus\told_exec_bytes\tnew_exec_bytes\tsections_old\tsections_new\tsections_equal\tfuncs_old\tfuncs_new\tfuncs_same_bytes_and_relocs\tfuncs_same_bytes_diff_relocs\tfuncs_diff_bytes\tfuncs_only_old\tfuncs_only_new\n')
    for app,obj,oldp,newp in pairs:
        o=load(oldp) if oldp else None;n=load(newp) if newp else None
        if o is None or n is None:
            summ.write('\t'.join(map(str,[app,obj,'only in '+('new' if o is None else 'old'),'' if o is None else sum(len(s['data']) for s in o.values()),'' if n is None else sum(len(s['data']) for s in n.values()),'','','','','','','','','',''])) +'\n');continue
        c=collections.Counter();seq=0
        for sn in sorted(set(o)|set(n)):
            so,sn_=o.get(sn),n.get(sn)
            if so is None or sn_ is None:
                for s,lab in ((so,'only old'),(sn_,'only new')):
                    if s:
                        for a,b,name in s['funcs']:
                            w.write(f'{app}\t{obj}\t{sn}\t{name}\t{b if lab=="only old" else ""}\t{b if lab=="only new" else ""}\tfunction in section {lab}\n');c['only_old' if lab=='only old' else 'only_new']+=1
                continue
            if so['data']==sn_['data'] and so['relocs']==sn_['relocs']: c['secs_eq']+=1
            fo={nm:(a,b) for a,b,nm in so['funcs']};fn={nm:(a,b) for a,b,nm in sn_['funcs']}
            for nm in sorted(set(fo)|set(fn)):
                if nm not in fn:
                    w.write(f'{app}\t{obj}\t{sn}\t{nm}\t{fo[nm][1]}\t\tonly in 05-29\n');c['only_old']+=1;continue
                if nm not in fo:
                    w.write(f'{app}\t{obj}\t{sn}\t{nm}\t\t{fn[nm][1]}\tonly in current\n');c['only_new']+=1;continue
                ho=fhash(so,*fo[nm]);hn=fhash(sn_,*fn[nm])
                if ho[0]==hn[0] and ho[1]==hn[1]:st='same bytes and relocations';c['same']+=1
                elif ho[0]==hn[0]:st='same bytes, different relocations';c['same_bytes_diff_reloc']+=1
                else:st='different bytes';c['diff']+=1
                w.write(f'{app}\t{obj}\t{sn}\t{nm}\t{fo[nm][1]}\t{fn[nm][1]}\t{st}\n')
        summ.write('\t'.join(map(str,[app,obj,'compared',sum(len(s['data']) for s in o.values()),sum(len(s['data']) for s in n.values()),len(o),len(n),c['secs_eq'],sum(len(s['funcs']) for s in o.values()),sum(len(s['funcs']) for s in n.values()),c['same'],c['same_bytes_diff_reloc'],c['diff'],c['only_old'],c['only_new']]))+'\n')
        sys.stderr.write(f'{app} {obj}\n')
if __name__=='__main__':
    OLD='/workspaces/kprog-raw/paper-tree-untracked/vendor/build/native-bpf/x86'
    NEW='/workspaces/repository/vendor/build/native-bpf/x86/stage'
    A={'bcc':('bcc','bcc'),'cilium':('cilium','cilium'),'katran':('katran','katran'),'otel':('otelcol-ebpf-profiler','otelcol-ebpf-profiler'),'tracee':('tracee','tracee'),'tetragon':(None,'tetragon')}
    pairs=[]
    for app,(od,nd) in A.items():
        oldd=OLD+'/stage/'+od if od else OLD+'/7.0.0-rc2+/native/tetragon'
        olds={f for f in os.listdir(oldd) if f.endswith('.native.o')}
        news={f for f in os.listdir(NEW+'/'+nd) if f.endswith('.native.o')}
        for f in sorted(olds|news):
            pairs.append((app,f,oldd+'/'+f if f in olds else None,NEW+'/'+nd+'/'+f if f in news else None))
    main(pairs,sys.argv[1])
