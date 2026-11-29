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
}
