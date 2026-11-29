// Catch a second load observing a partially populated ordinary symbol cache.
#include "../../libnativeloader/src/native_loader.cpp"
#include <condition_variable>
#include <future>
#include <iostream>
#include <mutex>

static const char *captured_symbols;
static FILE *captured_input;
static bool pause_next, paused, release_reader;
static std::mutex pause_mutex;
static std::condition_variable pause_changed;

extern "C" FILE *__real_fopen(const char *, const char *);
extern "C" char *__real_fgets(char *, int, FILE *);
extern "C" FILE *__wrap_fopen(const char *path, const char *mode)
{
    if (std::strcmp(path, "/proc/kallsyms") != 0) return __real_fopen(path, mode);
    captured_input = __real_fopen(captured_symbols, mode);
    return captured_input;
}

extern "C" char *__wrap_fgets(char *line, int size, FILE *input)
{
    if (input == captured_input && pause_next) {
        std::unique_lock<std::mutex> lock(pause_mutex);
        paused = true;
        pause_changed.notify_all();
        pause_changed.wait(lock, [] { return release_reader; });
        pause_next = false;
    }
    char *result = __real_fgets(line, size, input);
    if (result && input == captured_input && std::strstr(line, " bpf_map_lookup_elem\n"))
        pause_next = true;
    return result;
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    captured_symbols = argv[1];
    std::ifstream fixture(captured_symbols);
    if (!fixture) fail("open captured symbols");
    uint64_t expected = 0;
    bool anchor_seen = false;
    std::string line;
    while (std::getline(fixture, line)) {
        std::istringstream fields(line);
        uint64_t address;
        char kind;
        std::string name;
        if (!(fields >> std::hex >> address >> kind >> name)) fail("parse captured symbols");
        if (name == "bpf_map_lookup_elem") anchor_seen = address != 0;
        if (name == "htab_map_update_elem") {
            if (!anchor_seen) fail("fixture needs lookup before update");
            expected = address;
            break;
        }
    }
    if (fixture.bad() || !expected) fail("fixture missing ordered nonzero symbols");

    auto first = std::async(std::launch::async, [] { return kallsyms_lookup("htab_map_update_elem"); });
    {
        std::unique_lock<std::mutex> lock(pause_mutex);
        pause_changed.wait(lock, [] { return paused; });
    }
    auto second = std::async(std::launch::async, [] { return kallsyms_lookup("htab_map_update_elem"); });
    const bool returned_early = second.wait_for(std::chrono::milliseconds(200)) == std::future_status::ready;
    {
        std::lock_guard<std::mutex> lock(pause_mutex);
        release_reader = true;
    }
    pause_changed.notify_all();
    const auto a = first.get(), b = second.get();
    std::cout << "returned_before_reader_finished=" << returned_early
              << " first=" << std::hex << a << " second=" << b << " expected=" << expected << '\n';
    return a == expected && b == expected ? 0 : 1;
}
