//! Consume the same frozen scalar facts before code generation, while the
//! selected P still carries its frontend IR. Machine-only proofs keep the
//! existing instruction-level folding; no application names select this pass.
use super::*;
use std::process::{Command, Stdio};
use std::io::Write;
use std::os::unix::fs::OpenOptionsExt;
use std::time::Instant;

fn timing_record(path: &std::ffi::OsStr, record: serde_json::Value) -> Result<()> {
    let mut stage_path = path.to_os_string();
    stage_path.push(".native-link.jsonl");
    let mut file = fs::OpenOptions::new().create(true).append(true).mode(0o600).open(stage_path)
        .context("open native-link timing log")?;
    let mut bytes = serde_json::to_vec(&record)?;
    bytes.push(b'\n');
    file.lock().context("lock native-link timing log")?;
    file.write_all(&bytes).context("write native-link timing log")?;
    file.unlock().context("unlock native-link timing log")?;
    Ok(())
}

pub(super) fn specialize(
    args: &Args,
    elf: &object::File,
    values: &HashMap<String, Vec<u8>>,
    lookups: &HashMap<String, LookupSiteSpec>,
    compiler: &std::path::Path,
    linker: &std::path::Path,
    prog_type: u64,
) -> Result<Option<Vec<u8>>> {
    let map_types: HashMap<_, _> = lookups.iter()
        .filter(|(_, site)| matches!(site.kind, LookupKind::LpmTrie))
        .map(|(name, _)| (name, serde_json::json!({"type": 11, "inner_type": 0})))
        .collect(); // BPF_MAP_TYPE_LPM_TRIE; shape is read from the live map.
    if args.mode != LinkMode::Kernel
        || (values.is_empty() && map_types.is_empty() && prog_type != 6)
    {
        return Ok(None);
    }
    let Some(section) = elf.section_by_name(".llvmbc") else {
        return Ok(None);
    };
    let prefix = args.output.with_extension(format!("frozen-lto.{}", std::process::id()));
    fs::create_dir(&prefix).with_context(|| format!("create {}", prefix.display()))?;
    let ir = prefix.join("input.bc");
    fs::write(&ir, section.data().context("read embedded frontend IR")?)?;
    let facts = prefix.join("immutable.json");
    let hex: HashMap<_, _> = values.iter().map(|(name, bytes)| {
        (name, bytes.iter().map(|b| format!("{b:02x}")).collect::<String>())
    }).collect();
    fs::write(&facts, serde_json::to_vec(&hex)?)?;
    let native = prefix.join("native.o");
    // All concurrent native-link processes share one compiler slot. Other
    // project compilation can use the second slot. This runs during native
    // loading, before measurement, with the required 48 GiB address-space cap.
    let mut command = Command::new("flock");
    let timing = std::env::var_os("BPFREJIT_NATIVE_LOADER_TIMING_LOG").filter(|v| !v.is_empty());
    if timing.is_some() { command.arg("--verbose"); }
    command.args(["--exclusive", "/tmp/kprog-native-frozen-ir.compile"])
        .args(["prlimit", "--as=51539607552", "--"])
        .arg(compiler);
    if elf.architecture() == object::Architecture::X86_64 {
        command.arg("--x86-cmov-converter-force-all");
    }
    command.arg(&ir)
        .arg("--symbol").arg(&args.symbol)
        .args(["--kernel-btf", "/sys/kernel/btf/vmlinux", "--prog-type"]).arg(prog_type.to_string())
        .arg("--immutable-globals").arg(&facts).arg("-o").arg(&native);
    if !map_types.is_empty() {
        let types = prefix.join("map-types.json");
        fs::write(&types, serde_json::to_vec(&map_types)?)?;
        command.arg("--map-types").arg(&types);
    }
    let compile_start = Instant::now();
    let output = command.stdin(Stdio::null()).output().context("run frozen-scalar LTO")?;
    let compile_ns = compile_start.elapsed().as_nanos();
    fs::write(prefix.join("compiler.stderr"), &output.stderr)?;
    if let Some(path) = &timing {
        timing_record(path, serde_json::json!({
            "record": "native_link_stage", "phase": "frozen_compile",
            "pid": std::process::id(), "symbol": args.symbol, "output": args.output,
            "duration_ns": compile_ns, "status": output.status.code(),
            "flock_stdout": std::str::from_utf8(&output.stdout).context("decode flock timing output")?
        }))?;
    }
    if !output.status.success() {
        bail!("frozen-scalar LTO failed ({}): {} (inputs retained in {})",
            output.status, String::from_utf8_lossy(&output.stderr), prefix.display());
    }
    // Reapply the normal entry ABI rewrite to the re-emitted object. The
    // resulting proof and kernel stream therefore use the same saved-register
    // contract, rather than reusing the pre-optimization mask.
    let proof = prefix.join("native.proof.o");
    let mut command = Command::new(linker);
    command.arg("--input").arg(&native).arg("--symbol").arg(&args.symbol)
        .arg("--mode").arg("proof").arg("--output").arg(&proof);
    if args.preserve_entry_abi { command.arg("--preserve-entry-abi"); }
    if let Some(plan) = &args.link_plan { command.arg("--link-plan").arg(plan); }
    let proof_start = Instant::now();
    let output = command.stdin(Stdio::null()).output().context("extract frozen-scalar proof")?;
    let proof_ns = proof_start.elapsed().as_nanos();
    fs::write(prefix.join("proof.stderr"), &output.stderr)?;
    if let Some(path) = &timing {
        timing_record(path, serde_json::json!({
            "record": "native_link_stage", "phase": "frozen_proof",
            "pid": std::process::id(), "symbol": args.symbol, "output": args.output,
            "duration_ns": proof_ns, "status": output.status.code()
        }))?;
    }
    if !output.status.success() {
        bail!("frozen-scalar proof extraction failed ({}): {}", output.status,
            String::from_utf8_lossy(&output.stderr));
    }
    let bytes = fs::read(&proof)?;
    // Keep the exact optimized proof beside the original proof in the loader
    // cache for code/ABI attribution. Intermediate compiler files are rebuildable.
    fs::write(args.output.with_extension("frozen.proof.o"), &bytes)?;
    fs::remove_dir_all(&prefix).with_context(|| format!("remove {}", prefix.display()))?;
    Ok(Some(bytes))
}

