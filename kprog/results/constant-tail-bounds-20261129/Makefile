ROOT := /workspaces/repository
include $(ROOT)/kprog/libnativeloader/build/CMakeFiles/native_loader.dir/flags.make

.PHONY: check
check:
	cargo test --manifest-path $(ROOT)/kprog/x86/native_lab/native_link/Cargo.toml --release -j 1 -- --nocapture
	$(CXX) $(CXX_DEFINES) $(CXX_INCLUDES) $(CXX_FLAGS) -fsyntax-only $(ROOT)/kprog/libnativeloader/src/native_loader.cpp
	$(CXX) $(CXX_DEFINES) $(CXX_INCLUDES) $(CXX_FLAGS) -fsyntax-only $(ROOT)/kprog/libnativeloader/src/native_loader_trusted.cpp
