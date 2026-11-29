.PHONY: measure census rotate-placements compare-selects lpm-regression shared-parts otel-lpm-census otel-lpm-census-job native-link-test
measure:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 measure.py $(STAGE)

census:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 measure.py $(STAGE) --census-only

rotate-placements:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 rotate_placements.py

compare-selects:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 compare_selects.py $(STAGE)

lpm-regression:
	python3 run_lpm_test.py $(STAGE) native-link-test

shared-parts:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 shared_parts.py $(STAGE)

otel-lpm-census-job:
	python3 run_lpm_test.py $(STAGE) otel-lpm-census

LPM_TEST_COMPILER := /var/tmp/kprog-tmp/perf/code-size-lpm-test/kprog-perf-context-lto-test
$(LPM_TEST_COMPILER): /workspaces/repository/kprog/x86/perf_context_lto.cpp \
	/workspaces/repository/kprog/libnativeloader/src/native_loader_lto.hpp \
	/workspaces/repository/kprog/x86/bpf_function_bodies.hpp \
	/workspaces/repository/kprog/x86/runtime_bpf_callee.hpp /workspaces/repository/vendor/bpf/native-lpm.h Makefile
	install -d /var/tmp/kprog-tmp/perf/code-size-lpm-test
	taskset -c 16,18 prlimit --as=51539607552 -- clang++-18 $$(llvm-config-18 --cxxflags) -std=c++17 -fexceptions -Wall -Wextra -Wno-unused-parameter \
		-I/workspaces/repository/vendor/libbpf/include/uapi -I/workspaces/repository/runner/build-llvmbpf/vendor/libbpf/prefix/include \
		/workspaces/repository/kprog/x86/perf_context_lto.cpp -o $@ \
		$$(llvm-config-18 --link-static --ldflags --libs core irreader analysis support passes native aarch64 object linker --system-libs) \
		/workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -lelf -lz

native-link-test: $(LPM_TEST_COMPILER)
	taskset -c 16,18 prlimit --as=51539607552 -- cargo test --manifest-path /workspaces/repository/kprog/x86/native_lab/native_link/Cargo.toml --release -j 1 -- --nocapture

otel-lpm-census: $(LPM_TEST_COMPILER)
	taskset -c 16,18 prlimit --as=51539607552 -- python3 otel_lpm_census.py $(STAGE)
