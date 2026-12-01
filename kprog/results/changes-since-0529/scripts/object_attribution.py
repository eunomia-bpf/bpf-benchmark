import pickle,csv,os,re,collections
os.chdir('/workspaces/repository')
rows=pickle.load(open('/tmp/chg.pkl','rb'))
objs=list(csv.DictReader(open('kprog/results/changes-since-0529/objects.tsv'),delimiter='\t'))
APP={'bcc':'bcc','cilium':'cilium','katran':'katran','otel':'otel','tracee':'tracee','tetragon':'tetragon'}
def stem(o):return o.replace('.native.o','')
def cls(f):
    if f.startswith('vendor/bpf/'):
        p=f.split('/')
        return ('app',p[2]) if p[2] in APP else ('common',None)
    if 'native_link' in f or 'native_lab' in f:return ('native_link',None)
    if f.startswith('kprog/libnativeloader'):return ('loader',None)
    if re.match(r'kprog/(trusted_|helper_abi|kernel_function_abi)',f):return ('trusted',None)
    if f.startswith(('kprog/x86','native-sim')):return ('x86 sources',None)
    return ('other',None)
out=open('kprog/results/changes-since-0529/object-attribution.tsv','w')
out.write('app\tobject\tstatus\tfuncs_diff_bytes\tfuncs_same\tfuncs_only_one_side\tcommits_touching_this_object_source\tcommits_touching_app_files\tcommits_touching_common_P_inputs(vendor/bpf headers,Makefile,native_link)\n')
for o in objs:
    app=o['app'];s=stem(o['object'])
    specific=[];appwide=[];common=[]
    for r in rows:
        hit=None
        for f in r['allfiles']:
            c,a=cls(f)
            if c=='app' and a==app:
                hit=('spec' if re.search(re.escape(s.replace('bpf_','')),f) or s in f else 'app') if hit!='spec' else 'spec'
            elif c in('common','native_link') and hit is None: hit=hit or 'common'
        if hit=='spec':specific.append(r['commit'])
        elif hit=='app':appwide.append(r['commit'])
        elif hit=='common':common.append(r['commit'])
    out.write('\t'.join([app,o['object'],o['status'],o['funcs_diff_bytes'],o['funcs_same_bytes_and_relocs'],str(int(o['funcs_only_old'] or 0)+int(o['funcs_only_new'] or 0)),' '.join(specific),' '.join(appwide),' '.join(common)])+'\n')