#[cfg(test)]
mod tests {
    use super::*;

    // Detect the repeated LPM search copies in the captured unrolled OTel
    // body, including loss of its probe reads, map binding or local CALLs.
    #[test]
    fn captured_lpm_reemission_shares_one_search_body() -> Result<()> {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..");
        let capture = root.join("kprog/results/core-header-route-20261128/x86-check-cache-publication-20261129/observations/x86_kvm_corpus_20261129_211610_198824/post_rejit-start/linkcache/96527143b54c");
        let key = "293c8178008f054d";
        let plan = capture.join(format!("{key}.tmp.1961.1967.link-plan.json"));
        let document: serde_json::Value = serde_json::from_slice(&fs::read(&plan)?)?;
        let dir = PathBuf::from("/var/tmp/kprog-tmp/perf/code-size-lpm-test");
        fs::create_dir_all(&dir)?;
        let facts = dir.join("immutable.json");
        let values: serde_json::Map<_, _> = document["const_values"].as_array().unwrap().iter()
            .map(|v| (v["name"].as_str().unwrap().to_owned(), v["hex"].clone())).collect();
        fs::write(&facts, serde_json::to_vec(&values)?)?;
        let types = dir.join("map-types.json");
        let maps: serde_json::Map<_, _> = document["lookup_maps"].as_array().unwrap().iter()
            .filter(|v| v["kind"] == "lpm_trie")
            .map(|v| (v["name"].as_str().unwrap().to_owned(),
                      serde_json::json!({"type": 11, "inner_type": 0}))).collect();
        fs::write(&types, serde_json::to_vec(&maps)?)?;
        let native = dir.join("native.o");
        let proof = dir.join("native.proof.o");
        let compiler = dir.join("kprog-perf-context-lto-test");
        let output = Command::new(&compiler).arg(capture.join(format!("{key}.proof.o")))
            .args(["--symbol", "perf_unwind_hotspot", "--prog-type", "7",
                   "--x86-cmov-converter-force-all", "--kernel-btf"])
            .arg(root.join("../.agent-state/kprog-ck/build-x86/vmlinux"))
            .arg("--immutable-globals").arg(&facts).arg("--map-types").arg(&types)
            .arg("-o").arg(&native).output()?;
        fs::write(dir.join("compiler.stderr"), &output.stderr)?;
        assert!(output.status.success(), "{}", String::from_utf8_lossy(&output.stderr));
        let linker = root.join("kprog/x86/native_lab/native_link/target/release/native-link");
        let output = Command::new(linker).arg("--input").arg(&native)
            .args(["--symbol", "perf_unwind_hotspot", "--mode", "proof", "--output"])
            .arg(&proof).arg("--link-plan").arg(&plan).output()?;
        fs::write(dir.join("proof.stderr"), &output.stderr)?;
        assert!(output.status.success(), "{}", String::from_utf8_lossy(&output.stderr));
        let bytes = fs::read(&proof)?;
        let elf = object::File::parse(&*bytes)?;
        let shared: Vec<_> = elf.symbols().filter(|s| s.is_definition()
            && s.kind() == SymbolKind::Text
            && s.name().unwrap().starts_with("__native_link_typed_lpm_lookup_")).collect();
        assert_eq!(shared.len(), 1);
        let helper = shared[0].name()?;
        let relocation_count = |name: &str| elf.sections().flat_map(|s| s.relocations())
            .filter(|(_, r)| match r.target() {
                RelocationTarget::Symbol(i) => elf.symbol_by_index(i).unwrap().name().unwrap() == name,
                _ => false,
            }).count();
        let calls = relocation_count(helper);
        assert_eq!(calls, 28);
        assert_eq!(relocation_count("bpf_probe_read_user"), 77);
        assert!(relocation_count("pid_page_to_mapping_info") > 0);
        let args = Args { input: proof, symbol: "perf_unwind_hotspot".into(), output: dir.join("out.bin"),
            output_relocs: None, output_map_patches: None, output_abi: None,
            link_plan: Some(plan), show: false, preserve_entry_abi: false, mode: LinkMode::Kernel };
        let side = load_link_side_inputs(&args)?;
        let entry = find_symbol_by_name(&elf, &args.symbol)?;
        let included = x86::discover_reachable(&elf, &entry)?;
        let linked = x86::rewrite_x86(&elf, &entry, &included, &side.helper_addrs,
            &side.map_addrs, &side.const_values, &side.lookup_sites, &side.lookup_maps, false, false, false)?;
        let decoded: Vec<_> = iced_x86::Decoder::with_ip(64, &linked.blob, 0,
            iced_x86::DecoderOptions::NONE).into_iter().collect();
        let external: HashSet<_> = linked.relocs.iter().filter(|r| r.kind == 1)
            .map(|r| u64::from(r.offset)).collect();
        let targets: Vec<_> = decoded.iter().filter(|i| i.flow_control() == iced_x86::FlowControl::Call
            && !external.contains(&i.ip())).map(|i| i.near_branch_target()).collect();
        assert_eq!(targets.len(), calls);
        let target = targets[0];
        assert!(target > 0 && target < linked.blob.len() as u64);
        assert!(targets.iter().all(|&ip| ip == target));
        assert!(decoded.iter().any(|i| i.ip() >= target
            && i.flow_control() == iced_x86::FlowControl::Return));
        let old = fs::read(capture.join(format!("{key}.blob.bin")))?;
        assert!(linked.blob.len() < old.len());
        fs::write(dir.join("linked.bin"), &linked.blob)?;
        println!("captured LPM body {} -> {} bytes; {calls} calls share callee at {target:#x}",
                 old.len(), linked.blob.len());
        Ok(())
    }

