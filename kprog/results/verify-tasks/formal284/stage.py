import datetime,json,os,pathlib,subprocess,sys
root=pathlib.Path('/workspaces/kprog-raw/formal284'); stage=sys.argv[1]; cmd=sys.argv[2:]
status={'stage':stage,'pid':os.getpid(),'command':cmd,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository',text=True).strip(),'started':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save(): (root/(stage+'-status.json')).write_text(json.dumps(status,indent=2)+'\n')
save()
with (root/(stage+'-build.log')).open('w') as out: p=subprocess.run(cmd,cwd='/workspaces/repository/kprog/formal',stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
status.update(exit_code=p.returncode,finished=datetime.datetime.now(datetime.timezone.utc).isoformat());save();sys.exit(p.returncode)
