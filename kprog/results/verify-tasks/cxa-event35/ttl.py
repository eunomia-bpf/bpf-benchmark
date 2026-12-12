import datetime,json,pathlib,subprocess,time
raw=pathlib.Path('/workspaces/kprog-raw/cxa-event35');work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-event35');gitdir=pathlib.Path(subprocess.check_output(['git','-C',str(work),'rev-parse','--git-dir'],text=True).strip());deadline=(gitdir/'commondir').stat().st_mtime+170*60
state=raw/'ttl-state.json';state.write_text(json.dumps(dict(status='scheduled',worktree=str(work),cleanup_at=datetime.datetime.fromtimestamp(deadline,datetime.timezone.utc).isoformat()),indent=2))
while time.time()<deadline:
 if not work.exists():state.write_text(json.dumps(dict(status='removed',worktree=str(work))));raise SystemExit(0)
 time.sleep(min(30,deadline-time.time()))
with(raw/'ttl-drop.log').open('x')as log:rc=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','cxa-event35'],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
state.write_text(json.dumps(dict(status='saved-and-removed'if rc==0 else'cleanup-error',exit=rc,worktree=str(work)),indent=2))
