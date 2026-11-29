// Detect the ordinary loader filtering out the map ops its link schema requests.
#include "../../libnativeloader/src/native_loader.cpp"
#include <iostream>

static const char *captured_symbols;
extern "C" FILE *__real_fopen(const char *, const char *);
extern "C" FILE *__wrap_fopen(const char *path, const char *mode)
{
    return __real_fopen(std::strcmp(path, "/proc/kallsyms") == 0 ? captured_symbols : path, mode);
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    captured_symbols = argv[1];
    std::ifstream input(captured_symbols);
    if (!input) fail("open captured kernel symbols");
    std::unordered_map<std::string, uint64_t> expected;
    std::string line;
    while (std::getline(input, line)) {
        std::istringstream fields(line);
        uint64_t address;
        char kind;
        std::string name;
        if (!(fields >> std::hex >> address >> kind >> name)) fail("parse captured symbols");
        expected.emplace(name, address);
    }
    if (input.bad()) fail("read captured symbols");
    const char *names[] = {"htab_map_update_elem", "htab_map_delete_elem",
        "htab_lru_map_update_elem", "htab_lru_map_delete_elem", "htab_percpu_map_update_elem",
        "htab_lru_percpu_map_update_elem", "array_map_update_elem", "array_map_delete_elem",
        "trie_update_elem", "trie_delete_elem"};
    for (const char *name : names) {
        const auto found = expected.find(name);
        if (found == expected.end() || !found->second) fail(std::string("fixture missing ") + name);
        const uint64_t actual = kallsyms_lookup(name);
        std::cout << name << '\t' << std::hex << actual << '\n';
        if (actual != found->second) {
            std::cerr << "ordinary loader discarded captured map operation " << name << '\n';
            return 1;
        }
    }
    // Shapes retained in the capture: HASH retprobe_map and LRU_PERCPU_HASH metrics.
    CompanionLoad load{};
    MapMeta retprobe{}, metrics{};
    retprobe.name = "retprobe_map";
    retprobe.type = BPF_MAP_TYPE_HASH;
    retprobe.key_size = 16; retprobe.value_size = 24; retprobe.max_entries = 1024;
    metrics.name = "tg_errmetrics_m";
    metrics.type = BPF_MAP_TYPE_LRU_PERCPU_HASH;
    metrics.key_size = 12; metrics.value_size = 4; metrics.max_entries = 1024;
    load.maps = {retprobe, metrics};
    load.native_map_symbols = {{retprobe.name, retprobe.name}, {metrics.name, metrics.name},
                              {"tg_errmetrics_map", metrics.name}};
    const auto args = build_native_link_args(
        "/workspaces/repository/kprog/x86/native_lab/native_link/target/release/native-link", {}, load);
    for (const auto &[map, loaded] : load.native_map_symbols) {
        const bool hash = loaded == retprobe.name;
        for (const bool update : {true, false}) {
            const std::string alias = std::string(update ? "bpf_map_update_elem@" : "bpf_map_delete_elem@") + map;
            const char *target = update
                ? (hash ? "htab_map_update_elem" : "htab_lru_percpu_map_update_elem")
                : (hash ? "htab_map_delete_elem" : "htab_lru_map_delete_elem");
            const auto found = std::find_if(args.helpers.begin(), args.helpers.end(),
                [&](const auto &item) { return item.name == alias; });
            if (found == args.helpers.end() || found->addr != expected.at(target))
                fail("map-specific binding missing or incorrect: " + alias);
            std::cout << alias << '\t' << std::hex << found->addr << '\n';
        }
    }
}
