#include "native_loader.hpp"
#include "native_loader_internal.hpp"
#include "native_loader_timings.hpp"
#include "native_loader_subprocess.hpp"

namespace native_loader::trusted {
std::vector<std::pair<std::string, uint64_t>> query_program_helper_targets(int program_fd,
                                                                           uint32_t program_type);
}

#include "kernel_offsets.h"

#include "native_loader_manifest.hpp"

#include <bpf/bpf.h>
#include <bpf/btf.h>
#include <bpf/libbpf.h>
#include <dirent.h>
#include <gelf.h>
#include <libelf.h>
#include <linux/bpf.h>
#include <errno.h>
#include <fcntl.h>
#include <sys/file.h>
#include <sys/mount.h>
#include <sys/syscall.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

#include <algorithm>
#include <chrono>
#include <cctype>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <limits>
#include <map>
#include <memory>
#include <optional>
#include <stdexcept>
#include <sstream>
#include <set>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

extern "C" char **environ;

namespace native_loader::internal {

[[noreturn]] void fail(const std::string &message)
{
    throw std::runtime_error(message);
}

std::string libbpf_error_string(int error_code)
{
    char buffer[256] = {};
    libbpf_strerror(error_code, buffer, sizeof(buffer));
    return std::string(buffer);
}

std::string native_lab_kernel_log_tail()
{
    int fd = open("/dev/kmsg", O_RDONLY | O_NONBLOCK | O_CLOEXEC);
    if (fd < 0) {
        return "\nkernel log unavailable: open /dev/kmsg: "
            + std::string(std::strerror(errno));
    }
    if (lseek(fd, 0, SEEK_SET) < 0) {
        int saved = errno;
        close(fd);
        return "\nkernel log unavailable: seek /dev/kmsg: "
            + std::string(std::strerror(saved));
    }

    std::string raw;
    char buf[4096];
    for (;;) {
        ssize_t n = read(fd, buf, sizeof(buf));
        if (n > 0) {
            raw.append(buf, static_cast<size_t>(n));
            constexpr size_t kMaxRawLog = 128 * 1024;
            if (raw.size() > kMaxRawLog) {
                raw.erase(0, raw.size() - kMaxRawLog);
            }
            continue;
        }
        if (n == 0) {
            break;
        }
        if (errno == EAGAIN || errno == EWOULDBLOCK) {
            break;
        }
        if (errno == EPIPE) {
            raw.clear();
            continue;
        }
        const int saved = errno;
        close(fd);
        return "\nkernel log unavailable: read /dev/kmsg: "
            + std::string(std::strerror(saved));
    }
    close(fd);

    std::string filtered;
    size_t line_start = 0;
    while (line_start < raw.size()) {
        size_t line_end = raw.find('\n', line_start);
        if (line_end == std::string::npos) {
            line_end = raw.size();
        }
        std::string line = raw.substr(line_start, line_end - line_start);
        if (line.find("bpf_x86_native_lab") != std::string::npos ||
            line.find("bpf_arm64_native_lab") != std::string::npos ||
            line.find("bpf_jit:") != std::string::npos ||
            line.find("Target call") != std::string::npos) {
            filtered += line;
            filtered += '\n';
            constexpr size_t kMaxFilteredLog = 8192;
            if (filtered.size() > kMaxFilteredLog) {
                filtered.erase(0, filtered.size() - kMaxFilteredLog);
            }
        }
        line_start = line_end + 1;
    }
    if (filtered.empty()) {
        return "";
    }
    return "\nkernel log tail:\n" + filtered;
}

bpf_prog_info load_prog_info(int program_fd)
{
    bpf_prog_info info = {};
    __u32 info_len = sizeof(info);
    const int err = bpf_obj_get_info_by_fd(program_fd, &info, &info_len);
    if (err != 0) {
        fail("bpf_obj_get_info_by_fd failed: " + libbpf_error_string(err));
    }
    return info;
}

std::string prog_info_name_or_stub(const bpf_prog_info &info)
{
    char name[sizeof(info.name) + 1] = {};
    std::memcpy(name, info.name, sizeof(info.name));
    if (name[0] == '\0') {
        return "native_lab_stub";
    }
    return std::string(name, strnlen(name, sizeof(info.name)));
}

std::vector<uint8_t> load_xlated_program(
    int program_fd,
    uint32_t xlated_prog_len,
    bool require_non_empty = true)
{
    if (xlated_prog_len == 0) {
        if (require_non_empty) {
            fail("kernel reported an empty xlated program");
        }
        return {};
    }

    std::vector<uint8_t> xlated(xlated_prog_len);
    bpf_prog_info info = {};
    info.xlated_prog_len = xlated_prog_len;
    info.xlated_prog_insns = ptr_to_u64(xlated.data());

    __u32 info_len = sizeof(info);
    const int err = bpf_obj_get_info_by_fd(program_fd, &info, &info_len);
    if (err != 0) {
        fail("bpf_obj_get_info_by_fd (xlated dump) failed: " + libbpf_error_string(err));
    }

    xlated.resize(info.xlated_prog_len);
    return xlated;
}

std::vector<uint8_t> read_binary_file(const std::filesystem::path &path)
{
    std::ifstream input(path, std::ios::binary);
    if (!input) {
        fail("unable to open file: " + path.string());
    }
    input.seekg(0, std::ios::end);
    std::streamoff size = input.tellg();
    if (size < 0) {
        fail("unable to read file size: " + path.string());
    }
    input.seekg(0, std::ios::beg);
    std::vector<uint8_t> data(static_cast<size_t>(size));
    if (!data.empty()) {
        input.read(reinterpret_cast<char *>(data.data()), static_cast<std::streamsize>(data.size()));
        if (!input) {
            fail("unable to read file: " + path.string());
        }
    }
    return data;
}

std::vector<bpf_insn> read_bpf_insn_file(const std::filesystem::path &path)
{
    std::vector<uint8_t> bytes = read_binary_file(path);
    if (bytes.empty()) {
        fail("source BPF bytecode file is empty: " + path.string());
    }
    if (bytes.size() % sizeof(bpf_insn) != 0) {
        fail("source BPF bytecode file is not a whole number of bpf_insn records: " +
             path.string());
    }
    std::vector<bpf_insn> insns(bytes.size() / sizeof(bpf_insn));
    std::memcpy(insns.data(), bytes.data(), bytes.size());
    return insns;
}

void write_binary_file(const std::filesystem::path &path, const uint8_t *data, size_t size)
{
    std::ofstream output(path, std::ios::binary | std::ios::trunc);
    if (!output) {
        fail("unable to open file for writing: " + path.string());
    }
    if (size != 0) {
        output.write(reinterpret_cast<const char *>(data), static_cast<std::streamsize>(size));
    }
    if (!output) {
        fail("unable to write file: " + path.string());
    }
}

struct NativeLabTarget {
    const char *module_name;
    const char *debugfs_dir;
    const char *blob_path_fmt;
    const char *relocs_path_fmt;
    const char *map_ptr_path;
    const char *map_value_ptr_path;
    const char *arm_path;
    const char *sites_path;
    uint32_t chunk_bytes;
};

#if defined(__aarch64__)
constexpr NativeLabTarget kNativeLabTarget = {
    .module_name = "bpf_arm64_native_lab",
    .debugfs_dir = "/sys/kernel/debug/bpf_arm64_native_lab",
    .blob_path_fmt = "/sys/kernel/debug/bpf_arm64_native_lab/blob%u",
    .relocs_path_fmt = nullptr,
    .map_ptr_path = "/sys/kernel/debug/bpf_arm64_native_lab/map_ptr",
    .map_value_ptr_path = "/sys/kernel/debug/bpf_arm64_native_lab/map_value_ptr",
    .arm_path = "/sys/kernel/debug/bpf_arm64_native_lab/arm",
    .sites_path = "/sys/kernel/debug/bpf_arm64_native_lab/sites",
    .chunk_bytes = 256,
};
#else
constexpr NativeLabTarget kNativeLabTarget = {
    .module_name = "bpf_x86_native_lab",
    .debugfs_dir = "/sys/kernel/debug/bpf_x86_native_lab",
    .blob_path_fmt = "/sys/kernel/debug/bpf_x86_native_lab/blob%u",
    .relocs_path_fmt = "/sys/kernel/debug/bpf_x86_native_lab/blob%u.relocs",
    .map_ptr_path = "/sys/kernel/debug/bpf_x86_native_lab/map_ptr",
    .map_value_ptr_path = "/sys/kernel/debug/bpf_x86_native_lab/map_value_ptr",
    .arm_path = "/sys/kernel/debug/bpf_x86_native_lab/arm",
    .sites_path = "/sys/kernel/debug/bpf_x86_native_lab/sites",
    .chunk_bytes = 128,
};
#endif

constexpr const char *kVmlinuxBtfPath = "/sys/kernel/btf/vmlinux";
constexpr const char *kDebugfsDir = "/sys/kernel/debug";
// BPF_F_NATIVE_IMAGE: the JIT emits the image this task armed in place of B.
constexpr uint32_t kBpfFNativeImage = 1U << 8;
constexpr uint32_t kMaxBlobs = 2048;

class NativeLabUploadLock {
public:
    NativeLabUploadLock()
    {
        fd_ = open("/tmp/bpfrejit-native-loader-upload.lock",
                   O_RDWR | O_CREAT | O_CLOEXEC, 0600);
        if (fd_ < 0) {
            fail("open native_lab upload lock: " + std::string(std::strerror(errno)));
        }
        while (flock(fd_, LOCK_EX) != 0) {
            if (errno == EINTR) {
                continue;
            }
            const int saved_errno = errno;
            close(fd_);
            fd_ = -1;
            fail("lock native_lab upload lock: " + std::string(std::strerror(saved_errno)));
        }
    }

    NativeLabUploadLock(const NativeLabUploadLock &) = delete;
    NativeLabUploadLock &operator=(const NativeLabUploadLock &) = delete;

