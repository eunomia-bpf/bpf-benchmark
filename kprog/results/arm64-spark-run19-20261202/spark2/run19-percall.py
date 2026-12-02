import json, os, re, sys
W = "/home/yunwei37/kprog-arm64"; R = W + "/root/workspaces/repository/corpus/results"
lines = [l for l in open(W + "/progress.log") if "end " in l and "stats=1" in l]
start = [i for i, l in enumerate(open(W + "/progress.log")) if "run 19 start" in l]
log = open(W + "/progress.log").read().split("run 19 start")[-1]
for l in log.splitlines():
    m = re.search(r"end (\S+) stats=1 rc=(\S+) run=\S*/(arm64_qemu_corpus_\S+)", l)
    if not m: continue
    app, rc, run = m.groups(); d = os.path.join(R, run, "details", "apps")
    for f in sorted(os.listdir(d)):
        j = json.load(open(os.path.join(d, f)))
        phases = {k: v for k, v in j.items() if isinstance(v, dict) and isinstance(v.get("bpf"), dict)}
        def agg(p, minc):
            t = c = n = 0
            for q in p["bpf"].values():
                rc_, rt = q.get("run_cnt_delta", 0) or 0, q.get("run_time_ns_delta", 0) or 0
                if rc_ >= minc: t += rt; c += rc_; n += 1
            return (t / c if c else float("nan")), n
        if "baseline" not in phases or len(phases) < 2:
            print(app, run, f, "phases", list(j.keys())[:8]); continue
        post = [k for k in phases if k != "baseline"][0]
        b, nb = agg(phases["baseline"], 100); p, np_ = agg(phases[post], 100)
        print("%-32s %s per_call=%.3f ns %.1f/%.1f progs %d/%d" % (app, run, b / p, b, p, nb, np_))
