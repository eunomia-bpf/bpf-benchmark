from pathlib import Path
p=Path('/var/tmp/kprog-worktrees/kprog-aframe250/kprog/arm64/test_optimizer_region.py');s=p.read_text()
new='''    for kind in ("ptrtoint", "gep", "chain", "uncaptured", "load", "changed-load"):
        fixture = scratch / ("remat-capture-" + kind + ".ll")
        expression = "%derived = ptrtoint ptr %base to i64"
        use = "%bi = ptrtoint ptr %b to i64\\n %delta = sub i64 %d, %bi\\n %r = trunc i64 %delta to i32"
        derived_type = "i64"
        expected = 1
        base_setup = ""
        tail = ""
        if kind == "gep":
            expression = "%derived = getelementptr i8, ptr %base, i64 5"
            derived_type = "ptr"
            use = "%bi = ptrtoint ptr %b to i64\\n %di = ptrtoint ptr %d to i64\\n %delta = sub i64 %di, %bi\\n %r = trunc i64 %delta to i32"
        elif kind == "chain":
            expression = "%middle = getelementptr i8, ptr %base, i64 5\\n %derived = ptrtoint ptr %middle to i64"
            base_setup = "%extra = getelementptr {i64, ptr, ptr}, ptr %capture, i32 0, i32 2\\n store ptr %middle, ptr %extra\\n"
            tail = "%other = getelementptr {i64, ptr, ptr}, ptr %capture, i32 0, i32 2\\n %middle = load ptr, ptr %other\\n"
            expected = 2
        elif kind == "uncaptured":
            expression = "%derived = zext i32 %x to i64"
            use = "%r = trunc i64 %d to i32"
            expected = 0
        elif kind in ("load", "changed-load"):
            expression = "%derived = load i64, ptr %base"
            use = "%r = trunc i64 %d to i32"
            expected = 0
        capture = "{i64, ptr, ptr}" if kind == "chain" else "{" + derived_type + ", ptr}"
        effect = "store i64 91, ptr %base" if kind == "changed-load" else ""
        fixture.write_text("""define i32 @f(i32 %x) {
 entry:
 %base = alloca i64, align 8
 %value = zext i32 %x to i64
 store i64 %value, ptr %base
 """ + expression + "\\n %capture = alloca " + capture + "\\n %bp = getelementptr " + capture + """, ptr %capture, i32 0, i32 1
 store ptr %base, ptr %bp
 store """ + derived_type + " %derived, ptr %capture\\n" + base_setup + effect + """
 %r = call i32 @f.native_region(ptr %capture)
 ret i32 %r
 }
 define internal i32 @f.native_region(ptr %capture) noinline {
 entry:
 %bp = getelementptr """ + capture + """, ptr %capture, i32 0, i32 1
 %b = load ptr, ptr %bp
 %d = load """ + derived_type + ", ptr %capture\\n" + tail + use + "\\n ret i32 %r\\n}\\n")
        changed = fixture.with_suffix(".bc")
        _, diagnostic = run([compiler, fixture, changed, "--repack-remat", "0"])
        run(["opt-18", "-passes=verify", changed, "-disable-output"])
        assert f"rematerialized capture fields={expected}" in diagnostic, (kind, diagnostic)
        checksums = []
        for optimization in ("-O0", "-O2"):
            for label, variant in (("before", fixture), ("after", changed)):
                exe = scratch / ("remat-capture-" + kind + label + optimization)
                run(["clang-18", optimization, variant, main, "-o", exe])
                checksums.append(run([exe])[0].strip())
        assert len(set(checksums)) == 1, (kind, checksums)
        results["remat-capture-" + kind] = dict(cases=65536, checksums=checksums,
                                              diagnostic=diagnostic.strip())

'''
s=s.replace('    return dict(fixtures=results, automatic_function_sizes=sizes,',new+'    return dict(fixtures=results, automatic_function_sizes=sizes,');p.write_text(s)