    ~NativeLabUploadLock()
    {
        if (fd_ >= 0) {
            flock(fd_, LOCK_UN);
            close(fd_);
        }
    }

private:
    int fd_ = -1;
};

/* Stage 2 helpers that native-link can lower. The loader passes explicit
 * helper/map targets into native-link; unsupported or missing symbols fail
 * before the native stub is loaded. */
struct SupportedHelper {
    int id;
    const char *symbol;
};

constexpr SupportedHelper kSupportedHelpers[] = {
    {BPF_FUNC_probe_read, "bpf_probe_read_compat"},
    {BPF_FUNC_probe_read_str, "bpf_probe_read_compat_str"},
    {BPF_FUNC_trace_printk, "bpf_trace_printk"},
    {BPF_FUNC_ktime_get_ns, "bpf_ktime_get_ns"},
    {BPF_FUNC_ktime_get_boot_ns, "bpf_ktime_get_boot_ns"},
    {BPF_FUNC_get_current_pid_tgid, "bpf_get_current_pid_tgid"},
    {BPF_FUNC_get_current_uid_gid, "bpf_get_current_uid_gid"},
    {BPF_FUNC_get_smp_processor_id, "bpf_get_smp_processor_id"},
    {BPF_FUNC_get_prandom_u32, "bpf_get_prandom_u32"},
    {BPF_FUNC_probe_read_kernel, "bpf_probe_read_kernel"},
    {BPF_FUNC_probe_read_user, "bpf_probe_read_user"},
    {BPF_FUNC_probe_write_user, "bpf_probe_write_user"},
    {BPF_FUNC_probe_read_kernel_str, "bpf_probe_read_kernel_str"},
    {BPF_FUNC_probe_read_user_str, "bpf_probe_read_user_str"},
    {BPF_FUNC_map_lookup_elem, "bpf_map_lookup_elem"},
    {BPF_FUNC_map_update_elem, "bpf_map_update_elem"},
    {BPF_FUNC_map_delete_elem, "bpf_map_delete_elem"},
    {BPF_FUNC_get_current_comm, "bpf_get_current_comm"},
    {BPF_FUNC_get_current_cgroup_id, "bpf_get_current_cgroup_id"},
    {BPF_FUNC_current_task_under_cgroup, "bpf_current_task_under_cgroup"},
    {BPF_FUNC_get_stackid, "bpf_get_stackid"},
    {BPF_FUNC_get_stack, "bpf_get_stack"},
    {BPF_FUNC_get_current_task, "bpf_get_current_task"},
    {BPF_FUNC_perf_event_output, "bpf_perf_event_output"},
    {BPF_FUNC_ringbuf_output, "bpf_ringbuf_output"},
    {BPF_FUNC_ringbuf_reserve, "bpf_ringbuf_reserve"},
    {BPF_FUNC_ringbuf_submit, "bpf_ringbuf_submit"},
    {BPF_FUNC_ringbuf_discard, "bpf_ringbuf_discard"},
    {BPF_FUNC_ringbuf_query, "bpf_ringbuf_query"},
    {BPF_FUNC_xdp_adjust_meta, "bpf_xdp_adjust_meta"},
    {BPF_FUNC_xdp_adjust_head, "bpf_xdp_adjust_head"},
    {BPF_FUNC_xdp_adjust_tail, "bpf_xdp_adjust_tail"},
    {BPF_FUNC_xdp_get_buff_len, "bpf_xdp_get_buff_len"},
    {BPF_FUNC_xdp_load_bytes, "bpf_xdp_load_bytes"},
    {BPF_FUNC_xdp_store_bytes, "bpf_xdp_store_bytes"},
    {BPF_FUNC_skb_store_bytes, "bpf_skb_store_bytes"},
    {BPF_FUNC_l3_csum_replace, "bpf_l3_csum_replace"},
    {BPF_FUNC_l4_csum_replace, "bpf_l4_csum_replace"},
    {BPF_FUNC_clone_redirect, "bpf_clone_redirect"},
    {BPF_FUNC_get_cgroup_classid, "bpf_get_cgroup_classid"},
    {BPF_FUNC_skb_vlan_push, "bpf_skb_vlan_push"},
    {BPF_FUNC_skb_vlan_pop, "bpf_skb_vlan_pop"},
    {BPF_FUNC_skb_get_tunnel_key, "bpf_skb_get_tunnel_key"},
    {BPF_FUNC_skb_set_tunnel_key, "bpf_skb_set_tunnel_key"},
    {BPF_FUNC_redirect, "bpf_redirect"},
    {BPF_FUNC_get_route_realm, "bpf_get_route_realm"},
    {BPF_FUNC_skb_load_bytes, "bpf_skb_load_bytes"},
    {BPF_FUNC_skb_load_bytes_relative, "bpf_skb_load_bytes_relative"},
    {BPF_FUNC_csum_diff, "bpf_csum_diff"},
    {BPF_FUNC_skb_get_tunnel_opt, "bpf_skb_get_tunnel_opt"},
    {BPF_FUNC_skb_set_tunnel_opt, "bpf_skb_set_tunnel_opt"},
    {BPF_FUNC_skb_change_proto, "bpf_skb_change_proto"},
    {BPF_FUNC_skb_change_type, "bpf_skb_change_type"},
    {BPF_FUNC_skb_under_cgroup, "bpf_skb_under_cgroup"},
    {BPF_FUNC_get_hash_recalc, "bpf_get_hash_recalc"},
    {BPF_FUNC_skb_change_tail, "bpf_skb_change_tail"},
    {BPF_FUNC_skb_pull_data, "bpf_skb_pull_data"},
    {BPF_FUNC_csum_update, "bpf_csum_update"},
    {BPF_FUNC_set_hash_invalid, "bpf_set_hash_invalid"},
    {BPF_FUNC_skb_adjust_room, "bpf_skb_adjust_room"},
    {BPF_FUNC_get_numa_node_id, "bpf_get_numa_node_id"},
    {BPF_FUNC_skb_change_head, "bpf_skb_change_head"},
    {BPF_FUNC_get_socket_cookie, "bpf_get_socket_cookie"},
    {BPF_FUNC_get_socket_uid, "bpf_get_socket_uid"},
    {BPF_FUNC_sk_lookup_udp, "bpf_sk_lookup_udp"},
    {BPF_FUNC_sk_release, "bpf_sk_release"},
    {BPF_FUNC_map_push_elem, "bpf_map_push_elem"},
    {BPF_FUNC_map_pop_elem, "bpf_map_pop_elem"},
    {BPF_FUNC_sk_fullsock, "bpf_sk_fullsock"},
    {BPF_FUNC_override_return, "bpf_override_return"},
    {BPF_FUNC_send_signal, "bpf_send_signal"},
    {BPF_FUNC_seq_write, "bpf_seq_write"},
    {BPF_FUNC_copy_from_user, "bpf_copy_from_user"},
    {BPF_FUNC_jiffies64, "bpf_jiffies64"},
    {BPF_FUNC_sk_assign, "bpf_sk_assign"},
    {BPF_FUNC_get_current_task_btf, "bpf_get_current_task_btf"},
    {BPF_FUNC_ima_inode_hash, "bpf_ima_inode_hash"},
    {BPF_FUNC_get_func_ip, "bpf_get_func_ip"},
    {BPF_FUNC_get_attach_cookie, "bpf_get_attach_cookie"},
    {BPF_FUNC_task_pt_regs, "bpf_task_pt_regs"},
    {BPF_FUNC_loop, "bpf_loop"},
    {BPF_FUNC_get_func_arg, "bpf_get_func_arg"},
    {BPF_FUNC_get_func_ret, "bpf_get_func_ret"},
    {BPF_FUNC_get_func_arg_cnt, "bpf_get_func_arg_cnt"},
    {BPF_FUNC_ima_file_hash, "bpf_ima_file_hash"},
    {BPF_FUNC_set_hash, "bpf_set_hash"},
    {BPF_FUNC_redirect_neigh, "bpf_redirect_neigh"},
    {BPF_FUNC_redirect_peer, "bpf_redirect_peer"},
};

constexpr const char *kRuntimeCallSymbols[] = {
    "memset",
    "memcpy",
    "memmove",
    // The C bodies of bpf_ktime_get_ns and bpf_jiffies64 in vendor/bpf/native-helpers.h.
    "ktime_get_mono_fast_ns",
    "jiffies_64",
};

constexpr const char *kTypedHelperSymbols[] = {
    "bpf_user_rnd_u32",
    "bpf_xdp_fib_lookup",
    "bpf_skb_fib_lookup",
    "bpf_xdp_redirect_map",
    "bpf_tc_skc_lookup_tcp",
    "bpf_xdp_skc_lookup_tcp",
    "bpf_skc_lookup_tcp",
    "bpf_tc_sk_lookup_udp",
    "bpf_xdp_sk_lookup_udp",
    "bpf_sock_addr_sk_lookup_udp",
    "bpf_sk_lookup_udp",
};

constexpr const char *kX86CpuNumberHelperKey = "__native_x86_cpu_number";
constexpr const char *kX86ThisCpuOffHelperKey = "__native_x86_this_cpu_off";
constexpr const char *kX86CurrentTaskHelperKey = "__native_x86_current_task";
constexpr const char *kX86BpfMapMaxEntriesOffsetKey =
    "__native_x86_bpf_map_max_entries_offset";
constexpr const char *kX86BpfArrayPtrsOffsetKey = "__native_x86_bpf_array_ptrs_offset";
constexpr const char *kX86BpfProgBpfFuncOffsetKey =
    "__native_x86_bpf_prog_bpf_func_offset";
constexpr const char *kX86TailCallOffsetKey = "__native_x86_tail_call_offset";
constexpr const char *kArm64ThreadInfoCpuOffsetHelperKey =
    "__native_arm64_thread_info_cpu_offset";
constexpr const char *kNativeLinkCacheDir = "/tmp/native_kernel_link_cache";
constexpr const char *kNativeLinkCacheVersion = "native-link-template-cache-v44";
constexpr const char *kHtabLookupElemSymbol = "__htab_map_lookup_elem";
constexpr const char *kArrayOfMapLookupElemSymbol = "array_of_map_lookup_elem";
constexpr const char *kHtabLruPercpuMapLookupElemSymbol =
    "htab_lru_percpu_map_lookup_elem";
constexpr const char *kTrieLookupElemSymbol = "trie_lookup_elem";
constexpr int kLibbpfCoreBadRelocPoison = 195896080; // 0xbad2310

#ifndef BPF_PSEUDO_KINSN_SIDECAR
#define BPF_PSEUDO_KINSN_SIDECAR 3
#endif
#ifndef BPF_PSEUDO_KINSN_CALL
#define BPF_PSEUDO_KINSN_CALL 4
#endif
#ifndef K_BPF_MAP_MAX_ENTRIES_OFFSET
#define K_BPF_MAP_MAX_ENTRIES_OFFSET 68u
#endif
#ifndef K_BPF_ARRAY_PTRS_OFFSET
#define K_BPF_ARRAY_PTRS_OFFSET K_BPF_ARRAY_VALUE_OFFSET
#endif
#ifndef K_BPF_PROG_BPF_FUNC_OFFSET
#define K_BPF_PROG_BPF_FUNC_OFFSET 72u
#endif

std::string read_first_line_required(const char *path);
const char *native_arch_name();

void ensure_debugfs_mounted()
{
    struct stat st = {};
    if (stat(kNativeLabTarget.debugfs_dir, &st) == 0 && S_ISDIR(st.st_mode)) {
        return;
    }
    (void)mount("none", kDebugfsDir, "debugfs", 0, nullptr);
}

uint64_t lookup_native_lab_ptr_by_fd(int map_fd,
                                     const char *path,
                                     const char *label)
{
    ensure_debugfs_mounted();
    int fd = open(path, O_RDWR | O_CLOEXEC);
    if (fd < 0) {
        fail(std::string("open ") + path + ": " + std::strerror(errno));
    }

    char request[32];
    int request_len = std::snprintf(request, sizeof(request), "%d\n", map_fd);
    if (request_len <= 0 || request_len >= static_cast<int>(sizeof(request))) {
        close(fd);
        fail(std::string("native_kernel: invalid map fd for ") + label + " query");
    }

    ssize_t written = write(fd, request, static_cast<size_t>(request_len));
    int saved = errno;
    if (written != request_len) {
        close(fd);
        fail(std::string("write ") + path + ": " + std::strerror(saved));
    }

    if (lseek(fd, 0, SEEK_SET) < 0) {
        saved = errno;
        close(fd);
        fail(std::string("lseek ") + path + ": " + std::strerror(saved));
    }

    char response[64] = {};
    ssize_t n = read(fd, response, sizeof(response) - 1);
    saved = errno;
    close(fd);
    if (n <= 0) {
        fail(std::string("read ") + path + ": " + std::strerror(saved));
    }
    response[n] = '\0';

    errno = 0;
    char *end = nullptr;
    unsigned long long value = std::strtoull(response, &end, 0);
    if (errno != 0 || end == response || value == 0) {
        fail(std::string("native_kernel: invalid ") + label + " response: " + response);
    }
    return static_cast<uint64_t>(value);
}

uint64_t lookup_kernel_map_ptr_by_fd(int map_fd)
{
    return lookup_native_lab_ptr_by_fd(
        map_fd, kNativeLabTarget.map_ptr_path, "map_ptr");
}

uint64_t lookup_kernel_map_value_ptr_by_fd(int map_fd)
{
    return lookup_native_lab_ptr_by_fd(
        map_fd, kNativeLabTarget.map_value_ptr_path, "map_value_ptr");
}

constexpr size_t kRelocRecordBytes = 16;
constexpr size_t kNativeLabRelocBytes = 5;
constexpr uint32_t kNativeLabRelocHelperCallRel32 = 1;

struct NativeLabReloc {
    uint32_t global_offset;
    uint64_t target;
};

struct NativeBlobChunk {
    size_t offset;
    size_t len;
};

uint32_t read_u32_le(const uint8_t *p)
{
    return static_cast<uint32_t>(p[0]) |
           (static_cast<uint32_t>(p[1]) << 8) |
           (static_cast<uint32_t>(p[2]) << 16) |
           (static_cast<uint32_t>(p[3]) << 24);
}

uint64_t read_u64_le(const uint8_t *p)
{
    uint64_t v = 0;
    for (unsigned i = 0; i < 8; i++) {
        v |= static_cast<uint64_t>(p[i]) << (i * 8);
    }
    return v;
}

void append_u32_le(std::vector<uint8_t> &out, uint32_t v)
{
    out.push_back(static_cast<uint8_t>(v & 0xff));
    out.push_back(static_cast<uint8_t>((v >> 8) & 0xff));
    out.push_back(static_cast<uint8_t>((v >> 16) & 0xff));
    out.push_back(static_cast<uint8_t>((v >> 24) & 0xff));
}

void append_u64_le(std::vector<uint8_t> &out, uint64_t v)
{
    for (unsigned i = 0; i < 8; i++) {
        out.push_back(static_cast<uint8_t>((v >> (i * 8)) & 0xff));
    }
}

std::vector<NativeLabReloc> parse_native_lab_relocs(const std::vector<uint8_t> &relocs,
                                                    size_t blob_size)
{
    if (relocs.empty()) {
        return {};
    }
    if (relocs.size() % kRelocRecordBytes != 0) {
        fail("native_lab reloc file size is not a multiple of 16 bytes");
    }

    std::vector<NativeLabReloc> out;
    out.reserve(relocs.size() / kRelocRecordBytes);
    for (size_t off = 0; off < relocs.size(); off += kRelocRecordBytes) {
        const uint32_t global_offset = read_u32_le(relocs.data() + off);
        const uint32_t kind = read_u32_le(relocs.data() + off + 4);
        const uint64_t target = read_u64_le(relocs.data() + off + 8);
        if (kind != kNativeLabRelocHelperCallRel32) {
            fail("native_lab reloc has unknown kind " + std::to_string(kind));
        }
        if (static_cast<size_t>(global_offset) + kNativeLabRelocBytes > blob_size) {
            fail("native_lab reloc call offset exceeds blob bounds");
        }
        out.push_back(NativeLabReloc{
            global_offset,
            target,
        });
    }
    return out;
}

std::vector<NativeBlobChunk> plan_blob_chunks(size_t blob_size,
                                              const std::vector<NativeLabReloc> &relocs)
{
    if (blob_size == 0) {
        fail("native blob is empty");
    }

    std::vector<NativeBlobChunk> chunks;
    size_t offset = 0;
    while (offset < blob_size) {
        size_t end = std::min(offset + kNativeLabTarget.chunk_bytes, blob_size);
        /* A helper-call reloc slot must fit inside one upload chunk. */
        for (const NativeLabReloc &reloc : relocs) {
            const size_t reloc_start = reloc.global_offset;
            const size_t reloc_end = reloc_start + kNativeLabRelocBytes;
            if (offset < reloc_start && reloc_start < end && end < reloc_end) {
                end = reloc_start;
            }
        }
        if (end == offset) {
            fail("native blob chunk planner made no progress at offset " +
                 std::to_string(offset));
        }
        chunks.push_back(NativeBlobChunk{offset, end - offset});
        offset = end;
    }
    if (chunks.size() > kMaxBlobs) {
        fail("native blob requires " + std::to_string(chunks.size()) +
             " chunks but module only supports " + std::to_string(kMaxBlobs));
    }
    return chunks;
}

void upload_reloc_chunk(const std::vector<uint8_t> &relocs, uint32_t chunk_id)
{
#if defined(__aarch64__)
    (void)relocs;
    (void)chunk_id;
    fail(std::string("native_lab relocs are not supported by module ")
         + kNativeLabTarget.module_name);
#else
    char path[160];
    snprintf(path, sizeof(path), kNativeLabTarget.relocs_path_fmt, chunk_id);
    int fd = open(path, O_WRONLY | O_TRUNC);
    if (fd < 0) {
        fail(std::string("open ") + path + ": " + std::strerror(errno));
    }
    ssize_t n = write(fd, relocs.data(), relocs.size());
    int saved = errno;
    close(fd);
    if (n != static_cast<ssize_t>(relocs.size())) {
        fail(std::string("write ") + path + ": " + std::strerror(saved));
    }
#endif
}

void upload_relocs(const std::vector<NativeLabReloc> &relocs,
                   const std::vector<NativeBlobChunk> &chunks)
{
    if (relocs.empty()) {
        return;
    }
    if (!kNativeLabTarget.relocs_path_fmt) {
        fail(std::string("native_lab relocs are not supported by module ")
             + kNativeLabTarget.module_name);
    }

    std::vector<std::vector<uint8_t>> by_chunk(chunks.size());
    for (const NativeLabReloc &reloc : relocs) {
        bool assigned = false;
        for (size_t chunk_id = 0; chunk_id < chunks.size(); chunk_id++) {
            const NativeBlobChunk &chunk = chunks[chunk_id];
            const size_t chunk_end = chunk.offset + chunk.len;
            const size_t reloc_start = reloc.global_offset;
            const size_t reloc_end = reloc_start + kNativeLabRelocBytes;
            if (reloc_start < chunk.offset || reloc_end > chunk_end) {
                continue;
            }
            const uint32_t local_offset =
                static_cast<uint32_t>(reloc_start - chunk.offset);
            append_u32_le(by_chunk[chunk_id], local_offset);
            append_u32_le(by_chunk[chunk_id], kNativeLabRelocHelperCallRel32);
            append_u64_le(by_chunk[chunk_id], reloc.target);
            assigned = true;
            break;
        }
        if (!assigned) {
            fail("native_lab reloc at offset " +
                 std::to_string(reloc.global_offset) +
                 " crosses planned blob chunks");
        }
    }

    for (uint32_t i = 0; i < chunks.size(); i++) {
        if (!by_chunk[i].empty()) {
            upload_reloc_chunk(by_chunk[i], i);
        }
    }
}

void upload_blob(const std::vector<uint8_t> &blob,
                 const std::vector<NativeBlobChunk> &chunks)
{
    if (blob.empty()) {
        fail("native blob is empty");
    }
    for (uint32_t i = 0; i < chunks.size(); i++) {
        const NativeBlobChunk &chunk = chunks[i];
        if (chunk.len == 0 || chunk.len > kNativeLabTarget.chunk_bytes ||
            chunk.offset + chunk.len > blob.size()) {
            fail("native blob chunk has invalid bounds");
        }
        char path[128];
        snprintf(path, sizeof(path), kNativeLabTarget.blob_path_fmt, i);
        int fd = open(path, O_WRONLY | O_TRUNC);
        if (fd < 0) {
            fail(std::string("open ") + path + ": " + std::strerror(errno));
        }
        ssize_t n = write(fd, blob.data() + chunk.offset, chunk.len);
        int saved = errno;
        close(fd);
        if (n != static_cast<ssize_t>(chunk.len)) {
            fail(std::string("write ") + path + ": " + std::strerror(saved));
        }
    }
}

// The module arms the uploaded chunks for this task; the next native-flagged
// BPF_PROG_LOAD from this thread binds them (BPF_F_NATIVE_IMAGE).
void arm_native_image(uint32_t callee_saved_mask)
{
    if (callee_saved_mask > 0xf) {
        fail("native_kernel callee-saved mask exceeds 4 bits");
    }
    int fd = open(kNativeLabTarget.arm_path, O_WRONLY);
    if (fd < 0) {
        fail(std::string("open ") + kNativeLabTarget.arm_path + ": " + std::strerror(errno));
    }
    const std::string text = std::to_string(callee_saved_mask);
    ssize_t n = write(fd, text.data(), text.size());
    int saved = errno;
    close(fd);
    if (n != static_cast<ssize_t>(text.size())) {
        fail(std::string("write ") + kNativeLabTarget.arm_path + ": " + std::strerror(saved));
    }
}

struct StubLoadAttrs {
    uint32_t expected_attach_type = 0;
    uint32_t attach_btf_id = 0;
    uint32_t attach_btf_obj_id = 0;
    uint32_t attach_prog_id = 0;
};

int open_btf_fd_by_id_required(uint32_t id, const char *field_name)
{
    if (id == 0) {
        return -1;
    }
    int fd = bpf_btf_get_fd_by_id(id);
    if (fd < 0) {
        fail(std::string(field_name) + " BTF id " + std::to_string(id)
             + " cannot be opened: " + std::strerror(errno));
    }
    return fd;
}

int open_prog_fd_by_id_required(uint32_t id, const char *field_name)
{
    if (id == 0) {
        return -1;
    }
    int fd = bpf_prog_get_fd_by_id(id);
    if (fd < 0) {
        fail(std::string(field_name) + " prog id " + std::to_string(id)
             + " cannot be opened: " + std::strerror(errno));
    }
    return fd;
}

int bpf_prog_load_native_stub_raw(uint32_t prog_type_value,
                                  const StubLoadAttrs &attrs,
                                  int attach_prog_fd,
                                  int attach_btf_obj_fd,
                                  const std::string &prog_name,
                                  const std::vector<bpf_insn> &insns,
                                  const std::vector<int> &fd_array,
                                  std::vector<char> &verifier_log,
                                  uint32_t &log_true_size)
{
    union bpf_attr attr = {};
    constexpr const char kDefaultName[] = "native_lab_stub";
    constexpr const char kLicense[] = "GPL";
    const char *name_data = prog_name.empty() ? kDefaultName : prog_name.data();
    const size_t name_size = prog_name.empty()
        ? strlen(kDefaultName)
        : prog_name.size();

    attr.prog_type = prog_type_value;
    attr.prog_flags = kBpfFNativeImage;
    attr.expected_attach_type = attrs.expected_attach_type;
    attr.attach_btf_id = attrs.attach_btf_id;
    if (attach_prog_fd >= 0) {
        attr.attach_prog_fd = static_cast<uint32_t>(attach_prog_fd);
    } else if (attach_btf_obj_fd >= 0) {
        attr.attach_btf_obj_fd = static_cast<uint32_t>(attach_btf_obj_fd);
    }
    std::memcpy(attr.prog_name,
                name_data,
                std::min(name_size, sizeof(attr.prog_name) - 1));
    attr.license = ptr_to_u64(kLicense);
    attr.insns = ptr_to_u64(insns.data());
    attr.insn_cnt = static_cast<uint32_t>(insns.size());
    attr.fd_array = ptr_to_u64(fd_array.data());
    attr.fd_array_cnt = static_cast<uint32_t>(fd_array.size());
    attr.log_level = 2;
    attr.log_size = static_cast<uint32_t>(verifier_log.size());
    attr.log_buf = ptr_to_u64(verifier_log.data());

    const unsigned int attr_size =
        static_cast<unsigned int>(offsetof(union bpf_attr, keyring_id) +
                                  sizeof(attr.keyring_id));
    for (int attempt = 0; attempt < 5; attempt++) {
        const long rc = syscall(SYS_bpf, BPF_PROG_LOAD, &attr, attr_size);
        if (rc >= 0) {
            log_true_size = attr.log_true_size;
            return static_cast<int>(rc);
        }
        if (errno != EAGAIN) {
            break;
        }
    }
    log_true_size = attr.log_true_size;
    return -errno;
}

int load_stub_prog(uint32_t prog_type_value,
                   const StubLoadAttrs &attrs,
                   bool tail_call_reachable,
                   const std::string &prog_name,
                   const std::vector<int> &map_ref_fds)
{
    ScopedFd tail_call_map_fd;
    if (tail_call_reachable) {
        LIBBPF_OPTS(bpf_map_create_opts, map_opts);
        int fd = bpf_map_create(BPF_MAP_TYPE_PROG_ARRAY,
                                "native_tail_call_probe",
                                sizeof(uint32_t),
                                sizeof(uint32_t),
                                1,
                                &map_opts);
        if (fd < 0) {
            fail("bpf_map_create native tail-call probe map: "
                 + std::string(std::strerror(errno)));
        }
        tail_call_map_fd.fd = fd;
    }

    // B: r0 = 0; exit, plus a tail-call site when P tail-calls, so the
    // verifier gives B the tail-call frame. The JIT emits P in place of B.
    std::vector<bpf_insn> insns;
    insns.reserve(tail_call_reachable ? 8 : 2);
    insns.push_back(bpf_insn{
        .code = BPF_ALU64 | BPF_MOV | BPF_K,
        .dst_reg = BPF_REG_0,
        .src_reg = 0,
        .off = 0,
        .imm = 0,
    });
    if (tail_call_reachable) {
        insns.push_back(bpf_insn{
            .code = BPF_JMP | BPF_JNE | BPF_K,
            .dst_reg = BPF_REG_0,
            .src_reg = 0,
            .off = 1,
            .imm = 0,
        });
    }
    insns.push_back(bpf_insn{
        .code = BPF_JMP | BPF_EXIT, .dst_reg = 0, .src_reg = 0, .off = 0, .imm = 0,
    });
    if (tail_call_reachable) {
        insns.push_back(bpf_insn{
            .code = BPF_LD | BPF_DW | BPF_IMM,
            .dst_reg = BPF_REG_2,
            .src_reg = BPF_PSEUDO_MAP_FD,
            .off = 0,
            .imm = tail_call_map_fd.get(),
        });
        insns.push_back(bpf_insn{
            .code = 0, .dst_reg = 0, .src_reg = 0, .off = 0, .imm = 0,
        });
        insns.push_back(bpf_insn{
            .code = BPF_ALU64 | BPF_MOV | BPF_K,
            .dst_reg = BPF_REG_3,
            .src_reg = 0,
            .off = 0,
            .imm = 0,
        });
        insns.push_back(bpf_insn{
            .code = BPF_JMP | BPF_CALL,
            .dst_reg = 0,
            .src_reg = 0,
            .off = 0,
            .imm = BPF_FUNC_tail_call,
        });
        insns.push_back(bpf_insn{
            .code = BPF_JMP | BPF_EXIT, .dst_reg = 0, .src_reg = 0, .off = 0, .imm = 0,
        });
    }

    // Retained map fds are bound via fd_array_cnt, so map retention has no
    // runtime BPF instruction cost.
    std::vector<int> fd_array;
    fd_array.reserve(map_ref_fds.size());
    for (int fd : map_ref_fds) {
        if (fd < 0) {
            fail("native_kernel retained map ref has invalid fd");
        }
        fd_array.push_back(fd);
    }
    if (fd_array.size() > std::numeric_limits<uint32_t>::max()) {
        fail("native_kernel fd_array too large");
    }
    ScopedFd attach_btf_obj_fd(open_btf_fd_by_id_required(
        attrs.attach_btf_obj_id, "attach_btf_obj_id"));
    ScopedFd attach_prog_fd(open_prog_fd_by_id_required(
        attrs.attach_prog_id, "attach_prog_id"));

    std::vector<char> verifier_log(256 * 1024, '\0');
    uint32_t log_true_size = 0;
    int fd = bpf_prog_load_native_stub_raw(
        prog_type_value, attrs, attach_prog_fd.get(), attach_btf_obj_fd.get(),
        prog_name, insns, fd_array, verifier_log, log_true_size);
    if (fd < 0) {
        std::string message = std::string("BPF_PROG_LOAD native_lab stub: ")
            + libbpf_error_string(fd);
        message += "\nstub fd_array_cnt=" + std::to_string(fd_array.size())
            + " fd_array=";
        for (size_t i = 0; i < fd_array.size(); i++) {
            if (i != 0) {
                message += ",";
            }
            message += std::to_string(i) + ":" + std::to_string(fd_array[i]);
        }
        message += "\nstub insns=";
        for (size_t i = 0; i < insns.size(); i++) {
            if (i != 0) {
                message += ";";
            }
            const bpf_insn &insn = insns[i];
            message += std::to_string(i)
                + ":code=" + std::to_string(insn.code)
                + ",dst=" + std::to_string(insn.dst_reg)
                + ",src=" + std::to_string(insn.src_reg)
                + ",off=" + std::to_string(insn.off)
                + ",imm=" + std::to_string(insn.imm);
        }
        size_t log_size = log_true_size != 0
            ? std::min<size_t>(log_true_size, verifier_log.size())
            : strnlen(verifier_log.data(), verifier_log.size());
        while (log_size > 0 && verifier_log[log_size - 1] == '\0') {
            log_size--;
        }
        if (log_size != 0) {
            constexpr size_t kMaxVerifierLogTail = 8192;
            const size_t start = log_size > kMaxVerifierLogTail
                ? log_size - kMaxVerifierLogTail
                : 0;
            message += "\nverifier log tail:\n";
            message.append(verifier_log.data() + start, log_size - start);
        }
        message += native_lab_kernel_log_tail();
        fail(message);
    }
    return fd;
}

void hash_file_contents(Hash64 &hash,
                        const std::filesystem::path &path,
                        const std::string &label)
{
    hash.add_string(label);
    hash.add_string(path.string());
    auto bytes = read_binary_file(path);
    hash.add_bytes(bytes.data(), bytes.size());
}

void hash_file_identity(Hash64 &hash,
                        const std::filesystem::path &path,
                        const std::string &label)
{
    std::error_code ec;
    const auto size = std::filesystem::file_size(path, ec);
    if (ec) {
        fail("stat native-link cache input " + path.string() + ": " + ec.message());
    }
    const auto mtime = std::filesystem::last_write_time(path, ec);
    if (ec) {
        fail("mtime native-link cache input " + path.string() + ": " + ec.message());
    }
    hash.add_string(label);
    hash.add_string(path.string());
    hash.add_u64(size);
    hash.add_u64(static_cast<uint64_t>(mtime.time_since_epoch().count()));
}

struct MapPatchSite {
    std::string name;
    size_t offset = 0;
};

uint64_t parse_decimal_u64(const std::string &text, const std::string &context)
{
    errno = 0;
    char *end = nullptr;
    unsigned long long value = std::strtoull(text.c_str(), &end, 10);
    if (errno != 0 || end == text.c_str() || *end != '\0') {
        fail("parse " + context + ": " + text);
    }
    return static_cast<uint64_t>(value);
}

std::vector<MapPatchSite> read_map_patch_file(const std::filesystem::path &path)
{
    std::ifstream f(path);
    if (!f) {
        fail("read native map patch file: " + path.string());
    }
    std::vector<MapPatchSite> patches;
    std::string line;
    uint64_t line_no = 0;
    while (std::getline(f, line)) {
        line_no++;
        if (line.empty()) {
            continue;
        }
        const size_t tab = line.find('\t');
        if (tab == std::string::npos || line.find('\t', tab + 1) != std::string::npos) {
            fail("invalid native map patch line " + std::to_string(line_no)
                 + " in " + path.string());
        }
        MapPatchSite site;
        site.name = line.substr(0, tab);
        if (site.name.empty()) {
            fail("empty native map patch name in " + path.string());
        }
        const uint64_t offset =
            parse_decimal_u64(line.substr(tab + 1), "native map patch offset");
        if (offset > static_cast<uint64_t>(std::numeric_limits<size_t>::max())) {
            fail("native map patch offset exceeds size_t");
        }
        site.offset = static_cast<size_t>(offset);
        patches.push_back(std::move(site));
    }
    return patches;
}

// load_site lines become packed {u32 offset, u16 insn_len, u16 destination}
// records, the module's sites format.
uint32_t read_link_abi_file(const std::filesystem::path &path,
                            std::vector<uint8_t> *load_sites = nullptr)
{
    if (load_sites) {
        load_sites->clear();
    }
    std::ifstream f(path);
    if (!f) {
        fail("read native-link ABI file: " + path.string());
    }
    bool seen_version = false;
    bool seen_mask = false;
    uint64_t mask = 0;
    std::string line;
    uint64_t line_no = 0;
    while (std::getline(f, line)) {
        line_no++;
        if (line.empty()) {
            continue;
        }
        const size_t tab = line.find('\t');
        if (tab == std::string::npos || line.find('\t', tab + 1) != std::string::npos) {
            fail("invalid native-link ABI line " + std::to_string(line_no)
                 + " in " + path.string());
        }
        const std::string key = line.substr(0, tab);
        const std::string value = line.substr(tab + 1);
        if (key == "version") {
            if (value != "native-link-abi-v2") {
                fail("unsupported native-link ABI version in " + path.string()
                     + ": " + value);
            }
            seen_version = true;
        } else if (key == "callee_saved_mask") {
            mask = parse_decimal_u64(value, "native-link callee-saved mask");
            if (mask > 0xf) {
                fail("native-link callee-saved mask exceeds 4 bits");
            }
            seen_mask = true;
        } else if (key == "load_site") {
            unsigned offset = 0, insn_len = 0, destination = 0;
            if (std::sscanf(value.c_str(), "%u,%u,%u", &offset, &insn_len, &destination) != 3 ||
                insn_len > 15 || destination > 0xffff) {
                fail("invalid native-link load_site in " + path.string() + ": " + value);
            }
            if (load_sites) {
                const uint32_t off = offset;
                const uint16_t len = static_cast<uint16_t>(insn_len);
                const uint16_t dst = static_cast<uint16_t>(destination);
                const auto *b = reinterpret_cast<const uint8_t *>(&off);
                load_sites->insert(load_sites->end(), b, b + 4);
                b = reinterpret_cast<const uint8_t *>(&len);
                load_sites->insert(load_sites->end(), b, b + 2);
                b = reinterpret_cast<const uint8_t *>(&dst);
                load_sites->insert(load_sites->end(), b, b + 2);
            }
        } else {
            fail("unknown native-link ABI key in " + path.string() + ": " + key);
        }
    }
    if (!seen_version || !seen_mask) {
        fail("native-link ABI file missing required keys: " + path.string());
    }
    return static_cast<uint32_t>(mask);
}

void patch_map_literals(std::vector<uint8_t> &blob,
                        const std::vector<MapPatchSite> &patches,
                        const std::unordered_map<std::string, uint64_t> &map_addrs)
{
    for (const auto &patch : patches) {
        if (patch.offset + sizeof(uint64_t) > blob.size()) {
            fail("native map patch offset exceeds blob bounds for " + patch.name);
        }
        auto it = map_addrs.find(patch.name);
        if (it == map_addrs.end()) {
            fail("native map patch references unknown map " + patch.name);
        }
        uint64_t value = it->second;
        for (unsigned i = 0; i < 8; i++) {
            blob[patch.offset + i] = static_cast<uint8_t>((value >> (i * 8)) & 0xff);
        }
    }
}

std::vector<uint32_t> collect_relocated_map_ids(
    const std::vector<MapPatchSite> &patches,
    const std::unordered_map<std::string, uint32_t> &map_addr_ids)
{
    std::vector<uint32_t> ids;
    std::unordered_set<uint32_t> seen;
    for (const auto &patch : patches) {
        auto it = map_addr_ids.find(patch.name);
        if (it == map_addr_ids.end() || it->second == 0) {
            continue;
        }
        if (seen.insert(it->second).second) {
            ids.push_back(it->second);
        }
    }
    return ids;
}

std::string read_first_line_required(const char *path)
{
    FILE *f = std::fopen(path, "re");
    if (!f) {
        fail("open " + std::string(path) + ": " + std::strerror(errno));
    }
    char line[256];
    if (!std::fgets(line, sizeof(line), f)) {
        int saved_errno = errno;
        std::fclose(f);
        fail("read " + std::string(path) + ": " + std::strerror(saved_errno));
    }
    std::fclose(f);
    line[strcspn(line, "\r\n")] = '\0';
    return line;
}

const char *native_arch_name()
{
#if defined(__aarch64__)
    return "arm64";
#else
    return "x86_64";
#endif
}

const char *helper_symbol_for_id(int helper_id);

const std::unordered_map<std::string, uint64_t> &kallsyms_table()
{
    static std::unordered_map<std::string, uint64_t> table;
    if (!table.empty()) {
        return table;
    }

    std::vector<const char *> wanted;
#if defined(__x86_64__)
    wanted.push_back("cpu_number");
    wanted.push_back("current_task");
    wanted.push_back("this_cpu_off");
#endif
    for (const auto &helper : kSupportedHelpers) {
        wanted.push_back(helper.symbol);
    }
    for (const char *symbol : kTypedHelperSymbols) {
        wanted.push_back(symbol);
    }
    for (const char *symbol : kRuntimeCallSymbols) {
        wanted.push_back(symbol);
    }
    wanted.push_back(kHtabLookupElemSymbol);
    wanted.push_back(kArrayOfMapLookupElemSymbol);
    wanted.push_back(kHtabLruPercpuMapLookupElemSymbol);
    wanted.push_back(kTrieLookupElemSymbol);
    const size_t wanted_count = wanted.size();

    FILE *f = std::fopen("/proc/kallsyms", "re");
    if (!f) {
        fail("open /proc/kallsyms: " + std::string(std::strerror(errno)));
    }
    char line[512];
    while (std::fgets(line, sizeof(line), f)) {
        char addr_text[32] = {};
        char type = '\0';
        char name[256] = {};
        if (std::sscanf(line, "%31s %c %255s", addr_text, &type, name) != 3) {
            continue;
        }
        (void)type;
        if (starts_with(name, "kprog_htab_elem_k")) {
            table.emplace(name, std::strtoull(addr_text, nullptr, 16));
        }
        for (size_t i = 0; i < wanted_count; i++) {
            if (std::strcmp(name, wanted[i]) != 0 || table.count(wanted[i])) {
                continue;
            }
            uint64_t addr = std::strtoull(addr_text, nullptr, 16);
            table.emplace(wanted[i], addr);
            break;
        }
    }
    std::fclose(f);
    return table;
}

/* Look up kernel symbols that the current helper, map and per-cpu lowerings
 * still need. */
uint64_t kallsyms_lookup(const std::string &name)
{
    const auto &table = kallsyms_table();
    auto it = table.find(name);
    if (it != table.end()) {
        return it->second;
    }
    return 0;
}

uint64_t helper_kernel_addr(int helper_id)
{
    const char *symbol = helper_symbol_for_id(helper_id);
    if (!symbol) {
        return 0;
    }
    return kallsyms_lookup(symbol);
}

uint64_t htab_lookup_elem_kernel_addr(uint32_t key_size)
{
    // MAX_BPF_STACK: one application-independent range on both architectures.
    if (key_size >= 1 && key_size <= 512) {
        uint64_t specialized = kallsyms_lookup("kprog_htab_elem_k" + std::to_string(key_size));
        if (specialized != 0) {
            return specialized;
        }
    }
    uint64_t addr = kallsyms_lookup(kHtabLookupElemSymbol);
    if (addr == 0) {
        fail(std::string("native_kernel: ") + kHtabLookupElemSymbol +
             " is missing from /proc/kallsyms");
    }
    return addr;
}

uint64_t array_of_map_lookup_elem_kernel_addr()
{
    uint64_t addr = kallsyms_lookup(kArrayOfMapLookupElemSymbol);
    if (addr == 0) {
        fail(std::string("native_kernel: ") + kArrayOfMapLookupElemSymbol +
             " is missing from /proc/kallsyms");
    }
    return addr;
}

uint64_t trie_lookup_elem_kernel_addr()
{
    uint64_t addr = kallsyms_lookup(kTrieLookupElemSymbol);
    if (addr == 0) {
        fail(std::string("native_kernel: ") + kTrieLookupElemSymbol +
             " is missing from /proc/kallsyms");
    }
    return addr;
}

uint64_t htab_lru_percpu_map_lookup_elem_kernel_addr()
{
    uint64_t addr = kallsyms_lookup(kHtabLruPercpuMapLookupElemSymbol);
    if (addr == 0) {
        fail(std::string("native_kernel: ") + kHtabLruPercpuMapLookupElemSymbol +
             " is missing from /proc/kallsyms");
    }
    return addr;
}

struct BpfArrayOffsets {
    uint32_t value;
    uint32_t pptrs;
};

struct BpfHtabOffsets {
    uint32_t key;
    uint32_t lru_ref;
};

struct MapMeta {
    std::string name;
    int fd;
    uint32_t kernel_id;
    int type;
    uint32_t key_size;
    uint32_t value_size;
    uint32_t max_entries;
    uint64_t kernel_addr;
    uint64_t value_addr;
    uint32_t btf_id;
    uint32_t btf_value_type_id;
    /* A map found among the process's fds stays open while the load uses it. */
    std::shared_ptr<ScopedFd> held;
};

struct HelperAlias {
    int id;
    const char *link_name;
    const char *kernel_symbol;
};

bool map_matches_shape(const MapMeta &meta, const NativeMapShape &shape)
{
    if (shape.type >= 0 && meta.type != shape.type) {
        return false;
    }
    if (shape.key_size != 0 && meta.key_size != shape.key_size) {
        return false;
    }
    if (shape.value_size != 0 && meta.value_size != shape.value_size) {
        return false;
    }
    if (shape.max_entries != 0 && meta.max_entries != shape.max_entries) {
        return false;
    }
    return true;
}

bool map_info_matches_shape(const bpf_map_info &info, const NativeMapShape &shape)
{
    if (shape.type >= 0 && static_cast<int>(info.type) != shape.type) {
        return false;
    }
    if (shape.key_size != 0 && info.key_size != shape.key_size) {
        return false;
    }
    if (shape.value_size != 0 && info.value_size != shape.value_size) {
        return false;
    }
    if (shape.max_entries != 0 && info.max_entries != shape.max_entries) {
        return false;
    }
    return true;
}

bool fd_is_bpf_map(int fd)
{
    char fdpath[64];
    char link_target[64];
    std::snprintf(fdpath, sizeof(fdpath), "/proc/self/fd/%d", fd);
    ssize_t n = readlink(fdpath, link_target, sizeof(link_target) - 1);
    if (n <= 0) {
        return false;
    }
    link_target[n] = '\0';
    return std::strcmp(link_target, "anon_inode:bpf-map") == 0;
}

uint32_t roundup_pow2_mask(uint32_t max_entries)
{
    if (max_entries == 0) {
        fail("array map max_entries is zero");
    }
    uint64_t v = static_cast<uint64_t>(max_entries) - 1;
    v |= v >> 1;
    v |= v >> 2;
    v |= v >> 4;
    v |= v >> 8;
    v |= v >> 16;
    return static_cast<uint32_t>(v);
}

const char *helper_symbol_for_id(int helper_id)
{
    for (const auto &helper : kSupportedHelpers) {
        if (helper.id == helper_id) {
            return helper.symbol;
        }
    }
    return nullptr;
}

HelperAlias helper_alias_for_call(int helper_id, uint32_t prog_type)
{
    if (helper_id == BPF_FUNC_get_prandom_u32) {
        return HelperAlias{helper_id, "bpf_get_prandom_u32", "bpf_user_rnd_u32"};
    }
    if (helper_id == BPF_FUNC_fib_lookup) {
        if (prog_type == BPF_PROG_TYPE_XDP) {
            return HelperAlias{helper_id, "bpf_fib_lookup", "bpf_xdp_fib_lookup"};
        }
        if (prog_type == BPF_PROG_TYPE_SCHED_CLS ||
            prog_type == BPF_PROG_TYPE_SCHED_ACT) {
            return HelperAlias{helper_id, "bpf_fib_lookup", "bpf_skb_fib_lookup"};
        }
        return HelperAlias{helper_id, "bpf_fib_lookup", nullptr};
    }
    if (helper_id == BPF_FUNC_redirect_map) {
        if (prog_type == BPF_PROG_TYPE_XDP) {
            return HelperAlias{helper_id, "bpf_redirect_map", "bpf_xdp_redirect_map"};
        }
        return HelperAlias{helper_id, "bpf_redirect_map", nullptr};
    }
    if (helper_id == BPF_FUNC_skc_lookup_tcp) {
        if (prog_type == BPF_PROG_TYPE_XDP) {
            return HelperAlias{helper_id, "bpf_skc_lookup_tcp", "bpf_xdp_skc_lookup_tcp"};
        }
        if (prog_type == BPF_PROG_TYPE_SCHED_CLS ||
            prog_type == BPF_PROG_TYPE_SCHED_ACT) {
            return HelperAlias{helper_id, "bpf_skc_lookup_tcp", "bpf_tc_skc_lookup_tcp"};
        }
        return HelperAlias{helper_id, "bpf_skc_lookup_tcp", "bpf_skc_lookup_tcp"};
    }
    if (helper_id == BPF_FUNC_sk_lookup_udp) {
        if (prog_type == BPF_PROG_TYPE_XDP) {
            return HelperAlias{helper_id, "bpf_sk_lookup_udp", "bpf_xdp_sk_lookup_udp"};
        }
        if (prog_type == BPF_PROG_TYPE_SCHED_CLS ||
            prog_type == BPF_PROG_TYPE_SCHED_ACT) {
            return HelperAlias{helper_id, "bpf_sk_lookup_udp", "bpf_tc_sk_lookup_udp"};
        }
        if (prog_type == BPF_PROG_TYPE_CGROUP_SOCK_ADDR) {
            return HelperAlias{helper_id, "bpf_sk_lookup_udp", "bpf_sock_addr_sk_lookup_udp"};
        }
        return HelperAlias{helper_id, "bpf_sk_lookup_udp", "bpf_sk_lookup_udp"};
    }
    const char *symbol = helper_symbol_for_id(helper_id);
    return HelperAlias{helper_id, symbol, symbol};
}

std::optional<std::pair<std::string, uint64_t>>
contextual_helper_alias_if_available(int helper_id, uint32_t prog_type)
{
    const HelperAlias alias = helper_alias_for_call(helper_id, prog_type);
    if (!alias.link_name || !alias.kernel_symbol) {
        return std::nullopt;
    }
    const uint64_t addr = kallsyms_lookup(alias.kernel_symbol);
    if (addr == 0) {
        return std::nullopt;
    }
    return std::make_pair(std::string(alias.link_name), addr);
}

std::string load_prog_btf_symbol_name(int program_fd,
                                      const bpf_prog_info &base_info)
{
    char inferred_name[sizeof(base_info.name) + 1] = {};
    std::memcpy(inferred_name, base_info.name, sizeof(base_info.name));

    if (base_info.btf_id == 0 || base_info.nr_func_info == 0 ||
        base_info.func_info_rec_size < sizeof(bpf_func_info)) {
        if (inferred_name[0] == '\0') {
            fail("loaded BPF program has no name and no BTF func_info");
        }
        return inferred_name;
    }

    const uint64_t bytes =
        static_cast<uint64_t>(base_info.func_info_rec_size) *
        static_cast<uint64_t>(base_info.nr_func_info);
    if (bytes > static_cast<uint64_t>(std::numeric_limits<size_t>::max())) {
        fail("loaded BPF program func_info is too large");
    }
    std::vector<uint8_t> func_info(static_cast<size_t>(bytes));

    bpf_prog_info info = {};
    info.nr_func_info = base_info.nr_func_info;
    info.func_info_rec_size = base_info.func_info_rec_size;
    info.func_info = ptr_to_u64(func_info.data());
    __u32 info_len = sizeof(info);
    const int err = bpf_obj_get_info_by_fd(program_fd, &info, &info_len);
    if (err != 0) {
        fail("bpf_obj_get_info_by_fd (func_info) failed: " + libbpf_error_string(err));
    }
    if (info.nr_func_info == 0) {
        if (inferred_name[0] == '\0') {
            fail("loaded BPF program has empty func_info and no name");
        }
        return inferred_name;
    }

    btf *btf_obj = btf__load_from_kernel_by_id(base_info.btf_id);
    const long btf_err = libbpf_get_error(btf_obj);
    if (btf_err) {
        fail("btf__load_from_kernel_by_id(" + std::to_string(base_info.btf_id) +
             "): " + std::strerror(static_cast<int>(-btf_err)));
    }

    const size_t inferred_len = strnlen(inferred_name, sizeof(base_info.name));
    std::string matched_symbol;
    std::string first_symbol;
    for (uint32_t i = 0; i < info.nr_func_info; ++i) {
        bpf_func_info rec = {};
        const uint8_t *record = func_info.data() +
            static_cast<size_t>(i) * info.func_info_rec_size;
        std::memcpy(&rec, record, sizeof(rec));
        if (rec.type_id == 0) {
            continue;
        }

        const btf_type *type = btf__type_by_id(btf_obj, rec.type_id);
        if (!type || btf_kind(type) != BTF_KIND_FUNC) {
            continue;
        }
        const char *name = btf__name_by_offset(btf_obj, type->name_off);
        if (!name || !name[0]) {
            continue;
        }

        if (first_symbol.empty()) {
            first_symbol = name;
        }
        if (rec.insn_off == 0) {
            std::string entry_symbol = name;
            btf__free(btf_obj);
            return entry_symbol;
        }
        if (inferred_len > 0 && std::strncmp(name, inferred_name, inferred_len) == 0) {
            if (!matched_symbol.empty() && matched_symbol != name) {
                btf__free(btf_obj);
                fail("loaded BPF program truncated name '" + std::string(inferred_name) +
                     "' matches multiple BTF functions");
            }
            matched_symbol = name;
        }
    }

    if (!matched_symbol.empty()) {
        btf__free(btf_obj);
        return matched_symbol;
    }
    if (inferred_len > 0 && info.nr_func_info > 1) {
        btf__free(btf_obj);
        fail("loaded BPF program name '" + std::string(inferred_name) +
             "' does not match any BTF function");
    }
    if (first_symbol.empty()) {
        btf__free(btf_obj);
        if (inferred_name[0] == '\0') {
            fail("loaded BPF program func_info does not contain a named BTF_KIND_FUNC");
        }
        return inferred_name;
    }
    btf__free(btf_obj);
    return first_symbol;
}

std::vector<uint32_t> load_prog_map_ids(int program_fd, uint32_t count)
{
    if (count == 0) {
        return {};
    }
    std::vector<uint32_t> ids(count);
    bpf_prog_info info = {};
    info.nr_map_ids = count;
    info.map_ids = ptr_to_u64(ids.data());
    __u32 info_len = sizeof(info);
    const int err = bpf_obj_get_info_by_fd(program_fd, &info, &info_len);
    if (err != 0) {
        fail("bpf_obj_get_info_by_fd (map ids) failed: " + libbpf_error_string(err));
    }
    if (info.nr_map_ids > count) {
        fail("loaded BPF program map id list grew during metadata extraction");
    }
    ids.resize(info.nr_map_ids);
    return ids;
}

std::vector<uint32_t> load_prog_map_ids(int program_fd)
{
    const bpf_prog_info info = load_prog_info(program_fd);
    return load_prog_map_ids(program_fd, info.nr_map_ids);
}

void verify_loaded_prog_uses_maps(int program_fd,
                                  const std::vector<uint32_t> &expected_map_ids)
{
    std::unordered_set<uint32_t> expected;
    for (uint32_t id : expected_map_ids) {
        if (id != 0) {
            expected.insert(id);
        }
    }
    if (expected.empty()) {
        return;
    }

    const std::vector<uint32_t> actual_ids = load_prog_map_ids(program_fd);
    std::unordered_set<uint32_t> actual(actual_ids.begin(), actual_ids.end());
    std::vector<uint32_t> missing;
    for (uint32_t id : expected) {
        if (!actual.count(id)) {
            missing.push_back(id);
        }
    }
    if (missing.empty()) {
        return;
    }

    std::sort(missing.begin(), missing.end());
    std::ostringstream msg;
    msg << "native_loader: loaded native stub missing used_maps for relocated map id(s)";
    for (uint32_t id : missing) {
        msg << " " << id;
    }
    fail(msg.str());
}

bpf_map_info load_map_info(int map_fd)
{
    bpf_map_info info = {};
    __u32 info_len = sizeof(info);
    const int err = bpf_obj_get_info_by_fd(map_fd, &info, &info_len);
    if (err != 0) {
        fail("bpf_obj_get_info_by_fd (map info) failed: " + libbpf_error_string(err));
    }
    return info;
}

uint64_t lookup_array_value_addr_if_direct(const bpf_map_info &info, int map_fd)
{
    if (info.type != BPF_MAP_TYPE_ARRAY || info.max_entries != 1) {
        return 0;
    }
    return lookup_kernel_map_value_ptr_by_fd(map_fd);
}

MapMeta load_map_meta_from_fd(int map_fd)
{
    bpf_map_info info = load_map_info(map_fd);
    char name[sizeof(info.name) + 1] = {};
    std::memcpy(name, info.name, sizeof(info.name));
    if (name[0] == '\0') {
        fail("loaded BPF program references unnamed map fd " + std::to_string(map_fd));
    }
    return MapMeta{
        std::string(name),
        map_fd,
        info.id,
        static_cast<int>(info.type),
        info.key_size,
        info.value_size,
        info.max_entries,
        lookup_kernel_map_ptr_by_fd(map_fd),
        lookup_array_value_addr_if_direct(info, map_fd),
        info.btf_id,
        info.btf_value_type_id,
    };
}

template <typename Predicate>
std::vector<MapMeta> collect_open_process_maps(Predicate predicate)
{
    DIR *fd_dir = opendir("/proc/self/fd");
    if (!fd_dir) {
        fail("opendir /proc/self/fd: " + std::string(std::strerror(errno)));
    }

    std::vector<MapMeta> matches;
    struct dirent *de = nullptr;
    while ((de = readdir(fd_dir)) != nullptr) {
        if (de->d_name[0] < '0' || de->d_name[0] > '9') {
            continue;
        }
        int fd = std::atoi(de->d_name);
        if (fd < 0) {
            continue;
        }
        auto pinned_fd = std::make_shared<ScopedFd>(fcntl(fd, F_DUPFD_CLOEXEC, 0));
        if (pinned_fd->get() < 0) {
            const int saved = errno;
            if (saved == EBADF || saved == ENOENT) {
                continue;
            }
            closedir(fd_dir);
            fail("duplicate /proc/self/fd/" + std::to_string(fd) + " for map scan: " +
                 std::strerror(saved));
        }
        if (!fd_is_bpf_map(pinned_fd->get())) {
            continue;
        }
        bpf_map_info info = {};
        __u32 info_len = sizeof(info);
        const int info_err = bpf_obj_get_info_by_fd(pinned_fd->get(), &info, &info_len);
        if (info_err != 0) {
            closedir(fd_dir);
            fail("bpf_obj_get_info_by_fd (pinned process map) failed: " +
                 libbpf_error_string(info_err));
        }
        char map_name_buf[sizeof(info.name) + 1] = {};
        std::memcpy(map_name_buf, info.name, sizeof(info.name));
        std::string map_name(map_name_buf);
        if (map_name.empty() || !predicate(info, map_name)) {
            continue;
        }
        matches.push_back(MapMeta{
            std::move(map_name),
            fd,
            info.id,
            static_cast<int>(info.type),
            info.key_size,
            info.value_size,
            info.max_entries,
            lookup_kernel_map_ptr_by_fd(pinned_fd->get()),
            lookup_array_value_addr_if_direct(info, pinned_fd->get()),
            info.btf_id,
            info.btf_value_type_id,
            pinned_fd,
        });
    }
    closedir(fd_dir);
    return matches;
}

std::string bpf_obj_name_truncation(const std::string &name);

bool find_open_process_map_by_name(const std::string &name,
                                   const std::vector<NativeMapRule> &map_rules,
                                   MapMeta &out)
{
    const std::string truncated = bpf_obj_name_truncation(name);
    std::vector<MapMeta> matches =
        collect_open_process_maps([&](const bpf_map_info &, const std::string &map_name) {
            return map_name == truncated || map_name == name;
        });

    if (matches.empty()) {
        return false;
    }

    const NativeMapShape want_shape = expected_native_map_shape(map_rules, name);
    std::vector<MapMeta> shaped;
    for (const MapMeta &meta : matches) {
        if (!map_matches_shape(meta, want_shape)) {
            continue;
        }
        shaped.push_back(meta);
    }
    if (shaped.empty()) {
        return false;
    }

    if (shaped.size() > 1 && native_map_symbol_is_object_scoped(map_rules, name)) {
        out = *std::max_element(shaped.begin(), shaped.end(),
                                [](const MapMeta &a, const MapMeta &b) {
                                    return a.fd < b.fd;
                                });
        return true;
    }

    bool found = false;
    for (const MapMeta &meta : shaped) {
        if (found && out.kernel_addr != meta.kernel_addr) {
            return false;
        }
        out = meta;
        found = true;
    }
    return found;
}

bool find_open_process_array_data_map_by_name(const std::string &name,
                                              uint64_t min_value_size,
                                              MapMeta &out)
{
    const std::string truncated = bpf_obj_name_truncation(name);
    std::vector<MapMeta> matches =
        collect_open_process_maps([&](const bpf_map_info &info,
                                      const std::string &map_name) {
            return (map_name == truncated || map_name == name) &&
                   info.type == BPF_MAP_TYPE_ARRAY &&
                   info.key_size == 4 &&
                   info.max_entries == 1 &&
                   info.value_size >= min_value_size;
        });

    if (matches.empty()) {
        return false;
    }
    out = *std::max_element(matches.begin(), matches.end(),
                            [](const MapMeta &a, const MapMeta &b) {
                                return a.fd < b.fd;
                            });
    return true;
}

std::string read_text_file_limited(const std::filesystem::path &path, size_t limit)
{
    std::ifstream input(path, std::ios::binary);
    if (!input) {
        return {};
    }
    std::string out;
    out.resize(limit);
    input.read(out.data(), static_cast<std::streamsize>(out.size()));
    out.resize(static_cast<size_t>(input.gcount()));
    return out;
}

std::string format_command_limited(const std::vector<std::string> &argv, size_t limit)
{
    std::ostringstream out;
    size_t emitted = 0;
    for (size_t i = 0; i < argv.size(); ++i) {
        const std::string piece = (i == 0 ? "" : " ") + argv[i];
        if (emitted + piece.size() > limit) {
            out << " ... [" << (argv.size() - i) << " argv entries omitted]";
            break;
        }
        out << piece;
        emitted += piece.size();
    }
    return out.str();
}

std::vector<char *> environment_without_ld_preload()
{
    std::vector<char *> clean_env;
    for (char **env = environ; env && *env; ++env) {
        if (std::strncmp(*env, "LD_PRELOAD=", 11) != 0) {
            clean_env.push_back(*env);
        }
    }
    clean_env.push_back(nullptr);
    return clean_env;
}

/* Spawn the native-link binary with the supplied argv. Returns
 * subprocess exit code. */
int run_subprocess(const std::vector<std::string> &argv,
                   const std::filesystem::path &stderr_path)
{
    if (argv.empty()) return -1;
    std::vector<char *> raw;
    raw.reserve(argv.size() + 1);
    for (auto &s : argv) {
        raw.push_back(const_cast<char *>(s.c_str()));
    }
    raw.push_back(nullptr);
    std::vector<char *> clean_env = environment_without_ld_preload();

    pid_t pid = fork();
    if (pid < 0) return -1;
    if (pid == 0) {
        if (!stderr_path.empty()) {
            int fd = open(stderr_path.c_str(), O_WRONLY | O_CREAT | O_TRUNC, 0600);
            if (fd >= 0) {
                dup2(fd, STDERR_FILENO);
                dup2(fd, STDOUT_FILENO);
                if (fd != STDERR_FILENO && fd != STDOUT_FILENO) {
                    close(fd);
                }
            }
        }
        execve(raw[0], raw.data(), clean_env.data());
        std::fprintf(stderr, "execve %s failed: %s\n", raw[0], std::strerror(errno));
        _exit(127);
    }
    int status = 0;
    if (waitpid(pid, &status, 0) < 0) return -1;
    if (!WIFEXITED(status)) return -1;
    return WEXITSTATUS(status);
}

/* Path to the native-link binary. The runner invokes it via fork+exec.
 * Resolution order:
 *   1. `--native-kernel-linker` CLI override.
 *   2. `BPFREJIT_NATIVE_LINK_BINARY` env var.
 *   3. `/usr/local/bin/native-link` from the runtime image. */
std::filesystem::path native_link_binary(const std::filesystem::path &override_path)
{
    if (!override_path.empty()) {
        return override_path;
    }
    if (const char *e = std::getenv("BPFREJIT_NATIVE_LINK_BINARY")) {
        if (e[0] != '\0') {
            return e;
        }
    }
    const std::filesystem::path image_path = "/usr/local/bin/native-link";
    std::error_code ec;
    if (std::filesystem::exists(image_path, ec)) {
        return image_path;
    }
    fail("native_kernel: native-link not found; set BPFREJIT_NATIVE_LINK_BINARY or install /usr/local/bin/native-link");
}

/* Stage 2: given an ELF .native.o input, pass explicit helper/map metadata
 * into native-link. native-link owns machine-code lowering; the runner only
 * loads kernel facts and uploads the resulting blob + relocs. */
struct LinkerOutput {
    std::filesystem::path proof;
    std::filesystem::path blob;
    std::filesystem::path relocs;
    std::filesystem::path map_patches;
    std::filesystem::path abi;
};

struct NativeLinkArgs {
    std::filesystem::path linker;
    struct NameAddr {
        std::string name;
        uint64_t addr = 0;
    };
    struct LookupSite {
        std::string kind;
        uint64_t target_addr = 0;
        uint32_t key_offset = 0;
        uint32_t max_entries = 0;
        uint32_t elem_size = 0;
        uint32_t index_mask = 0;
        uint32_t value_offset = 0;
        uint64_t percpu_base_addr = 0;
        std::string map_name;
    };
    struct LookupMap {
        std::string name;
        LookupSite site;
    };
    struct UpdateSite {
        std::string kind;
        uint64_t target_addr = 0;
        uint32_t max_entries = 0;
        uint32_t elem_size = 0;
        uint32_t value_size = 0;
        uint32_t value_offset = 0;
        uint64_t percpu_base_addr = 0;
    };
    std::vector<NameAddr> helpers;
    std::vector<NameAddr> maps;
    std::vector<LookupSite> lookup_sites;
    std::vector<LookupMap> lookup_maps;
    std::vector<UpdateSite> update_sites;
    struct ConstValue {
        std::string name;
        std::string hex;
    };
    std::vector<ConstValue> const_values;
};

struct LinkedBlob {
    std::vector<uint8_t> blob;
    std::vector<uint8_t> relocs;
    uint64_t cache_lookup_ns = 0;
    uint64_t native_link_exec_ns = 0;
    uint64_t native_link_read_ns = 0;
    uint64_t map_patch_ns = 0;
    uint32_t callee_saved_mask = 0;
    std::vector<uint32_t> relocated_map_ids;
    std::vector<uint8_t> load_sites;
    std::vector<std::string> map_symbols;
    std::filesystem::path linker;
    std::filesystem::path proof_object_path;
};

struct CompanionLoad {
    // The function the kernel calls for each helper ID of this program (its type's
    // get_func_proto): bpf_get_socket_cookie of a sock_addr program is the _sock_addr one.
    std::vector<std::pair<std::string, uint64_t>> context_helpers;
    uint64_t map_ptr_extract_ns = 0;
    uint64_t lookup_spec_ns = 0;
    uint64_t source_bytecode_bytes = 0;
    bool has_tail_call = false;
    std::unordered_map<std::string, uint64_t> map_addrs;
    std::unordered_map<std::string, uint32_t> map_addr_ids;
    /* Bytes of the data symbols whose map is read-only to programs and frozen, by symbol name. */
    std::map<std::string, std::string> const_values;
    std::unordered_map<std::string, std::string> native_map_symbols;
    std::unordered_map<std::string, MapMeta> exact_map_addrs;
    std::unordered_set<std::string> ambiguous_exact_maps;
    uint32_t prog_type = 0;
    std::vector<MapMeta> maps;
    std::vector<NativeMapRule> map_rules;
    /* Per-call-site spec for every `bpf_map_lookup_elem` invocation in
     * the entry program, listed in BPF-source order. Each entry is a
     * (target_kernel_address, key_offset) pair. native-link routes the
     * i-th `bpf_map_lookup_elem` call site to this entry; key_offset>0
     * additionally triggers a 9- or 11-byte post-call inline sequence
     * `test rax,rax; je; add rax, KEY_OFFSET` matching the kernel BPF
     * JIT's `map_gen_lookup` expansion.
     *
     * The pair is decided per-call from the map type discovered by
     * walking the program's BPF source bytecode (track r1's binding
     * through the most recent BPF_LD_IMM64 pseudo_map_fd) and the
     * per-kernel `struct htab_elem` offsets read from BTF. ARRAY and
     * PERCPU_ARRAY sites carry enough metadata for native-link to emit
     * the same bounds-check + pointer arithmetic shape that the kernel
     * JIT emits. Other map types stay on the plain helper until they get
     * their own concrete lowering. */
    struct LookupSite {
        enum class Kind {
            Call,
            Hash,
            LruHash,
            PerCpuHash,
            HashOfMaps,
            Array,
            PerCpuArray,
            ArrayOfMaps,
        } kind;
        uint64_t target_addr;
        uint32_t key_offset;
        uint32_t max_entries;
        uint32_t elem_size;
        uint32_t index_mask;
        uint32_t value_offset;
        uint64_t percpu_base_addr;
        std::string map_name;
    };
    std::vector<LookupSite> lookup_sites;
    struct UpdateSite {
        enum class Kind { Call, Array, PerCpuArray } kind;
        uint64_t target_addr;
        uint32_t max_entries;
        uint32_t elem_size;
        uint32_t value_size;
        uint32_t value_offset;
        uint64_t percpu_base_addr;
    };
    std::vector<UpdateSite> update_sites;
};

void add_exact_map_meta(CompanionLoad &load, const MapMeta &meta)
{
    const std::string truncated = bpf_obj_name_truncation(meta.name);
    const std::string keys[] = {meta.name, truncated};

    for (const std::string &key : keys) {
        if (key.empty() || load.ambiguous_exact_maps.count(key)) {
            continue;
        }
        auto it = load.exact_map_addrs.find(key);
        if (it == load.exact_map_addrs.end()) {
            load.exact_map_addrs.emplace(key, meta);
            continue;
        }
        if (it->second.kernel_addr != meta.kernel_addr) {
            load.exact_map_addrs.erase(key);
            load.ambiguous_exact_maps.insert(key);
        }
    }
}

const MapMeta *find_exact_map_meta(const CompanionLoad &load,
                                   const std::string &name)
{
    const NativeMapShape want_shape = expected_native_map_shape(load.map_rules, name);
    const std::string truncated = bpf_obj_name_truncation(name);
    const std::string keys[] = {name, truncated};

    for (const std::string &key : keys) {
        if (key.empty()) {
            continue;
        }
        if (load.ambiguous_exact_maps.count(key)) {
            continue;
        }
        auto it = load.exact_map_addrs.find(key);
        if (it != load.exact_map_addrs.end() && map_matches_shape(it->second, want_shape)) {
            return &it->second;
        }
    }
    return nullptr;
}

void add_map_meta(CompanionLoad &load, const MapMeta &meta)
{
    bool duplicate = false;
    for (const MapMeta &existing : load.maps) {
        if (existing.name == meta.name &&
            existing.kernel_addr == meta.kernel_addr) {
            duplicate = true;
            break;
        }
    }
    if (!duplicate) {
        load.maps.push_back(meta);
    }

    bool have = false;
    bool ambiguous = false;
    uint64_t addr = 0;
    for (const MapMeta &existing : load.maps) {
        if (existing.name != meta.name) {
            continue;
        }
        if (!have) {
            have = true;
            addr = existing.kernel_addr;
            continue;
        }
        if (addr != existing.kernel_addr) {
            ambiguous = true;
            break;
        }
    }

    if (ambiguous) {
        load.map_addrs.erase(meta.name);
        load.map_addr_ids.erase(meta.name);
        load.native_map_symbols.erase(meta.name);
    } else {
        load.map_addrs[meta.name] = meta.kernel_addr;
        load.map_addr_ids[meta.name] = meta.kernel_id;
        load.native_map_symbols[meta.name] = meta.name;
    }
}

void add_map_symbol_alias_meta(CompanionLoad &load,
                               const std::string &alias,
                               const MapMeta &meta)
{
    MapMeta alias_meta = meta;
    alias_meta.name = alias;

    auto existing = std::find_if(load.maps.begin(), load.maps.end(),
                                 [&](const MapMeta &m) {
                                     return m.name == alias;
                                 });
    if (existing != load.maps.end()) {
        if (existing->kernel_addr != meta.kernel_addr) {
            fail("native map symbol " + alias +
                 " resolves to multiple kernel addresses");
        }
    } else {
        load.maps.push_back(alias_meta);
    }
    load.map_addrs[alias] = meta.kernel_addr;
    load.map_addr_ids[alias] = meta.kernel_id;
    load.native_map_symbols[alias] = alias;
}

bool map_matches_native_symbol_rule(const NativeMapRule &rule,
                                    const std::string &symbol,
                                    const MapMeta &meta)
{
    return rule.native_symbol == symbol &&
           native_map_rule_matches(rule, meta.name) &&
           map_matches_shape(meta, rule.shape);
}

bool map_info_matches_native_symbol_rule(const NativeMapRule &rule,
                                         const std::string &symbol,
                                         const bpf_map_info &info,
                                         const std::string &map_name)
{
    return rule.native_symbol == symbol &&
           native_map_rule_matches(rule, map_name) &&
           map_info_matches_shape(info, rule.shape);
}

bool find_loaded_manifest_native_symbol_map(const CompanionLoad &load,
                                            const std::string &symbol,
                                            MapMeta &out)
{
    bool found = false;
    for (const NativeMapRule &rule : load.map_rules) {
        if (rule.native_symbol != symbol) {
            continue;
        }
        for (const MapMeta &meta : load.maps) {
            if (!map_matches_native_symbol_rule(rule, symbol, meta)) {
                continue;
            }
            if (found && out.kernel_addr != meta.kernel_addr) {
                fail("native map symbol " + symbol +
                     " matches multiple loaded maps through manifest");
            }
            out = meta;
            found = true;
        }
    }
    return found;
}

bool find_open_process_manifest_native_symbol_map(const CompanionLoad &load,
                                                  const std::string &symbol,
                                                  MapMeta &out)
{
    bool object_scoped = false;
    std::vector<MapMeta> matches =
        collect_open_process_maps([&](const bpf_map_info &info,
                                      const std::string &map_name) {
            for (const NativeMapRule &rule : load.map_rules) {
                if (!map_info_matches_native_symbol_rule(rule, symbol,
                                                         info, map_name)) {
                    continue;
                }
                object_scoped = object_scoped || rule.object_scoped;
                return true;
            }
            return false;
        });

    if (matches.empty()) {
        return false;
    }
    if (object_scoped && matches.size() > 1) {
        out = *std::max_element(matches.begin(), matches.end(),
                                [](const MapMeta &a, const MapMeta &b) {
                                    return a.fd < b.fd;
                                });
        return true;
    }

    bool found = false;
    for (const MapMeta &meta : matches) {
        if (found && out.kernel_addr != meta.kernel_addr) {
            fail("native map symbol " + symbol +
                 " matches multiple open process maps through manifest");
        }
        out = meta;
        found = true;
    }
    return found;
}

const MapMeta *find_singleton_array_data_map(const CompanionLoad &load,
                                             const std::string &section_name,
                                             uint64_t min_value_size)
{
    std::vector<const MapMeta *> matches;
    for (const MapMeta &meta : load.maps) {
        if (meta.type != BPF_MAP_TYPE_ARRAY ||
            meta.max_entries != 1 ||
            meta.value_size < min_value_size) {
            continue;
        }
        if (meta.name != section_name && !ends_with(meta.name, section_name)) {
            continue;
        }
        matches.push_back(&meta);
    }
    if (matches.empty()) {
        return nullptr;
    }
    const MapMeta *match = matches[0];
    for (const MapMeta *candidate : matches) {
        if (candidate->kernel_addr != match->kernel_addr) {
            fail("multiple ARRAY maps match native data section " + section_name +
                 ": " + match->name + " and " + candidate->name);
        }
        if (candidate->value_addr != match->value_addr) {
            fail("multiple ARRAY maps match native data section " + section_name +
                 " with different value addresses: " + match->name +
                 " and " + candidate->name);
        }
    }
    return match;
}

const MapMeta *find_array_data_map(CompanionLoad &load,
                                   const std::string &section_name,
                                   uint64_t min_value_size)
{
    if (const MapMeta *map =
            find_singleton_array_data_map(load, section_name, min_value_size)) {
        return map;
    }

    MapMeta process_map{};
    if (!find_open_process_array_data_map_by_name(section_name, min_value_size,
                                                  process_map)) {
        return nullptr;
    }
    const uint64_t addr = process_map.kernel_addr;
    add_map_meta(load, process_map);
    for (const MapMeta &meta : load.maps) {
        if (meta.kernel_addr == addr &&
            (meta.name == section_name || ends_with(meta.name, section_name))) {
            return &meta;
        }
    }
    fail("internal error: added native data map disappeared from metadata");
}

/* The kernel treats a map value as constant for programs when the map is read-only to programs and
 * frozen (bpf_map_is_rdonly()); such a data symbol's bytes go to native-link, which loads them as
 * immediates. The frozen state is the map fd's fdinfo "frozen" field. */
bool map_fd_frozen(int fd)
{
    std::ifstream in("/proc/self/fdinfo/" + std::to_string(fd));
    std::string line;
    while (std::getline(in, line)) {
        if (line.rfind("frozen:", 0) == 0) {
            return line.find('1') != std::string::npos;
        }
    }
    return false;
}

void add_frozen_const_value(CompanionLoad &load,
                            const MapMeta &map,
                            const std::string &name,
                            uint64_t off,
                            uint64_t size)
{
    if (size == 0 || off + size > map.value_size) {
        return;
    }
    ScopedFd fd(bpf_map_get_fd_by_id(map.kernel_id));
    if (fd.get() < 0) {
        return;
    }
    const bpf_map_info info = load_map_info(fd.get());
    if (!(info.map_flags & BPF_F_RDONLY_PROG) || !map_fd_frozen(fd.get())) {
        return;
    }
    std::vector<uint8_t> value(info.value_size);
    const uint32_t key = 0;
    if (bpf_map_lookup_elem(fd.get(), &key, value.data()) != 0) {
        return;
    }
    static const char digits[] = "0123456789abcdef";
    std::string hex;
    hex.reserve(size * 2);
    for (uint64_t i = off; i < off + size; i++) {
        hex.push_back(digits[value[i] >> 4]);
        hex.push_back(digits[value[i] & 15]);
    }
    load.const_values[name] = std::move(hex);
}

const MapMeta *find_singleton_kconfig_map(const CompanionLoad &load)
{
    const MapMeta *match = nullptr;
    for (const MapMeta &meta : load.maps) {
        if (meta.type != BPF_MAP_TYPE_ARRAY || meta.max_entries != 1 ||
            meta.value_size < sizeof(uint32_t)) {
            continue;
        }
        if (meta.name != "kconfig" && !ends_with(meta.name, ".kconfig")) {
            continue;
        }
        if (match && match->name != meta.name) {
            fail("multiple ARRAY maps match BPF kconfig externs: " +
                 match->name + " and " + meta.name);
        }
        match = &meta;
    }
    return match;
}

void add_known_kconfig_symbol_addrs(CompanionLoad &load)
{
    const MapMeta *map = find_singleton_kconfig_map(load);
    if (!map) {
        return;
    }
    if (map->value_addr == 0) {
        fail("BPF kconfig map " + map->name + " has no direct value address");
    }
    load.map_addrs["LINUX_KERNEL_VERSION"] =
        map->value_addr;
    load.map_addr_ids["LINUX_KERNEL_VERSION"] = map->kernel_id;
}

bool native_data_section_supported(const std::string &section_name)
{
    // Merged string literals are constants native-link keeps in the image; the program's
    // .rodata.str map has its own layout (Tracee's .L.str.14 lay past it).
    if (section_name.rfind(".rodata.str", 0) == 0) {
        return false;
    }
    return section_name == ".bss" ||
           section_name == ".data" ||
           section_name.rfind(".rodata", 0) == 0;
}

std::string bpf_obj_name_truncation(const std::string &name)
{
    constexpr size_t kMaxBpfObjNameLen = BPF_OBJ_NAME_LEN - 1;
    if (name.size() <= kMaxBpfObjNameLen) {
        return name;
    }
    return name.substr(0, kMaxBpfObjNameLen);
}

void add_native_map_symbol_alias(CompanionLoad &load, const std::string &name)
{
    if (load.map_addrs.count(name)) {
        return;
    }

    if (const MapMeta *exact = find_exact_map_meta(load, name)) {
        add_map_symbol_alias_meta(load, name, *exact);
        return;
    }

    MapMeta manifest_symbol_map{};
    if (find_loaded_manifest_native_symbol_map(load, name, manifest_symbol_map)) {
        add_map_symbol_alias_meta(load, name, manifest_symbol_map);
        return;
    }
    if (find_open_process_manifest_native_symbol_map(load, name,
                                                     manifest_symbol_map)) {
        add_map_meta(load, manifest_symbol_map);
        add_map_symbol_alias_meta(load, name, manifest_symbol_map);
        return;
    }

    const std::string truncated = bpf_obj_name_truncation(name);
    const NativeMapShape want_shape = expected_native_map_shape(load.map_rules, name);
    std::vector<const MapMeta *> matches;
    for (const MapMeta &meta : load.maps) {
        if ((meta.name != truncated && meta.name != name) || !map_matches_shape(meta, want_shape)) {
            continue;
        }
        matches.push_back(&meta);
    }
    if (!matches.empty()) {
        const MapMeta *match = nullptr;
        if (matches.size() == 1) {
            match = matches[0];
        } else {
            if (want_shape.type >= 0) {
                for (const MapMeta *candidate : matches) {
                    if (!map_matches_shape(*candidate, want_shape)) {
                        continue;
                    }
                    if (match && match->kernel_addr != candidate->kernel_addr) {
                        fail("native map symbol " + name +
                             " matches multiple loaded maps of requested shape");
                    }
                    match = candidate;
                }
            }
            if (!match) {
                fail("native map symbol " + name +
                     " matches multiple loaded maps named " + truncated);
            }
        }
        add_map_symbol_alias_meta(load, name, *match);
        return;
    }

    MapMeta process_map{};
    if (find_open_process_map_by_name(name, load.map_rules, process_map)) {
        add_map_meta(load, process_map);
        add_map_symbol_alias_meta(load, name, process_map);
    }
}

const MapMeta *find_map_meta_by_loaded_name(const CompanionLoad &load,
                                            const std::string &loaded_name)
{
    const MapMeta *match = nullptr;
    for (const MapMeta &meta : load.maps) {
        if (meta.name == loaded_name) {
            if (match && match->kernel_addr != meta.kernel_addr) {
                fail("loaded map name " + loaded_name +
                     " is ambiguous in native metadata");
            }
            match = &meta;
        }
    }
    return match;
}

bool has_native_map_shape(const NativeMapShape &shape)
{
    return shape.type >= 0;
}

NativeMapShape map_shape_from_meta(const MapMeta &meta)
{
    return NativeMapShape{
        meta.type,
        meta.key_size,
        meta.value_size,
        meta.max_entries,
    };
}

NativeMapShape inner_map_shape_for_outer_map(
    const MapMeta &meta,
    const std::vector<NativeMapRule> &map_rules)
{
    if (meta.type != BPF_MAP_TYPE_HASH_OF_MAPS &&
        meta.type != BPF_MAP_TYPE_ARRAY_OF_MAPS) {
        return NativeMapShape{};
    }

    NativeMapShape match{};
    for (const NativeMapRule &rule : map_rules) {
        if (rule.inner_shape.type < 0) {
            continue;
        }
        bool name_match = native_map_rule_matches(rule, meta.name);
        if (!name_match &&
            rule.match == NativeMapRuleMatch::Exact &&
            starts_with(rule.pattern, meta.name)) {
            name_match = true;
        }
        if (!name_match || !map_matches_shape(meta, rule.shape)) {
            continue;
        }
        if (match.type >= 0 &&
            !native_map_shape_equal(match, rule.inner_shape)) {
            fail("manifest map_rules provide ambiguous inner map shape for " +
                 meta.name);
        }
        match = rule.inner_shape;
    }
    return match;
}

bool configure_lookup_site_for_shape(CompanionLoad::LookupSite &site,
                                     const NativeMapShape &shape,
                                     const BpfArrayOffsets &array_offsets,
                                     const BpfHtabOffsets &htab_offsets,
                                     uint64_t this_cpu_off_addr)
{
    if (!has_native_map_shape(shape)) {
        return false;
    }

    int t = shape.type;
    if (t == BPF_MAP_TYPE_ARRAY) {
        site.kind = CompanionLoad::LookupSite::Kind::Array;
        site.max_entries = shape.max_entries;
        site.elem_size = (shape.value_size + 7u) & ~7u;
        site.index_mask = roundup_pow2_mask(shape.max_entries);
        site.value_offset = array_offsets.value;
        return true;
    }
    if (t == BPF_MAP_TYPE_PERCPU_ARRAY) {
#if defined(__x86_64__)
        if (this_cpu_off_addr == 0) {
            fail("this_cpu_off not in /proc/kallsyms");
        }
#endif
        site.kind = CompanionLoad::LookupSite::Kind::PerCpuArray;
        site.max_entries = shape.max_entries;
        site.elem_size = sizeof(void *);
        site.index_mask = roundup_pow2_mask(shape.max_entries);
        site.value_offset = array_offsets.pptrs;
        site.percpu_base_addr = this_cpu_off_addr;
        return true;
    }
    if (t == BPF_MAP_TYPE_HASH) {
        uint32_t rounded = (shape.key_size + 7) & ~7u;
        site.target_addr = htab_lookup_elem_kernel_addr(shape.key_size);
        site.kind = CompanionLoad::LookupSite::Kind::Hash;
        site.key_offset = htab_offsets.key + rounded;
        return true;
    }
    if (t == BPF_MAP_TYPE_LRU_HASH) {
        uint32_t rounded = (shape.key_size + 7) & ~7u;
        site.target_addr = htab_lookup_elem_kernel_addr(shape.key_size);
        site.kind = CompanionLoad::LookupSite::Kind::LruHash;
        site.key_offset = htab_offsets.key + rounded;
        site.value_offset = htab_offsets.lru_ref;
        return true;
    }
    if (t == BPF_MAP_TYPE_PERCPU_HASH) {
        uint32_t rounded = (shape.key_size + 7) & ~7u;
        site.target_addr = htab_lookup_elem_kernel_addr(shape.key_size);
        site.kind = CompanionLoad::LookupSite::Kind::PerCpuHash;
        site.key_offset = htab_offsets.key + rounded;
#if defined(__x86_64__)
        if (this_cpu_off_addr == 0) {
            fail("this_cpu_off not in /proc/kallsyms");
        }
#endif
        site.percpu_base_addr = this_cpu_off_addr;
        return true;
    }
    if (t == BPF_MAP_TYPE_LRU_PERCPU_HASH) {
        site.kind = CompanionLoad::LookupSite::Kind::Call;
        site.target_addr = htab_lru_percpu_map_lookup_elem_kernel_addr();
        return true;
    }
    if (t == BPF_MAP_TYPE_HASH_OF_MAPS) {
        uint32_t rounded = (shape.key_size + 7) & ~7u;
        site.kind = CompanionLoad::LookupSite::Kind::HashOfMaps;
        site.target_addr = htab_lookup_elem_kernel_addr(shape.key_size);
        site.key_offset = htab_offsets.key + rounded;
        return true;
    }
    // The verifier inlines an ARRAY_OF_MAPS lookup (array_of_map_gen_lookup): the array element
    // address, then the inner map pointer stored there.
    if (t == BPF_MAP_TYPE_ARRAY_OF_MAPS) {
        site.kind = CompanionLoad::LookupSite::Kind::ArrayOfMaps;
        site.max_entries = shape.max_entries;
        site.elem_size = sizeof(void *);
        site.index_mask = roundup_pow2_mask(shape.max_entries);
        site.value_offset = array_offsets.value;
        return true;
    }
    // An LPM trie has no inline lookup; the verifier's fixup calls the map type's own function
    // (ops->map_lookup_elem), so a lookup on a known trie calls trie_lookup_elem, not the helper.
    if (t == BPF_MAP_TYPE_LPM_TRIE) {
        site.kind = CompanionLoad::LookupSite::Kind::Call;
        site.target_addr = trie_lookup_elem_kernel_addr();
        return true;
    }

    return false;
}

CompanionLoad::LookupSite lookup_site_for_map_meta(const MapMeta &meta,
                                                   const BpfArrayOffsets &array_offsets,
                                                   const BpfHtabOffsets &htab_offsets,
                                                   uint64_t this_cpu_off_addr)
{
    CompanionLoad::LookupSite site{
        CompanionLoad::LookupSite::Kind::Call,
        helper_kernel_addr(BPF_FUNC_map_lookup_elem),
        0,
        0,
        0,
        0,
        0,
        0,
    };
    site.map_name = meta.name;

    configure_lookup_site_for_shape(site, map_shape_from_meta(meta),
                                    array_offsets, htab_offsets,
                                    this_cpu_off_addr);
    return site;
}

// The native object lays its data out its own way; the program's own BTF
// datasec gives each symbol's offset in the map value. A symbol the source
// datasec lacks is not the program's data.
std::optional<uint64_t> source_data_symbol_offset(const MapMeta &map,
                                                  const std::string &section_name,
                                                  const std::string &symbol_name,
                                                  uint64_t native_size,
                                                  uint64_t native_offset)
{
    if (map.btf_id == 0 || map.btf_value_type_id == 0) {
        return native_offset;
    }
    btf *btf_obj = btf__load_from_kernel_by_id(map.btf_id);
    if (const long err = libbpf_get_error(btf_obj)) {
        fail("btf__load_from_kernel_by_id(" + std::to_string(map.btf_id) + ") for data map " +
             map.name + ": " + std::strerror(static_cast<int>(-err)));
    }
    const btf_type *datasec = btf__type_by_id(btf_obj, map.btf_value_type_id);
    if (!datasec || btf_kind(datasec) != BTF_KIND_DATASEC) {
        btf__free(btf_obj);
        return native_offset;
    }
    const char *sec = btf__name_by_offset(btf_obj, datasec->name_off);
    if (!sec || section_name != sec) {
        btf__free(btf_obj);
        fail("native data section " + section_name +
             " does not match the source BTF datasec for map " + map.name);
    }
    std::optional<uint64_t> offset;
    const btf_var_secinfo *vars = btf_var_secinfos(datasec);
    for (uint16_t i = 0; i < btf_vlen(datasec) && !offset; i++) {
        const btf_type *var = btf__type_by_id(btf_obj, vars[i].type);
        const char *name = var && btf_kind(var) == BTF_KIND_VAR
            ? btf__name_by_offset(btf_obj, var->name_off) : nullptr;
        if (!name || symbol_name != name) {
            continue;
        }
        if (vars[i].size != native_size) {
            btf__free(btf_obj);
            fail("native data symbol " + symbol_name + " size " + std::to_string(native_size) +
                 " differs from source BTF size " + std::to_string(vars[i].size));
        }
        if (vars[i].offset > map.value_size || vars[i].size > map.value_size - vars[i].offset) {
            btf__free(btf_obj);
            fail("source BTF data symbol " + symbol_name + " exceeds map " + map.name +
                 " value_size");
        }
        offset = vars[i].offset;
    }
    btf__free(btf_obj);
    return offset;
}

void add_native_data_symbol_addrs(const std::filesystem::path &native_object,
                                  CompanionLoad &load)
{
    int fd = open(native_object.c_str(), O_RDONLY | O_CLOEXEC);
    if (fd < 0) {
        fail("open native object " + native_object.string() + ": " + std::strerror(errno));
    }
    if (elf_version(EV_CURRENT) == EV_NONE) {
        close(fd);
        fail("libelf initialization failed");
    }
    Elf *elf = elf_begin(fd, ELF_C_READ, nullptr);
    if (!elf) {
        close(fd);
        fail("elf_begin " + native_object.string() + ": " + elf_errmsg(-1));
    }
    size_t shstrndx = 0;
    if (elf_getshdrstrndx(elf, &shstrndx) != 0) {
        elf_end(elf);
        close(fd);
        fail("elf_getshdrstrndx " + native_object.string() + ": " + elf_errmsg(-1));
    }

    Elf_Scn *scn = nullptr;
    while ((scn = elf_nextscn(elf, scn)) != nullptr) {
        GElf_Shdr shdr = {};
        if (!gelf_getshdr(scn, &shdr)) {
            elf_end(elf);
            close(fd);
            fail("gelf_getshdr " + native_object.string() + ": " + elf_errmsg(-1));
        }
        if (shdr.sh_type != SHT_SYMTAB && shdr.sh_type != SHT_DYNSYM) {
            continue;
        }
        Elf_Data *data = elf_getdata(scn, nullptr);
        if (!data || shdr.sh_entsize == 0) {
            continue;
        }
        const size_t count = shdr.sh_size / shdr.sh_entsize;
        for (size_t i = 0; i < count; i++) {
            GElf_Sym sym = {};
            if (!gelf_getsym(data, static_cast<int>(i), &sym)) {
                elf_end(elf);
                close(fd);
                fail("gelf_getsym " + native_object.string() + ": " + elf_errmsg(-1));
            }
            if (GELF_ST_TYPE(sym.st_info) != STT_OBJECT ||
                sym.st_size == 0 ||
                sym.st_shndx == SHN_UNDEF ||
                sym.st_shndx >= SHN_LORESERVE) {
                continue;
            }
            const char *name = elf_strptr(elf, shdr.sh_link, sym.st_name);
            if (!name || !name[0]) {
                continue;
            }
            Elf_Scn *target_scn = elf_getscn(elf, sym.st_shndx);
            if (!target_scn) {
                continue;
            }
            GElf_Shdr target_shdr = {};
            if (!gelf_getshdr(target_scn, &target_shdr)) {
                elf_end(elf);
                close(fd);
                fail("gelf_getshdr target " + native_object.string() + ": " + elf_errmsg(-1));
            }
            const char *section = elf_strptr(elf, shstrndx, target_shdr.sh_name);
            if (!section) {
                continue;
            }
            if (std::strcmp(section, ".maps") == 0) {
                add_native_map_symbol_alias(load, name);
                continue;
            }
            if (!native_data_section_supported(section)) {
                continue;
            }
            if (sym.st_value < target_shdr.sh_addr) {
                elf_end(elf);
                close(fd);
                fail("native data symbol " + std::string(name) + " is below section base");
            }
            const MapMeta *map = find_array_data_map(load, section, 1);
            if (!map) {
                continue;
            }
            const std::optional<uint64_t> source_off = source_data_symbol_offset(
                *map, section, name, sym.st_size, sym.st_value - target_shdr.sh_addr);
            if (!source_off) {
                continue;
            }
            const uint64_t off = *source_off;
            if (off + sym.st_size > map->value_size) {
                elf_end(elf);
                close(fd);
                fail("native data symbol " + std::string(name) +
                     " exceeds BPF data map value_size for " + map->name);
            }
            if (map->value_addr == 0) {
                elf_end(elf);
                close(fd);
                fail("native data map " + map->name +
                     " has no direct value address for symbol " + std::string(name));
            }
            load.map_addrs[std::string(name)] =
                map->value_addr + off;
            load.map_addr_ids[std::string(name)] = map->kernel_id;
            add_frozen_const_value(load, *map, name, off, sym.st_size);
        }
    }
    elf_end(elf);
    close(fd);
    add_known_kconfig_symbol_addrs(load);
}

#include "native_loader_bytecode.hpp"

CompanionLoad load_from_loaded_program_fd(int program_fd,
                                          const bpf_prog_info &prog_info,
                                          const bpf_insn *source_insns,
                                          size_t source_insn_cnt,
                                          std::vector<NativeMapRule> map_rules)
{
    CompanionLoad out{};
    out.prog_type = prog_info.type;
    out.context_helpers = native_loader::trusted::query_program_helper_targets(program_fd, prog_info.type);
    out.source_bytecode_bytes = source_insn_cnt * sizeof(bpf_insn);
    out.map_rules = std::move(map_rules);

    const auto map_ptr_start = std::chrono::steady_clock::now();
    const std::vector<uint32_t> map_ids =
        load_prog_map_ids(program_fd, prog_info.nr_map_ids);
    for (uint32_t id : map_ids) {
        int map_fd = bpf_map_get_fd_by_id(id);
        if (map_fd < 0) {
            fail("bpf_map_get_fd_by_id(" + std::to_string(id) + "): " +
                 std::strerror(errno));
        }
        MapMeta meta = load_map_meta_from_fd(map_fd);
        add_map_meta(out, meta);
        add_exact_map_meta(out, meta);
        close(map_fd);
    }
    const auto map_ptr_end = std::chrono::steady_clock::now();
    out.map_ptr_extract_ns = elapsed_ns(map_ptr_start, map_ptr_end);

    const auto lookup_spec_start = std::chrono::steady_clock::now();
    const bpf_insn *insns = source_insns;
    size_t insn_cnt = source_insn_cnt;
    std::vector<uint8_t> xlated_bytes;
    const bool source_map_fds_are_process_fds = insns && insn_cnt > 0;
    if (!insns || insn_cnt == 0) {
        xlated_bytes = load_xlated_program(program_fd, prog_info.xlated_prog_len);
        out.source_bytecode_bytes = xlated_bytes.size();
        if (xlated_bytes.size() % sizeof(bpf_insn) != 0) {
            fail("loaded BPF program xlated image is not a whole number of bpf_insn records");
        }
        insns = reinterpret_cast<const bpf_insn *>(xlated_bytes.data());
        insn_cnt = xlated_bytes.size() / sizeof(bpf_insn);
    }
    std::unordered_map<int, MapMeta> meta_by_source_fd;
    if (source_map_fds_are_process_fds) {
        for (int map_fd : collect_source_map_fds(insns, insn_cnt)) {
            if (meta_by_source_fd.count(map_fd)) {
                continue;
            }
            MapMeta meta = load_map_meta_from_fd(map_fd);
            add_map_meta(out, meta);
            add_exact_map_meta(out, meta);
            meta_by_source_fd.emplace(map_fd, meta);
        }
    }
    std::vector<SourceHelperCall> source_calls =
        collect_source_helper_calls(insns, insn_cnt, &meta_by_source_fd,
                                    &out.map_rules);

    BpfArrayOffsets array_offsets{
        K_BPF_ARRAY_VALUE_OFFSET,
        K_BPF_ARRAY_PPTRS_OFFSET,
    };
    BpfHtabOffsets htab_offsets{
        K_HTAB_ELEM_KEY_OFFSET,
        K_HTAB_ELEM_LRU_REF_OFFSET,
    };
#if defined(__x86_64__)
    uint64_t this_cpu_off_addr = kallsyms_lookup("this_cpu_off");
#else
    uint64_t this_cpu_off_addr = 0;
#endif

    for (const SourceHelperCall &call : source_calls) {
        if (call.helper_id == BPF_FUNC_tail_call) {
            out.has_tail_call = true;
            continue;
        }
        auto map_it = (call.map_fd >= 0) ? meta_by_source_fd.find(call.map_fd) : meta_by_source_fd.end();
        if (call.helper_id == BPF_FUNC_map_lookup_elem) {
            CompanionLoad::LookupSite site{
                CompanionLoad::LookupSite::Kind::Call,
                helper_kernel_addr(BPF_FUNC_map_lookup_elem),
                0,
                0,
                0,
                0,
                0,
                0,
            };
            if (map_it != meta_by_source_fd.end()) {
                site.map_name = map_it->second.name;
                configure_lookup_site_for_shape(site,
                                                map_shape_from_meta(map_it->second),
                                                array_offsets,
                                                htab_offsets,
                                                this_cpu_off_addr);
            } else {
                configure_lookup_site_for_shape(site,
                                                call.dynamic_map_shape,
                                                array_offsets,
                                                htab_offsets,
                                                this_cpu_off_addr);
            }
            out.lookup_sites.push_back(site);
        } else if (call.helper_id == BPF_FUNC_map_update_elem) {
            CompanionLoad::UpdateSite site{
                CompanionLoad::UpdateSite::Kind::Call,
                helper_kernel_addr(BPF_FUNC_map_update_elem),
                0,
                0,
                0,
                0,
                0,
            };
            if (map_it != meta_by_source_fd.end()) {
                const uint32_t value_size = map_it->second.value_size;
                const bool simple_value =
                    value_size == 1 || value_size == 2 ||
                    value_size == 4 || value_size == 8;
                int t = map_it->second.type;
                if (simple_value && t == BPF_MAP_TYPE_ARRAY) {
                    site.kind = CompanionLoad::UpdateSite::Kind::Array;
                    site.max_entries = map_it->second.max_entries;
                    site.elem_size = (value_size + 7u) & ~7u;
                    site.value_size = value_size;
                    site.value_offset = array_offsets.value;
                } else if (simple_value && t == BPF_MAP_TYPE_PERCPU_ARRAY) {
#if defined(__x86_64__)
                    if (this_cpu_off_addr == 0) {
                        fail("this_cpu_off not in /proc/kallsyms");
                    }
#endif
                    site.kind = CompanionLoad::UpdateSite::Kind::PerCpuArray;
                    site.max_entries = map_it->second.max_entries;
                    site.elem_size = sizeof(void *);
                    site.value_size = value_size;
                    site.value_offset = array_offsets.pptrs;
                    site.percpu_base_addr = this_cpu_off_addr;
                }
            }
            out.update_sites.push_back(site);
        }
    }
    const auto lookup_spec_end = std::chrono::steady_clock::now();
    out.lookup_spec_ns = elapsed_ns(lookup_spec_start, lookup_spec_end);

    return out;
}

#include "native_loader_link_schema.hpp"
#include "native_loader_link_plan.hpp"

std::string native_link_cache_key(const std::filesystem::path &native_elf,
                                  const std::string &symbol_name,
                                  const NativeLinkArgs &link_args)
{
    Hash64 hash;
    hash.add_string(kNativeLinkCacheVersion);
#if defined(__aarch64__)
    hash.add_string("arm64");
#else
    hash.add_string("x86_64");
#endif
    hash_file_contents(hash, native_elf, "native_elf");
    hash.add_string("loaded_prog");
    hash_file_identity(hash, link_args.linker, "native_linker");
    hash.add_string(symbol_name);
    for (const auto &arg : link_args.helpers) {
        hash.add_string("helper");
        hash.add_string(arg.name);
        hash.add_u64(arg.addr);
    }
    for (const auto &arg : link_args.maps) {
        hash.add_string("map");
        hash.add_string(arg.name);
        hash.add_u64(arg.addr);
    }
    for (const NativeLinkArgs::LookupSite &arg : link_args.lookup_sites) {
        hash.add_string("lookup");
        hash.add_string(arg.kind);
        hash.add_u64(arg.target_addr);
        hash.add_u64(arg.key_offset);
        hash.add_u64(arg.max_entries);
        hash.add_u64(arg.elem_size);
        hash.add_u64(arg.index_mask);
        hash.add_u64(arg.value_offset);
        hash.add_u64(arg.percpu_base_addr);
        hash.add_string(arg.map_name);
    }
    for (const NativeLinkArgs::LookupMap &arg : link_args.lookup_maps) {
        hash.add_string("lookup_map");
        hash.add_string(arg.name);
        hash.add_string(arg.site.kind);
        hash.add_u64(arg.site.target_addr);
        hash.add_u64(arg.site.key_offset);
        hash.add_u64(arg.site.max_entries);
        hash.add_u64(arg.site.elem_size);
        hash.add_u64(arg.site.index_mask);
        hash.add_u64(arg.site.value_offset);
        hash.add_u64(arg.site.percpu_base_addr);
    }
    for (const NativeLinkArgs::ConstValue &arg : link_args.const_values) {
        hash.add_string("const");
        hash.add_string(arg.name);
        hash.add_string(arg.hex);
    }
    for (const NativeLinkArgs::UpdateSite &arg : link_args.update_sites) {
        hash.add_string("update");
        hash.add_string(arg.kind);
        hash.add_u64(arg.target_addr);
        hash.add_u64(arg.max_entries);
        hash.add_u64(arg.elem_size);
        hash.add_u64(arg.value_size);
        hash.add_u64(arg.value_offset);
        hash.add_u64(arg.percpu_base_addr);
    }
    return hash.hex();
}

bool linker_output_exists(const LinkerOutput &out)
{
    std::error_code ec;
    return std::filesystem::exists(out.proof, ec)
           && std::filesystem::exists(out.blob, ec)
           && std::filesystem::exists(out.relocs, ec)
           && std::filesystem::exists(out.map_patches, ec)
           && std::filesystem::exists(out.abi, ec);
}

void publish_cache_file(const std::filesystem::path &tmp,
                        const std::filesystem::path &dst)
{
    std::error_code ec;
    std::filesystem::rename(tmp, dst, ec);
    if (!ec) {
        return;
    }
    ec.clear();
    std::filesystem::copy_file(
        tmp, dst, std::filesystem::copy_options::overwrite_existing, ec);
    if (ec) {
        fail("publish native-link cache file " + dst.string() + ": " + ec.message());
    }
    std::filesystem::remove(tmp, ec);
}

LinkerOutput invoke_native_link(const std::filesystem::path &elf_path,
                                const std::string &symbol_name,
                                const NativeLinkArgs &link_args,
                                const std::filesystem::path &base)
{
    LinkerOutput out{};
    out.proof = base.string() + ".proof.o";
    out.blob = base.string() + ".blob.bin";
    out.relocs = base.string() + ".relocs.bin";
    out.map_patches = base.string() + ".map-patches.tsv";
    out.abi = base.string() + ".abi.tsv";

    std::vector<std::string> proof_argv;
    proof_argv.push_back(link_args.linker.string());
    proof_argv.push_back("--input");
    proof_argv.push_back(elf_path.string());
    proof_argv.push_back("--symbol");
    proof_argv.push_back(symbol_name);
    proof_argv.push_back("--output");
    proof_argv.push_back(out.proof.string());
    proof_argv.push_back("--mode");
    proof_argv.push_back("proof");

    const std::filesystem::path proof_stderr = base.string() + ".proof.stderr.txt";
    int proof_rc = run_subprocess(proof_argv, proof_stderr);
    if (proof_rc != 0) {
        std::ostringstream msg;
        const std::string stderr_text = read_text_file_limited(proof_stderr, 2048);
        msg << "native-link proof failed (rc=" << proof_rc << ")";
        if (!stderr_text.empty()) {
            msg << "\nstderr:\n" << stderr_text;
        }
        msg << "\ncommand: " << format_command_limited(proof_argv, 4096);
        fail(msg.str());
    }
    std::error_code proof_ec;
    std::filesystem::remove(proof_stderr, proof_ec);

    std::vector<std::string> argv;
    argv.push_back(link_args.linker.string());
    argv.push_back("--input");
    argv.push_back(out.proof.string());
    argv.push_back("--symbol");
    argv.push_back(symbol_name);
    argv.push_back("--mode");
    argv.push_back("kernel");
    argv.push_back("--output");
    argv.push_back(out.blob.string());
    argv.push_back("--output-relocs");
    argv.push_back(out.relocs.string());
    argv.push_back("--output-map-patches");
    argv.push_back(out.map_patches.string());
    argv.push_back("--output-abi");
    argv.push_back(out.abi.string());
    const std::filesystem::path link_plan =
        write_native_link_plan(link_args, base);
    argv.push_back("--link-plan");
    argv.push_back(link_plan.string());

    const std::filesystem::path kernel_stderr = base.string() + ".kernel.stderr.txt";
    int rc = run_subprocess(argv, kernel_stderr);
    if (rc != 0) {
        std::ostringstream msg;
        const std::string stderr_text = read_text_file_limited(kernel_stderr, 8192);
        msg << "native-link kernel failed (rc=" << rc << ")";
        if (!stderr_text.empty()) {
            msg << "\nstderr:\n" << stderr_text;
        }
        msg << "\ncommand: " << format_command_limited(argv, 4096);
        fail(msg.str());
    }
    std::error_code kernel_ec;
    std::filesystem::remove(kernel_stderr, kernel_ec);
    return out;
}

LinkedBlob load_or_link_native_blob(const std::filesystem::path &native_link_path,
                                    const std::filesystem::path &elf_path,
                                    const std::string &symbol_name,
                                    const CompanionLoad &companion)
{
    const auto cache_lookup_start = std::chrono::steady_clock::now();
    NativeLinkArgs link_args =
        build_native_link_args(native_link_path, companion.map_addrs, companion);
    const std::filesystem::path cache_dir = kNativeLinkCacheDir;
    std::error_code ec;
    std::filesystem::create_directories(cache_dir, ec);
    if (ec) {
        fail("create native-link cache dir " + cache_dir.string() + ": " + ec.message());
    }

    const std::string key =
        native_link_cache_key(elf_path, symbol_name, link_args);
    LinkerOutput cache{};
    cache.proof = cache_dir / (key + ".proof.o");
    cache.blob = cache_dir / (key + ".blob.bin");
    cache.relocs = cache_dir / (key + ".relocs.bin");
    cache.map_patches = cache_dir / (key + ".map-patches.tsv");
    cache.abi = cache_dir / (key + ".abi.tsv");
    const bool cache_hit = linker_output_exists(cache);
    const auto cache_lookup_end = std::chrono::steady_clock::now();

    LinkerOutput source = cache;
    if (!cache_hit) {
        const std::filesystem::path tmp_base = cache_dir /
            (key + ".tmp." + std::to_string(getpid()) + "." + std::to_string(syscall(SYS_gettid)));
        const auto link_start = std::chrono::steady_clock::now();
        LinkerOutput tmp = invoke_native_link(elf_path, symbol_name, link_args, tmp_base);
        const auto link_end = std::chrono::steady_clock::now();
        source = tmp;

        /* Read the freshly linked template before publishing it. The
         * cache stores map-pointer-neutral bytes; the per-run map
         * addresses are patched only in memory below. */
        const auto read_start = std::chrono::steady_clock::now();
        LinkedBlob linked{
            read_binary_file(source.blob),
            read_binary_file(source.relocs),
            elapsed_ns(cache_lookup_start, cache_lookup_end),
            elapsed_ns(link_start, link_end),
        };
        auto map_patches = read_map_patch_file(source.map_patches);
        linked.linker = link_args.linker;
        linked.proof_object_path = cache.proof;
        for (const auto &patch : map_patches) linked.map_symbols.push_back(patch.name);
        linked.relocated_map_ids =
            collect_relocated_map_ids(map_patches, companion.map_addr_ids);
        linked.callee_saved_mask = read_link_abi_file(source.abi, &linked.load_sites);
        const auto read_end = std::chrono::steady_clock::now();
        publish_cache_file(tmp.proof, cache.proof);
        publish_cache_file(tmp.blob, cache.blob);
        publish_cache_file(tmp.relocs, cache.relocs);
        publish_cache_file(tmp.map_patches, cache.map_patches);
        publish_cache_file(tmp.abi, cache.abi);
        const auto patch_start = std::chrono::steady_clock::now();
        patch_map_literals(linked.blob, map_patches, companion.map_addrs);
        const auto patch_end = std::chrono::steady_clock::now();
        linked.native_link_read_ns = elapsed_ns(read_start, read_end);
        linked.map_patch_ns = elapsed_ns(patch_start, patch_end);
        return linked;
    }

    const auto read_start = std::chrono::steady_clock::now();
    LinkedBlob linked{
        read_binary_file(source.blob),
        read_binary_file(source.relocs),
        elapsed_ns(cache_lookup_start, cache_lookup_end),
        0,
    };
    auto map_patches = read_map_patch_file(source.map_patches);
    linked.linker = link_args.linker;
    linked.proof_object_path = cache.proof;
    for (const auto &patch : map_patches) linked.map_symbols.push_back(patch.name);
    linked.relocated_map_ids =
        collect_relocated_map_ids(map_patches, companion.map_addr_ids);
    linked.callee_saved_mask = read_link_abi_file(source.abi, &linked.load_sites);
    const auto read_end = std::chrono::steady_clock::now();
    const auto patch_start = std::chrono::steady_clock::now();
    patch_map_literals(linked.blob, map_patches, companion.map_addrs);
    const auto patch_end = std::chrono::steady_clock::now();
    linked.native_link_read_ns = elapsed_ns(read_start, read_end);
    linked.map_patch_ns = elapsed_ns(patch_start, patch_end);
    return linked;
}

inline void post_json_string(std::ostream &out, const std::string &text)
{
    static constexpr char hex[] = "0123456789abcdef";
    out << '"';
    for (unsigned char c : text) {
        if (c == '"' || c == '\\') out << '\\' << c;
        else if (c < 32) out << "\\u00" << hex[c >> 4] << hex[c & 15];
        else out << c;
    }
    out << '"';
}

// B retains the original proof's globals even when P folds their frozen
// values. Reuse only aliases already resolved from the source map/BTF; native
// ELF offsets can differ from the source DATASEC layout.
std::set<std::string> post_proof_map_symbols(
    const std::filesystem::path &path,
    const std::unordered_map<std::string, uint32_t> &map_ids)
{
    ScopedFd fd(open(path.c_str(), O_RDONLY | O_CLOEXEC));
    if (fd.get() < 0) fail("open post native proof: " + std::string(std::strerror(errno)));
    std::unique_ptr<Elf, decltype(&elf_end)> elf(elf_begin(fd.get(), ELF_C_READ, nullptr), elf_end);
    if (!elf) fail("read post native proof ELF");
    std::set<std::string> result;
    Elf_Scn *section = nullptr;
    while ((section = elf_nextscn(elf.get(), section))) {
        GElf_Shdr header{};
        if (!gelf_getshdr(section, &header)) fail("read post native proof section");
        if (header.sh_type != SHT_SYMTAB || !header.sh_entsize) continue;
        Elf_Data *data = elf_getdata(section, nullptr);
        if (!data) fail("read post native proof symbols");
        for (size_t index = 0; index < header.sh_size / header.sh_entsize; ++index) {
            GElf_Sym symbol{};
            if (!gelf_getsym(data, static_cast<int>(index), &symbol))
                fail("read post native proof symbol");
            if (symbol.st_shndx != SHN_UNDEF) continue;
            const char *name = elf_strptr(elf.get(), header.sh_link, symbol.st_name);
            if (name && map_ids.contains(name)) result.insert(name);
        }
    }
    return result;
}

struct LoadedStub {
    int prog_fd = -1;
    uint64_t upload_ns = 0;
    uint64_t prog_load_ns = 0;
};

LoadedStub upload_and_load_stub(const LinkedBlob &linked,
                                uint32_t prog_type,
                                const StubLoadAttrs &attrs,
                                bool tail_call_reachable,
                                const std::string &prog_name,
                                const std::vector<int> &map_ref_fds)
{
    LoadedStub out{};
    std::vector<NativeLabReloc> relocs;
    std::vector<NativeBlobChunk> chunks;

    const auto upload_start = std::chrono::steady_clock::now();
    auto upload_end = upload_start;
    {
        NativeLabUploadLock upload_lock;
        ensure_debugfs_mounted();
        relocs = parse_native_lab_relocs(linked.relocs, linked.blob.size());
        chunks = plan_blob_chunks(linked.blob.size(), relocs);
        upload_blob(linked.blob, chunks);
        upload_relocs(relocs, chunks);
        if (!linked.load_sites.empty()) {
            int fd = open(kNativeLabTarget.sites_path, O_WRONLY | O_TRUNC);
            if (fd < 0) {
                fail(std::string("open ") + kNativeLabTarget.sites_path + ": " + std::strerror(errno));
            }
            ssize_t n = write(fd, linked.load_sites.data(), linked.load_sites.size());
            int saved = errno;
            close(fd);
            if (n != static_cast<ssize_t>(linked.load_sites.size())) {
                fail(std::string("write ") + kNativeLabTarget.sites_path + ": " + std::strerror(saved));
            }
        }
        arm_native_image(linked.callee_saved_mask);
        upload_end = std::chrono::steady_clock::now();

        const auto prog_load_start = std::chrono::steady_clock::now();
        try {
            out.prog_fd = load_stub_prog(
                prog_type,
                attrs,
                tail_call_reachable,
                prog_name,
                map_ref_fds);
        } catch (const std::exception &e) {
            std::ostringstream msg;
            msg << e.what()
                << "\nnative_lab stub context:"
                << " prog_type=" << prog_type
                << " blob_bytes=" << linked.blob.size()
                << " reloc_records=" << relocs.size()
                << " reloc_bytes=" << linked.relocs.size()
                << " chunks=" << chunks.size()
                << " callee_saved_mask=" << linked.callee_saved_mask
                << " tail_call_reachable=" << (tail_call_reachable ? 1 : 0)
                << " retained_map_fds=" << map_ref_fds.size()
                << " relocated_map_ids=" << linked.relocated_map_ids.size()
                << " expected_attach_type=" << attrs.expected_attach_type
                << " attach_btf_id=" << attrs.attach_btf_id
                << " attach_btf_obj_id=" << attrs.attach_btf_obj_id
                << " attach_prog_id=" << attrs.attach_prog_id;
            if (!map_ref_fds.empty()) {
                msg << "\nretained_map_info=";
                for (size_t i = 0; i < map_ref_fds.size(); i++) {
                    if (i != 0) {
                        msg << ",";
                    }
                    bpf_map_info info = {};
                    __u32 info_len = sizeof(info);
                    int fd = map_ref_fds[i];
                    if (bpf_obj_get_info_by_fd(fd, &info, &info_len) == 0) {
                        char map_name[sizeof(info.name) + 1] = {};
                        std::memcpy(map_name, info.name, sizeof(info.name));
                        msg << fd << ":id=" << info.id
                            << ":type=" << info.type
                            << ":name=" << map_name;
                    } else {
                        msg << fd << ":info_errno=" << errno;
                    }
                }
            }
            if (!chunks.empty()) {
                msg << "\nchunk_bytes=";
                for (size_t i = 0; i < chunks.size(); i++) {
                    if (i != 0) {
                        msg << ",";
                    }
                    msg << chunks[i].offset << ":" << chunks[i].len;
                }
            }
            if (!relocs.empty()) {
                msg << "\nreloc_targets=";
                for (size_t i = 0; i < relocs.size(); i++) {
                    if (i != 0) {
                        msg << ",";
                    }
                    msg << relocs[i].global_offset << ":0x"
                        << std::hex << relocs[i].target << std::dec;
                }
            }
            fail(msg.str());
        }
        try {
            verify_loaded_prog_uses_maps(out.prog_fd, linked.relocated_map_ids);
        } catch (...) {
            close(out.prog_fd);
            out.prog_fd = -1;
            throw;
        }
        const auto prog_load_end = std::chrono::steady_clock::now();
        out.prog_load_ns = elapsed_ns(prog_load_start, prog_load_end);
    }
    out.upload_ns = elapsed_ns(upload_start, upload_end);
    return out;
}

std::vector<int> reopen_relocated_map_fds(const std::vector<uint32_t> &map_ids)
{
    std::vector<int> fds;
    std::unordered_set<uint32_t> seen;
    for (uint32_t id : map_ids) {
        if (id == 0 || !seen.insert(id).second) {
            continue;
        }
        int fd = bpf_map_get_fd_by_id(id);
        if (fd < 0) {
            for (int retained_fd : fds) {
                close(retained_fd);
            }
            fail("bpf_map_get_fd_by_id(" + std::to_string(id) +
                 ") for native relocation lifetime: " + std::strerror(errno));
        }
        fcntl(fd, F_SETFD, FD_CLOEXEC);
        fds.push_back(fd);
    }
    return fds;
}

void close_fd_vector(std::vector<int> &fds)
{
    for (int fd : fds) {
        if (fd >= 0) {
            close(fd);
        }
    }
    fds.clear();
}


} // namespace native_loader::internal

