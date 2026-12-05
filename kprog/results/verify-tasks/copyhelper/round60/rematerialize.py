import gzip,json,re,sys
from pathlib import Path
records=json.load(gzip.open('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round59/slot-trace.json.gz','rt'))
r=next(r for r in records if (sys.argv[1] if len(sys.argv)>1 else 'fg2gAp') in r['request']);text=Path(r['source']).read_text();docs=text.split('\n---\n');di=next(i for i,d in enumerate(docs) if 'body:             |' in d);doc=docs[di];head,body=doc.split('body:             |',1)
head,n=re.subn(r"  - \{ id: 341,.*?(?=\n  - |\n[^ ])",'',head,flags=re.S);assert n==1
body,n=re.subn(r'^    STD killed \$r8, %stack\.341, 0\n','',body,flags=re.M);assert n==1
newid=max(map(int,re.findall(r'^  bb\.(\d+)',body,re.M)))+1;newblocks=[]
for bid in [22480,48730]:
 pat=r'(^  bb\.'+str(bid)+r'[^\n]*:\n)(.*?)(?=^  bb\.|^\.\.\.|\Z)';m=re.search(pat,body,re.M|re.S);assert m
 lines=m[2].splitlines();idx=next(i for i,l in enumerate(lines) if '$r8 = LDD %stack.341' in l);prefix=lines[:idx];tail=lines[idx+1:]
 prefix=[l for l in prefix if not l.strip().startswith('successors:')]
 a,b,c,d,e=range(newid,newid+5);newid+=5
 prefix+=['    $r8 = COPY $r4','    $w2 = COPY $w7','    $w2 = AND_ri_32 killed $w2, 255',f'    JNE_ri_32 killed $w2, 4, %bb.{b}',f'    JMP %bb.{a}']
 def block(i,lines):return f'  bb.{i}:\n    liveins: $r0, $r3, $r4, $r5, $r6, $r7, $r8, $r9\n'+ '\n'.join('    '+l for l in lines)+'\n\n'
 newblocks += [block(a,['$r1 = LDD %stack.342, 0','$r8 = ADD_rr killed $r8, killed $r1',f'JMP %bb.{b}']),block(b,[f'JEQ_ri $r8, 0, %bb.{d}',f'JMP %bb.{e}']),block(e,['$r8 = LDD %stack.347, 0',f'JMP %bb.{c}']),block(d,['$r8 = COPY $r4',f'JMP %bb.{c}']),block(c,['$r1 = MOV_ri 0','$r2 = MOV_ri 0']+[l.strip() for l in tail if l.strip()])]
 body=body[:m.start()]+m[1]+'\n'.join(prefix)+'\n\n'+body[m.end():]
body=body.replace('\n...','\n'+''.join(newblocks)+'\n...',1);assert not re.search(r'%stack\.341\b',body)
docs[di]=head+'body:             |'+body;Path('/var/tmp/kprog-tmp/copyhelper60/'+(sys.argv[1] if len(sys.argv)>1 else 'rematerialized')+'.mir').write_text('\n---\n'.join(docs));print('rewritten slot341: one save removed, two restores reconstructed, ten blocks added')
