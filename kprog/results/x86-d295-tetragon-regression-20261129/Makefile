.PHONY: cilium-timeout placement layout tetragon-policy tail-updates load-activity
cilium-timeout:
	python3 cilium_timeout.py

placement:
	python3 placement.py

layout:
	python3 layout.py

tetragon-policy:
	python3 ../core-header-route-20261128/review_policy_work.py x86-check-tail-bounds-branches-20261129 x86-tail-bounds-branches-policy-20261129

tail-updates:
	python3 tail_updates.py

load-activity:
	python3 compare_load_activity.py

.PHONY: tail-code
tail-code:
	python3 tail_code.py

.PHONY: tail-helpers
tail-helpers:
	python3 tail_helpers.py

include /workspaces/repository/kprog/libnativeloader/build/CMakeFiles/native_loader.dir/flags.make
.PHONY: map-op-symbols
map-op-symbols:
	install -d /var/tmp/kprog-tmp/perf
	$(CXX) $(CXX_DEFINES) $(CXX_INCLUDES) $(CXX_FLAGS) map_op_symbols_test.cpp /workspaces/repository/kprog/libnativeloader/build/libnative_loader.a /workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -Wl,--wrap=fopen -lelf -lz -lpthread -o /var/tmp/kprog-tmp/perf/map-op-symbols-test
	/var/tmp/kprog-tmp/perf/map-op-symbols-test late-d295-hot/capture/kallsyms.txt

.PHONY: map-ops-relink
map-ops-relink:
	python3 map_ops_relink.py

.PHONY: map-ops-refresh
map-ops-refresh:
	python3 map_ops_refresh.py

.PHONY: map-ops-capture
map-ops-capture:
	python3 capture_map_ops.py

.PHONY: map-ops-installed-review
map-ops-installed-review:
	python3 review_map_ops_installed.py

.PHONY: map-ops-policy
map-ops-policy:
	python3 ../core-header-route-20261128/review_policy_work.py x86-check-map-ops-20261129 x86-map-ops-policy-20261129

.PHONY: map-ops-final
map-ops-final:
	python3 collect_map_ops_final.py

.PHONY: map-ops-arm-preserve
map-ops-arm-preserve:
	python3 ../loader-phase-diagnostics-20261129/preserve_arm_root.py arm-root-before-map-ops

.PHONY: map-ops-arm-refresh
map-ops-arm-refresh:
	python3 arm_map_ops_refresh.py

.PHONY: symbol-cache-publication
symbol-cache-publication:
	install -d /var/tmp/kprog-tmp/perf
	$(CXX) $(CXX_DEFINES) $(CXX_INCLUDES) $(CXX_FLAGS) symbol_cache_publication_test.cpp /workspaces/repository/kprog/libnativeloader/build/libnative_loader.a /workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -Wl,--wrap=fopen -Wl,--wrap=fgets -lelf -lz -lpthread -o /var/tmp/kprog-tmp/perf/symbol-cache-publication-test
	/var/tmp/kprog-tmp/perf/symbol-cache-publication-test late-d295-hot/capture/kallsyms.txt

.PHONY: aggregate-composition
aggregate-composition:
	python3 aggregate_composition.py

.PHONY: arm-case
arm-case:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 collect_arm_case.py kprog/results/native-local-data-20261128/arm-map-ops-check-20261129 map-ops-arm-$(firstword $(subst /, ,$(CASE)))-collection.json arm-map-ops-functional 2805220 $(CASE)

.PHONY: cache-publication-arm-case
cache-publication-arm-case:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 collect_arm_case.py kprog/results/native-local-data-20261128/arm-cache-publication-20261129-check cache-publication-arm-$(firstword $(subst /, ,$(CASE)))-collection.json arm-cache-publication-functional 2836203 $(CASE)

.PHONY: arm-shapes
arm-shapes:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 review_arm_shapes.py

.PHONY: cache-publication-arm-preserve cache-publication-x86-refresh cache-publication-arm-refresh
cache-publication-arm-preserve:
	python3 ../loader-phase-diagnostics-20261129/preserve_arm_root.py arm-root-before-cache-publication

cache-publication-x86-refresh:
	python3 cache_publication_refresh.py x86 $(REFRESH_ARGS)

cache-publication-arm-refresh:
	python3 cache_publication_refresh.py arm64 --preservation-revision $(PRESERVATION_REVISION) $(REFRESH_ARGS)

.PHONY: arm-final
arm-final:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 collect_arm_final.py kprog/results/native-local-data-20261128/arm-map-ops-check-20261129 arm-map-ops map-ops-arm-final-ledger.json arm-map-ops-final

.PHONY: cache-publication-arm-final
cache-publication-arm-final:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 collect_arm_final.py kprog/results/native-local-data-20261128/arm-cache-publication-20261129-check arm64-cache-publication-20261129 cache-publication-arm-final-ledger.json arm-cache-publication-final

.PHONY: cache-publication-policy
cache-publication-policy:
	taskset -c 16,18 prlimit --as=51539607552 -- python3 ../core-header-route-20261128/review_policy_work.py x86-check-cache-publication-20261129 x86-cache-publication-policy-20261129