using namespace native_loader::internal;

namespace native_loader {

LoadedProgram load_from_fd(const FdLoadOptions &options)
{
    if (options.trusted_service_fd >= 0 || internal::requires_bound_proof())
        return internal::load_checked(options);
    if (options.original_prog_fd < 0) {
        fail("native_loader: missing original_prog_fd");
    }
    if (options.native_object_path.empty() && options.manifest_path.empty()) {
        fail("native_loader: missing native_object_path or manifest_path");
    }
    LoadedProgram out{};
    const auto companion_load_start = std::chrono::steady_clock::now();
    const bpf_prog_info prog_info = load_prog_info(options.original_prog_fd);
    std::vector<bpf_insn> source_insns;
    if (!options.source_bpf_path.empty() && !options.source_insns.empty()) {
        fail("native_loader: source_bpf_path and source_insns are mutually exclusive");
    }
    if (!options.source_bpf_path.empty()) {
        source_insns = read_bpf_insn_file(options.source_bpf_path);
    } else {
        source_insns = options.source_insns;
    }
    if (!source_insns.empty() && !options.source_fd_array.empty()) {
        canonicalize_source_fd_array(source_insns, options.source_fd_array);
    }
    const auto source_context_end = std::chrono::steady_clock::now();
    std::filesystem::path native_object_path = options.native_object_path;
    std::string symbol_name = options.symbol_name;
    std::vector<NativeMapRule> map_rules;
    bool kernel_kfunc_context = false;
    if (native_object_path.empty()) {
        if (source_insns.empty()) {
            fail("native_loader: manifest resolution requires source BPF bytecode");
        }
        std::optional<ManifestResolution> resolution =
            resolve_native_manifest(options.manifest_path,
                                    prog_info,
                                    source_insns,
                                    load_map_info);
        if (!resolution) {
            return out;
        }
        kernel_kfunc_context = resolution->kernel_kfunc_context;
        native_object_path = resolution->native_object_path;
        symbol_name = resolution->symbol_name;
        map_rules = std::move(resolution->map_rules);
    }
    if (symbol_name.empty()) {
        symbol_name = load_prog_btf_symbol_name(options.original_prog_fd, prog_info);
    }
    const auto manifest_end = std::chrono::steady_clock::now();
    CompanionLoad companion =
        load_from_loaded_program_fd(
            options.original_prog_fd,
            prog_info,
            source_insns.empty() ? nullptr : source_insns.data(),
            source_insns.size(),
            std::move(map_rules));
    const auto companion_load_end = std::chrono::steady_clock::now();
    add_native_data_symbol_addrs(native_object_path, companion);
    const auto data_symbols_end = std::chrono::steady_clock::now();

    LinkedBlob linked = load_or_link_native_blob(
        options.native_link_path,
        native_object_path,
        symbol_name,
        companion);

    // Coordinator06:16Z: B is an ordinary, temporary eBPF load. P stays below.
    std::filesystem::path proof_job;
    std::string verification_error;
    uint32_t verifier_prog_id = 0;
    bool b_from_cache = false;
    try {
        const char *shim_log = std::getenv("BPFREJIT_SHIM_LOG");
        const auto capture = shim_log && *shim_log
            ? std::filesystem::path(shim_log).parent_path()
            : options.source_bpf_path.empty()
                ? native_object_path.parent_path() : options.source_bpf_path.parent_path();
        const auto parent = std::filesystem::absolute(capture / "kprog-verdicts");
        std::filesystem::create_directories(parent);
        std::string temporary = (parent / "post-XXXXXX").string();
        if (!mkdtemp(temporary.data())) fail("create post proof directory: " + std::string(std::strerror(errno)));
        proof_job = temporary;
        if (!options.source_bpf_path.empty())
            std::filesystem::copy_file(options.source_bpf_path, proof_job / "source.bpf.o");
        std::ostringstream metadata;
        metadata << "{\"version\":1,\"prog_type\":" << prog_info.type
            << ",\"kernel_kfunc_context\":" << (kernel_kfunc_context ? "true" : "false") << ",\"maps\":[";
        bool separator = false;
        FdLoadOptions verification = options;
        verification.native_object_path = native_object_path;
        verification.symbol_name = symbol_name;
        verification.attach_btf_id = options.attach_btf_id ? options.attach_btf_id : prog_info.attach_btf_id;
        verification.attach_btf_obj_id = options.attach_btf_obj_id ? options.attach_btf_obj_id : prog_info.attach_btf_obj_id;
        std::vector<std::unique_ptr<ScopedFd>> maps;
        auto symbols = post_proof_map_symbols(linked.proof_object_path, companion.map_addr_ids);
        symbols.insert(linked.map_symbols.begin(), linked.map_symbols.end());
        for (const auto &name : symbols) {
            const auto id = companion.map_addr_ids.at(name);
            const auto source = std::find_if(companion.maps.begin(),companion.maps.end(),
                [&](const auto &map) { return map.kernel_id == id; });
            if (source == companion.maps.end()) fail("post map identity absent: " + name);
            auto fd = std::make_unique<ScopedFd>(bpf_map_get_fd_by_id(id));
            if (fd->get() < 0) fail("retain post map: " + std::string(std::strerror(errno)));
            const auto actual = load_map_info(fd->get());
            native_loader::TrustedMapBinding binding{name, actual.id, std::nullopt};
            const auto address = companion.map_addrs.at(name);
            if (address != source->kernel_addr) {
                if (!source->value_addr || address < source->value_addr || address-source->value_addr >= actual.value_size)
                    fail("post map value offset exceeds original object: " + name);
                binding.value_offset = address-source->value_addr;
            }
            if (separator) metadata << ',';
            separator = true;
            metadata << "{\"name\":"; post_json_string(metadata,name);
            metadata << ",\"map_type\":" << actual.type << ",\"key_size\":" << actual.key_size
                << ",\"value_size\":" << actual.value_size << ",\"max_entries\":" << actual.max_entries
                << ",\"map_flags\":" << actual.map_flags << ",\"value_offset\":";
            if (binding.value_offset) metadata << *binding.value_offset; else metadata << "null";
            metadata << '}';
            verification.trusted_maps.push_back(binding); maps.push_back(std::move(fd));
        }
        metadata << "],\"globals\":{";
        separator = false;
        for (const auto &[name, value] : companion.const_values) {
            if (separator) metadata << ',';
            separator = true;
            post_json_string(metadata, name); metadata << ':'; post_json_string(metadata, value);
        }
        metadata << "}}";
        const auto text = metadata.str();
        write_binary_file(proof_job/"metadata.json",reinterpret_cast<const uint8_t *>(text.data()),text.size());
#if defined(__aarch64__)
        const std::filesystem::path bundle = "/opt/bpf-benchmark/native-bpf/arm64/kprog-service";
        const std::string arch = "2";
#else
        const std::filesystem::path bundle = "/opt/bpf-benchmark/native-bpf/x86_64/kprog-service";
        const std::string arch = "1";
#endif
        const std::filesystem::path cache = "/opt/bpf-benchmark/post-b-cache";
        std::filesystem::create_directories(cache);
        const std::vector<std::string> command{"/usr/bin/python3",(bundle/"kprog/trusted_service.py").string(),
            "generate-post",arch,native_object_path.string(),symbol_name,(proof_job/"metadata.json").string(),
            (proof_job/"generated").string(),linked.linker.string(),cache.string()};
        const int status = native_loader_detail::run_subprocess(command,proof_job/"cache.log");
        if (status)
            fail("B artifact cache failed (status=" + std::to_string(status) + "): " +
                 read_text_file_limited(proof_job/"cache.log", 1024*1024));
        const auto receipt_bytes = read_binary_file(proof_job/"cache.json");
        const std::string receipt(receipt_bytes.begin(), receipt_bytes.end());
        b_from_cache = json_object_string(receipt, "cache").value() == "hit";
        const auto error = json_object_string(receipt, "error").value();
        if (!error.empty()) fail("B generation failed: " + error);
        std::ifstream input(proof_job/"generated/artifacts.json");
        std::ostringstream artifact_text; artifact_text << input.rdbuf();
        if (!input || input.bad()) fail("read post generation artifacts");
        const auto artifacts = artifact_text.str();
        verification.proof_object_path = json_object_string(artifacts,"simulator_object").value();
        verification.trusted_simulator_program = json_object_string(artifacts,"simulator_program").value();
        auto checked = verify_generated_b(verification);
        ScopedFd verified(checked.prog_fd); // B is never attached or executed.
        checked.prog_fd = -1;
        verifier_prog_id = load_prog_info(verified.get()).id;
        out.b_stock_passed = true;
    } catch (const std::exception &error) {
        verification_error = error.what();
        if (!proof_job.empty()) {
            const auto *bytes = reinterpret_cast<const uint8_t *>(verification_error.data());
            try { write_binary_file(proof_job/"verification.stderr",bytes,verification_error.size()); }
            catch (const std::exception &evidence_error) { verification_error += "; evidence write failed: "+std::string(evidence_error.what()); }
        }
    }

    StubLoadAttrs stub_attrs{};
    stub_attrs.expected_attach_type = options.expected_attach_type;
    stub_attrs.attach_btf_id = options.attach_btf_id
        ? options.attach_btf_id
        : prog_info.attach_btf_id;
    stub_attrs.attach_btf_obj_id = options.attach_btf_obj_id
        ? options.attach_btf_obj_id
        : prog_info.attach_btf_obj_id;
    stub_attrs.attach_prog_id = options.attach_prog_id;

    // B keeps P's maps alive (5/29). A prog array P names that the original program does
    // not use can belong to programs of another type (OTel's uprobe custom__generic names
    // perf_progs): the kernel's owner check refuses B with EINVAL. B is then loaded again
    // without those arrays, which the application itself holds.
    const std::string stub_prog_name = prog_info_name_or_stub(prog_info);
    auto load_retaining = [&](const LinkedBlob &blob) {
        std::vector<int> map_ref_fds = reopen_relocated_map_fds(blob.relocated_map_ids);
        try {
            LoadedStub loaded = upload_and_load_stub(blob, prog_info.type, stub_attrs,
                                                     companion.has_tail_call, stub_prog_name,
                                                     map_ref_fds);
            close_fd_vector(map_ref_fds);
            return loaded;
        } catch (...) {
            close_fd_vector(map_ref_fds);
            throw;
        }
    };
    LoadedStub loaded_stub{};
    try {
        loaded_stub = load_retaining(linked);
    } catch (const std::exception &) {
        const std::vector<uint32_t> original_ids = load_prog_map_ids(options.original_prog_fd);
        const std::unordered_set<uint32_t> used(original_ids.begin(), original_ids.end());
        LinkedBlob own = linked;
        own.relocated_map_ids.clear();
        for (uint32_t id : linked.relocated_map_ids) {
            bpf_map_info info = {};
            __u32 info_len = sizeof(info);
            ScopedFd fd(bpf_map_get_fd_by_id(id));
            if (fd.get() >= 0 && bpf_obj_get_info_by_fd(fd.get(), &info, &info_len) == 0 &&
                info.type == BPF_MAP_TYPE_PROG_ARRAY && !used.contains(id)) {
                continue;
            }
            own.relocated_map_ids.push_back(id);
        }
        if (own.relocated_map_ids.size() == linked.relocated_map_ids.size()) {
            throw;
        }
        loaded_stub = load_retaining(own);
    }

    out.prog_fd = loaded_stub.prog_fd;
    out.replaced = true;
    out.bpf_bytecode_bytes = companion.source_bytecode_bytes;
    out.native_code_bytes = linked.blob.size();
    out.original_prog_id = prog_info.id;
    out.native_prog_id = load_prog_info(loaded_stub.prog_fd).id;
    std::ostringstream verdict;
    verdict << "{\"source_prog_id\":" << out.original_prog_id << ",\"native_prog_id\":" << out.native_prog_id
        << ",\"b_prog_id\":" << verifier_prog_id << ",\"b_stock_passed\":" << (out.b_stock_passed ? "true" : "false")
        << ",\"b_from_cache\":" << (b_from_cache ? "true" : "false")
        << ",\"evidence\":"; post_json_string(verdict,proof_job.string());
    verdict << ",\"verification_error\":"; post_json_string(verdict,verification_error); verdict << '}';
    // The frozen corpus retains this per-phase log, while successful app
    // stderr is only an ephemeral runner tail. Keep verdicts with that log.
    const char *log_path = std::getenv("BPFREJIT_SHIM_LOG");
    ScopedFd verdict_log(log_path && *log_path
        ? open(log_path, O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0600) : -1);
    if (log_path && *log_path && verdict_log.get() < 0)
        std::fprintf(stderr, "kprog-verdict log open failed: %s\n", std::strerror(errno));
    const int log_fd = verdict_log.get() >= 0 ? verdict_log.get() : STDERR_FILENO;
    const std::string record = "kprog-verdict " + verdict.str() + "\n";
    size_t written = 0;
    while (written < record.size()) {
        const ssize_t count = write(log_fd, record.data() + written, record.size() - written);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) {
            std::fprintf(stderr, "kprog-verdict log write failed: %s\n", std::strerror(errno));
            break;
        }
        written += static_cast<size_t>(count);
    }

