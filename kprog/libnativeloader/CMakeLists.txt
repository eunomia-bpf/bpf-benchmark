cmake_minimum_required(VERSION 3.20)

project(nativeloader LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(NOT DEFINED NATIVE_LOADER_REPO_ROOT)
    get_filename_component(NATIVE_LOADER_REPO_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../.." ABSOLUTE)
endif()

if(NOT DEFINED NATIVE_LOADER_LIBBPF_PREFIX)
    message(FATAL_ERROR "NATIVE_LOADER_LIBBPF_PREFIX must be provided")
endif()

if(NOT DEFINED NATIVE_LOADER_LIBBPF_LIBRARY)
    message(FATAL_ERROR "NATIVE_LOADER_LIBBPF_LIBRARY must be provided")
endif()

set(NATIVE_LOADER_KERNEL_OFFSETS_INCLUDE
    "${NATIVE_LOADER_REPO_ROOT}/micro/programs/build-x86"
    CACHE PATH "kernel_offsets.h include directory")

find_package(PkgConfig REQUIRED)
pkg_check_modules(LIBELF REQUIRED IMPORTED_TARGET libelf)
pkg_check_modules(ZLIB REQUIRED IMPORTED_TARGET zlib)

add_library(native_loader STATIC
    src/native_loader.cpp
    src/native_loader_trusted.cpp
)

add_library(native_loader_shared SHARED
    src/native_loader.cpp
    src/native_loader_trusted.cpp
)
set_target_properties(native_loader_shared PROPERTIES OUTPUT_NAME native_loader)

add_executable(trusted-native-loader ../trusted_loader.cpp)
target_link_libraries(trusted-native-loader PRIVATE native_loader)

add_library(native_loader_libbpf STATIC IMPORTED GLOBAL)
set_target_properties(native_loader_libbpf PROPERTIES
    IMPORTED_LOCATION "${NATIVE_LOADER_LIBBPF_LIBRARY}"
    INTERFACE_INCLUDE_DIRECTORIES "${NATIVE_LOADER_LIBBPF_PREFIX}/include;${NATIVE_LOADER_REPO_ROOT}/vendor/libbpf/include;${NATIVE_LOADER_REPO_ROOT}/vendor/libbpf/include/uapi"
)

target_include_directories(native_loader
    PUBLIC
        "${CMAKE_CURRENT_SOURCE_DIR}/include"
    PRIVATE
        "${NATIVE_LOADER_LIBBPF_PREFIX}/include"
        "${NATIVE_LOADER_REPO_ROOT}/vendor/libbpf/include"
        "${NATIVE_LOADER_REPO_ROOT}/vendor/libbpf/include/uapi"
        "${NATIVE_LOADER_KERNEL_OFFSETS_INCLUDE}"
        "/artifacts/kernel"
)

target_include_directories(native_loader_shared
    PUBLIC
        "${CMAKE_CURRENT_SOURCE_DIR}/include"
    PRIVATE
        "${NATIVE_LOADER_LIBBPF_PREFIX}/include"
        "${NATIVE_LOADER_REPO_ROOT}/vendor/libbpf/include"
        "${NATIVE_LOADER_REPO_ROOT}/vendor/libbpf/include/uapi"
        "${NATIVE_LOADER_KERNEL_OFFSETS_INCLUDE}"
        "/artifacts/kernel"
)

target_link_libraries(native_loader
    PUBLIC
        native_loader_libbpf
        PkgConfig::LIBELF
        PkgConfig::ZLIB
        ${CMAKE_DL_LIBS}
)

target_link_libraries(native_loader_shared
    PUBLIC
        native_loader_libbpf
        PkgConfig::LIBELF
        PkgConfig::ZLIB
        ${CMAKE_DL_LIBS}
)

# The frozen runtime already copies native-bpf's component stage. Package the
# loader's worker there instead of adding an application launcher/image layer.
find_package(Python3 REQUIRED COMPONENTS Interpreter)
if(CMAKE_SYSTEM_PROCESSOR MATCHES "^(aarch64|arm64)$")
    set(POST_SERVICE_STAGE_ARCH arm64)
else()
    set(POST_SERVICE_STAGE_ARCH x86)
endif()
# Use LLVM 18 for the IR consumed by the installed stock Clang 18 backend.
find_program(POST_LLVM_CONFIG llvm-config-18 REQUIRED)
execute_process(COMMAND "${POST_LLVM_CONFIG}" --includedir
    OUTPUT_VARIABLE POST_LLVM_INCLUDE OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
if(POST_SERVICE_STAGE_ARCH STREQUAL "arm64")
    set(POST_LLVM_LIBRARY "${NATIVE_LOADER_REPO_ROOT}/.cache/qemu-arm64-root/usr/lib/llvm-18/lib/libLLVM.so.1")
else()
    execute_process(COMMAND "${POST_LLVM_CONFIG}" --libfiles
        OUTPUT_VARIABLE POST_LLVM_LIBRARY OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
endif()
add_executable(native_loader_packet_bounds ../x86/packet_bounds_ir.cpp)
target_include_directories(native_loader_packet_bounds SYSTEM PRIVATE "${POST_LLVM_INCLUDE}")
target_link_libraries(native_loader_packet_bounds PRIVATE "${POST_LLVM_LIBRARY}")
set_target_properties(native_loader_packet_bounds PROPERTIES OUTPUT_NAME packet-bounds SKIP_BUILD_RPATH TRUE)
if(POST_SERVICE_STAGE_ARCH STREQUAL "arm64")
    target_link_options(native_loader_packet_bounds PRIVATE
        "-Wl,-rpath-link,${NATIVE_LOADER_REPO_ROOT}/.cache/qemu-arm64-root/usr/lib/aarch64-linux-gnu")
endif()
add_custom_target(native_loader_post_service
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/package_service.py"
        "${NATIVE_LOADER_REPO_ROOT}"
        "${NATIVE_LOADER_REPO_ROOT}/vendor/build/native-bpf/${POST_SERVICE_STAGE_ARCH}/stage/kprog-service"
        "${POST_SERVICE_STAGE_ARCH}" "$<TARGET_FILE:native_loader_packet_bounds>"
    DEPENDS native_loader_packet_bounds
    VERBATIM)
add_dependencies(native_loader_shared native_loader_post_service)