    // Detect loss of the frontend IR at proof extraction and frozen values
    // arriving too late to eliminate conditional external calls. Mutable
    // globals must keep their own executable reference in either case.
    #[test]
    fn frozen_scalar_reemission_keeps_live_globals_and_actual_proof_abi() -> Result<()> {
        let here = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
        let root = here.join("../../../..");
        let dir = here.join(format!("target/frozen-ir-test-{}", std::process::id()));
        fs::create_dir_all(&dir)?;
        let source = dir.join("input.c");
        let native = dir.join("input.o");
        let proof = dir.join("input.proof.o");
        let linker = here.join("target/release/native-link");
        for target in ["x86_64-linux-gnu", "aarch64-linux-gnu"] {
        fs::write(&source, "const volatile int option=0; volatile long live; extern long selected(void); long entry(void *ctx) { return live + (option ? selected() : 23); }")?;
        let status = Command::new("clang-18").args(["-O3", "-fPIC", "-fembed-bitcode=all", "-c"])
            .arg(format!("--target={target}")).arg(&source).arg("-o").arg(&native).status()?;
        assert!(status.success());
        let status = Command::new(&linker).arg("--input").arg(&native)
            .args(["--symbol", "entry", "--mode", "proof", "--output"]).arg(&proof).status()?;
        assert!(status.success());
        let original = fs::read(&native)?;
        let original = object::File::parse(&*original)?;
        let bytes = fs::read(&proof)?;
        let elf = object::File::parse(&*bytes)?;
        assert_eq!(elf.section_by_name(".llvmbc").unwrap().data()?,
            original.section_by_name(".llvmbc").unwrap().data()?);
        let mut args = Args { input: proof.clone(), symbol: "entry".into(), output: dir.join("out.bin"),
            output_relocs: None, output_map_patches: None, output_abi: None,
            link_plan: None, show: false, preserve_entry_abi: false, mode: LinkMode::Kernel };
        let compiler = root.join("vendor/build/native-bpf/x86/stage/kprog-perf-context-lto");
        assert!(specialize(&args, &elf, &HashMap::new(), &HashMap::new(), &compiler, &linker, 0)?.is_none());
        for value in [0u8, 1] {
            args.output = dir.join(format!("out-{value}.bin"));
            let values = HashMap::from([("option".to_string(), vec![value, 0, 0, 0])]);
            let bytes = specialize(&args, &elf, &values, &HashMap::new(), &compiler, &linker, 0)?.unwrap();
            let specialized = object::File::parse(&*bytes)?;
            let undefined: Vec<_> = specialized.symbols().filter(|s| s.is_undefined())
                .map(|s| s.name().map(str::to_string)).collect::<std::result::Result<_, _>>()?;
            assert_eq!(undefined.iter().any(|n| n == "selected"), value != 0);
            assert!(undefined.iter().any(|n| n == "live"));
            assert!(!undefined.iter().any(|n| n == "option"));
            assert!(read_proof_abi(&specialized)?.is_some());
            assert!(specialized.section_by_name(".llvmbc").is_none());
        }
        }
        Ok(())
    }