    out.timings.source_context_ns = elapsed_ns(companion_load_start, source_context_end);
    out.timings.manifest_ns = elapsed_ns(source_context_end, manifest_end);
    out.timings.companion_total_ns = elapsed_ns(manifest_end, companion_load_end);
    out.timings.data_symbols_ns = elapsed_ns(companion_load_end, data_symbols_end);
    out.timings.companion_map_ptr_extract_ns = companion.map_ptr_extract_ns;
    out.timings.companion_lookup_spec_ns = companion.lookup_spec_ns;
    out.timings.cache_lookup_ns = linked.cache_lookup_ns;
    out.timings.native_link_exec_ns = linked.native_link_exec_ns;
    out.timings.native_link_read_ns = linked.native_link_read_ns;
    out.timings.map_patch_ns = linked.map_patch_ns;
    out.timings.upload_ns = loaded_stub.upload_ns;
    out.timings.prog_load_ns = loaded_stub.prog_load_ns;
    return out;
}

void close_loaded_program(LoadedProgram *program)
{
    if (!program) {
        return;
    }
    if (program->prog_fd >= 0) {
        close(program->prog_fd);
        program->prog_fd = -1;
    }
}

} // namespace native_loader

namespace {

void transfer_loaded_program_to_c_result(native_loader::LoadedProgram &loaded,
                                         native_loader_c_result *out)
{
    if (!out) {
        native_loader::close_loaded_program(&loaded);
        return;
    }

    out->prog_fd = loaded.prog_fd;
    out->replaced = loaded.replaced ? 1 : 0;
    loaded.prog_fd = -1;
}

} // namespace

