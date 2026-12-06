from pathlib import Path
p=Path('/var/tmp/kprog-worktrees/kprog-aframe250/kprog/arm64/test_optimizer_region.py');s=p.read_text().replace('("plain", "phi", "same-address")','("plain", "phi", "same-address", "other-address")')
new='''    # Mixed addresses preserve all possible writes while an independent field
    # can still be scheduled. Exercise two capture offsets, an external root,
    # cyclic PHIs, overlapping byte ranges and address escapes.
    for kind in ("select", "phi", "cycle", "external", "partial", "escape", "volatile"):
        fixture = scratch / ("mixed-schedule-" + kind + ".ll")
        access = "i16" if kind == "partial" else "i32"
        setup = "%p = select i1 %cond, ptr %p0, ptr %p1\\n br label %work"
        extra = ""
        if kind == "external":
            setup = "%other = alloca i32\\n store i32 23, ptr %other\\n %p = select i1 %cond, ptr %p0, ptr %other\\n br label %work"
        if kind in ("phi", "cycle"):
            setup = "br i1 %cond, label %a, label %b\\na: br label %join\\nb: br label %join\\njoin: %base = phi ptr [%p0, %a], [%p1, %b]\\n br label %work"
            extra = "%p = phi ptr [%base, %join], [%p, %work]\\n %iteration = phi i32 [0, %join], [%next, %work]\\n %next = add i32 %iteration, 1\\n" if kind == "cycle" else "%p = phi ptr [%base, %join]\\n"
        effect = "store " + access + " 29, ptr %p\\n"
        if kind == "escape":
            effect += "call void @mutate_capture(ptr %capture)\\n"
        if kind == "volatile":
            effect += "%observed = load volatile i32, ptr %p2\\n"
        branch = "br i1 %cond, label %left, label %right"
        if kind == "cycle":
            branch = "%again = icmp ult i32 %next, 2\\n br i1 %again, label %work, label %left"
        fixture.write_text("""define void @mutate_capture(ptr %p) noinline {
 entry: %q = getelementptr {i32, i32, i32}, ptr %p, i32 0, i32 2
 store i32 77, ptr %q
 ret void
 }
 define i32 @f(i32 %x) {
 entry:
 %capture = alloca {i32, i32, i32}
 %p1 = getelementptr {i32, i32, i32}, ptr %capture, i32 0, i32 1
 %p2 = getelementptr {i32, i32, i32}, ptr %capture, i32 0, i32 2
 %v1 = add i32 %x, 7
 %v2 = add i32 %x, 19
 store i32 %x, ptr %capture
 store i32 %v1, ptr %p1
 store i32 %v2, ptr %p2
 %r = call i32 @f.native_region(ptr %capture)
 ret i32 %r
 }
 define internal i32 @f.native_region(ptr %capture) noinline {
 entry:
 %p0 = getelementptr {i32, i32, i32}, ptr %capture, i32 0, i32 0
 %p1 = getelementptr {i32, i32, i32}, ptr %capture, i32 0, i32 1
 %p2 = getelementptr {i32, i32, i32}, ptr %capture, i32 0, i32 2
 %v = load i32, ptr %p2
 %cond = icmp ult i32 %v, 30000
 """ + setup + "\\nwork:\\n" + extra + effect + branch + """
 left:
 %a0 = load i32, ptr %p0
 %r0 = add i32 %a0, %v
 ret i32 %r0
 right:
 %a1 = load i32, ptr %p1
 %r1 = add i32 %a1, %v
 ret i32 %r1
 }
 """)
        changed = fixture.with_suffix(".bc")
        _, diagnostic = run([compiler, fixture, changed, "--schedule", "0"])
        run(["opt-18", "-passes=verify", changed, "-disable-output"])
        expected = 0 if kind in ("escape", "volatile") else 2 if kind == "external" else 1
        assert f"early capture stores={expected} " in diagnostic, (kind, diagnostic)
        checksums = []
        for optimization in ("-O0", "-O2"):
            for label, variant in (("before", fixture), ("after", changed)):
                exe = scratch / ("mixed-schedule-" + kind + label + optimization)
                run(["clang-18", optimization, variant, main, "-o", exe])
                checksums.append(run([exe])[0].strip())
        assert len(set(checksums)) == 1, (kind, checksums)
        results["mixed-schedule-" + kind] = dict(cases=65536, checksums=checksums,
                                                diagnostic=diagnostic.strip())

'''
s=s.replace('    return dict(fixtures=results, automatic_function_sizes=sizes,',new+'    return dict(fixtures=results, automatic_function_sizes=sizes,');p.write_text(s)
p=Path('/var/tmp/kprog-worktrees/kprog-aframe250/kprog/docs/freeze-open.tsv')
with p.open('a') as f:
 for n in ['optimizer_region.cpp','test_optimizer_region.py']:
  f.write(f'kprog/arm64/{n}\t2026-12-07\t/workspaces/kprog-raw/aframe247/graph-summary.json: mixed roots in embedded capture graph block independent immutable fields; preserve all possible writes per field\taframe250\n')
