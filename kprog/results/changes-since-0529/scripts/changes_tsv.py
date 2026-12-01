import pickle,subprocess,re,os,collections
os.chdir('/workspaces/repository')
rows=pickle.load(open('/tmp/chg.pkl','rb'))
surv,gone,failed=pickle.load(open('/tmp/blame.pkl','rb'))
gone=set(gone);failed=set(failed)
# deleting commit per gone file
delc={}
cur=None
o=subprocess.check_output(['git','log','--no-renames','--diff-filter=D','--name-only','--format=C %h','82ec89cb4..HEAD','--']+[l.strip() for l in open('/tmp/paths.txt') if l.strip()],text=True,errors='replace')
for l in o.splitlines():
    if l.startswith('C '):cur=l[2:]
    elif l.strip() and l not in delc:delc[l]=cur
# later commits citing
msgs=subprocess.check_output(['git','log','--format=%h\x02%ct\x02%s\x02%b\x03','82ec89cb4..HEAD'],text=True,errors='replace').split('\x03')
byfull={}
for r in rows: byfull[r['commit']]=r
cites=collections.defaultdict(list)
for r in rows: r['ct']=int(__import__('datetime').datetime.fromisoformat(r['date']).timestamp())
order={r['commit']:i for i,r in enumerate(sorted(rows,key=lambda r:r['date']))}
for m in msgs:
    if not m.strip():continue
    h,ct,s,b=m.strip('\n').split('\x02',3);ct=int(ct)
    for t in set(re.findall(r'\b[0-9a-f]{8,12}\b',s+'\n'+b)):
        for r in rows:
            if r['full'].startswith(t) and r['commit']!=h[:10] and r['commit'][:len(t)]==t[:10] and ct>r['ct']:
                cites[r['commit']].append(h)
def lt(rev):
    d={}
    for l in subprocess.check_output(['git','ls-tree','-r','-z',rev],text=True,errors='replace').split('\0'):
        if l:
            a,p=l.split('\t',1);d[p]=a.split()[2]
    return d
H=lt('HEAD');O=lt('82ec89cb4')
def old(f):
    for c in (f,f.replace('kprog/','native-sim/',1),f.replace('kinsn/module','module',1)):
        if c in O:return O[c]
    return None
def nz(x):return x if x else ''
out=open('kprog/results/changes-since-0529/changes.tsv','w')
cols=['commit','date_utc','apps_by_path','apps_in_subject','n_files','files','lines_added','lines_deleted','what_it_changes(commit subject)','path_classes','changes_P_executable_sections','added_lines_surviving_at_HEAD','touched_files_identical_to_0529_at_HEAD','touched_files_absent_at_HEAD(deleting commit)','later_commits_citing_this_commit']
out.write('\t'.join(cols)+'\n')
for r in sorted(rows,key=lambda r:r['date']):
    h=r['full'];tot=0;sf=0;absent=[]
    for f in r['allfiles']:
        if f in gone: absent.append(f.split('/')[-1]+'('+delc.get(f,'')+')')
        elif f in failed: pass
    s=sum(surv.get(h,{}).get(f,0) for f in r['allfiles'] if f not in gone)
    ev='not compared'
    if r['states']: ev='not compared; message states: '+r['states'].replace('\t',' ')
    c=sorted(set(cites.get(r['commit'],[])))
    ident=sum(1 for f in r['allfiles'] if f in H and old(f) and old(f)==H[f])
    out.write('\t'.join([r['commit'],r['date'][:19].replace('T',' '),r['apps'],r['subj_apps'],str(r['nfiles']),r['files'],str(r['add']),str(r['dele']),r['subj'].replace('\t',' '),r['cats'],ev,'%d of %d'%(s,r['add']),'%d of %d'%(ident,r['nfiles']),';'.join(absent[:5])+(';+%d'%(len(absent)-5) if len(absent)>5 else ''),' '.join(c[:12])+(' +%d'%(len(c)-12) if len(c)>12 else '')])+'\n')
print(len(rows),len(gone),len(failed))