    #[test]
    fn typed_lpm_reemission_needs_no_frozen_scalar_and_keeps_map_binding() -> Result<()> {
        let here = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
        let root = here.join("../../../..");
        let dir = here.join(format!("target/frozen-lpm-test-{}", std::process::id()));
        fs::create_dir_all(&dir)?;
        let source = dir.join("input.c");
        let native = dir.join("input.o");
        let proof = dir.join("input.proof.o");
        let linker = here.join("target/release/native-link");
        let name = "arbitrary_long_map_binding";
        let plan = dir.join("link-plan.json");
        fs::write(&plan, serde_json::to_vec(&serde_json::json!({
            "version": 1, "helpers": [{"name": "bpf_map_lookup_elem", "addr": 1}]
        }))?)?;
        fs::write(&source, r#"char arbitrary_long_map_binding[8] __attribute__((section(".maps"))); extern void *bpf_map_lookup_elem(void *, const void *); void *entry(void *key) { return bpf_map_lookup_elem(arbitrary_long_map_binding,key); }"#)?;
        assert!(Command::new("clang-18").args(["-O3", "-fPIC", "-fembed-bitcode=all", "-c"])
            .arg(&source).arg("-o").arg(&native).status()?.success());
        assert!(Command::new(&linker).arg("--input").arg(&native)
            .args(["--symbol", "entry", "--mode", "proof", "--output"])
            .arg(&proof).arg("--link-plan").arg(&plan).status()?.success());
        let data = fs::read(&proof)?;
        let elf = object::File::parse(&*data)?;
        let args = Args { input: proof, symbol: "entry".into(), output: dir.join("out.bin"),
            output_relocs: None, output_map_patches: None, output_abi: None,
            link_plan: Some(plan.clone()), show: false, preserve_entry_abi: false, mode: LinkMode::Kernel };
        let compiler = root.join("vendor/build/native-bpf/x86/stage/kprog-perf-context-lto");
        let mut lookups = HashMap::from([(name[..15].to_string(), LookupSiteSpec {
            kind: LookupKind::Call, target_addr: 1, key_offset: 0, max_entries: 0,
            elem_size: 0, index_mask: 0, value_offset: 0, percpu_base_addr: 0,
            map_name: None,
        })]);
        assert!(specialize(&args, &elf, &HashMap::new(), &lookups, &compiler, &linker, 0)?.is_none());
        lookups.values_mut().next().unwrap().kind = LookupKind::LpmTrie;
        let data = specialize(&args, &elf, &HashMap::new(), &lookups, &compiler, &linker, 0)?.unwrap();
        let elf = object::File::parse(&*data)?;
        let undefined: Vec<_> = elf.symbols().filter(|s| s.is_undefined())
            .map(|s| s.name().map(str::to_string)).collect::<std::result::Result<_, _>>()?;
        assert!(!undefined.iter().any(|n| n == "bpf_map_lookup_elem"));
        assert!(undefined.iter().any(|n| n == name));
        assert!(read_proof_abi(&elf)?.is_some());

        // A truncated name shared by two original maps must not invent a type.
        fs::write(&source, r#"char arbitrary_long_[8] __attribute__((section(".maps"))); char arbitrary_long_map_other[8] __attribute__((section(".maps"))); extern void *bpf_map_lookup_elem(void *, const void *); void *entry(void *key) { void *a = bpf_map_lookup_elem(arbitrary_long_,key); void *b = bpf_map_lookup_elem(arbitrary_long_map_other,key); return ((unsigned long)key & 1) ? a : b; }"#)?;
        assert!(Command::new("clang-18").args(["-O3", "-fPIC", "-fembed-bitcode=all", "-c"])
            .arg(&source).arg("-o").arg(&native).status()?.success());
        assert!(Command::new(&linker).arg("--input").arg(&native)
            .args(["--symbol", "entry", "--mode", "proof", "--output"])
            .arg(&args.input).arg("--link-plan").arg(&plan).status()?.success());
        let data = fs::read(&args.input)?;
        let elf = object::File::parse(&*data)?;
        let data = specialize(&args, &elf, &HashMap::new(), &lookups, &compiler, &linker, 0)?.unwrap();
        let elf = object::File::parse(&*data)?;
        let calls = elf.sections().flat_map(|s| s.relocations()).filter(|(_, r)| {
            match r.target() {
                RelocationTarget::Symbol(i) => elf.symbol_by_index(i).ok()
                    .and_then(|s| s.name().ok()) == Some("bpf_map_lookup_elem"),
                _ => false,
            }
        }).count();
        assert_eq!(calls, 2);
        Ok(())
    }
}