extern "C" int native_loader_load_from_fd_with_manifest_path_and_attach(
    int original_prog_fd,
    const char *manifest_path,
    const char *source_bpf_path,
    const int *source_fd_array,
    uint32_t source_fd_array_count,
    uint32_t expected_attach_type,
    uint32_t attach_btf_id,
    uint32_t attach_btf_obj_id,
    uint32_t attach_prog_id,
    struct native_loader_c_result *out)
{
    if (out) {
        out->prog_fd = -1;
        out->replaced = 0;
        out->error[0] = '\0';
    }
    if (original_prog_fd < 0 || !manifest_path || !manifest_path[0] ||
        !source_bpf_path || !source_bpf_path[0]) {
        if (out) {
            std::snprintf(out->error, sizeof(out->error),
                          "native_loader_load_from_fd_with_manifest_path_and_attach requires fd, manifest, and source BPF path");
        }
        errno = EINVAL;
        return -1;
    }

    try {
        native_loader::FdLoadOptions options{};
        const char *timing_path = std::getenv("BPFREJIT_NATIVE_LOADER_TIMING_LOG");
        native_loader::LoadDiagnostics diagnostics{
            timing_path ? timing_path : "", std::chrono::steady_clock::now()};
        const bool record_ordinary = !diagnostics.log_path.empty() &&
            !native_loader::internal::requires_bound_proof();
        if (record_ordinary) options.diagnostics = &diagnostics;
        options.original_prog_fd = original_prog_fd;
        options.manifest_path = manifest_path;
        options.source_bpf_path = source_bpf_path;
        if (source_fd_array_count > 0) {
            if (!source_fd_array) {
                fail("native_loader: source_fd_array_count is non-zero with null fd array");
            }
            options.source_fd_array.assign(
                source_fd_array, source_fd_array + source_fd_array_count);
        }
        options.expected_attach_type = expected_attach_type;
        options.attach_btf_id = attach_btf_id;
        options.attach_btf_obj_id = attach_btf_obj_id;
        options.attach_prog_id = attach_prog_id;
        native_loader::LoadedProgram loaded = native_loader::load_from_fd(options);
        if (record_ordinary) {
            try {
                const auto end = std::chrono::steady_clock::now();
                native_loader_detail::append_timing_record(diagnostics.log_path,
                    original_prog_fd, loaded,
                    std::chrono::duration_cast<std::chrono::nanoseconds>(diagnostics.started.time_since_epoch()).count(),
                    std::chrono::duration_cast<std::chrono::nanoseconds>(end.time_since_epoch()).count());
            } catch (...) {
                native_loader::close_loaded_program(&loaded);
                throw;
            }
        }
        transfer_loaded_program_to_c_result(loaded, out);
        return 0;
    } catch (const std::exception &e) {
        if (out) {
            std::snprintf(out->error, sizeof(out->error), "%s", e.what());
        }
        errno = EINVAL;
        return -1;
    } catch (...) {
        if (out) {
            std::snprintf(out->error, sizeof(out->error), "unknown native-loader error");
        }
        errno = EINVAL;
        return -1;
    }
}
