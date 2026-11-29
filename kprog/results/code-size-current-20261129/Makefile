.PHONY: measure census rotate-placements compare-selects lpm-regression native-link-test
measure:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 measure.py $(STAGE)

census:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 measure.py $(STAGE) --census-only

rotate-placements:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 rotate_placements.py

compare-selects:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 compare_selects.py $(STAGE)

lpm-regression:
	python3 run_lpm_test.py $(STAGE)

.PHONY: lpm-test-compiler
lpm-test-compiler:
	install -d /var/tmp/kprog-tmp/perf/code-size-lpm-test
	taskset -c 16,18 prlimit --as=51539607552 -- clang++-18 $$(llvm-config-18 --cxxflags) -std=c++17 -fexceptions -Wall -Wextra -Wno-unused-parameter \
		-I/workspaces/repository/vendor/libbpf/include/uapi -I/workspaces/repository/runner/build-llvmbpf/vendor/libbpf/prefix/include \
		/workspaces/repository/kprog/x86/perf_context_lto.cpp -o /var/tmp/kprog-tmp/perf/code-size-lpm-test/kprog-perf-context-lto-test \
		$$(llvm-config-18 --link-static --ldflags --libs core irreader analysis support passes native aarch64 object linker --system-libs) \
		/workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -lelf -lz

native-link-test: lpm-test-compiler
	taskset -c 16,18 prlimit --as=51539607552 -- cargo test --manifest-path /workspaces/repository/kprog/x86/native_lab/native_link/Cargo.toml --release -j 1 -- --nocapture
