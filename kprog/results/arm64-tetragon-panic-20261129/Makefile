include /workspaces/repository/kprog/libnativeloader/build/CMakeFiles/native_loader.dir/flags.make

.PHONY: map-alias-test
map-alias-test:
	install -d /var/tmp/kprog-tmp/perf
	$(CXX) $(CXX_DEFINES) $(CXX_INCLUDES) $(CXX_FLAGS) map_alias_test.cpp /workspaces/repository/kprog/libnativeloader/build/libnative_loader.a /workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -lelf -lz -lpthread -o /var/tmp/kprog-tmp/perf/map-alias-test
	/var/tmp/kprog-tmp/perf/map-alias-test
