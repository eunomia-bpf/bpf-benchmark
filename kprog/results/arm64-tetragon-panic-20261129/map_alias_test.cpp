// Detect a same-prefix outer map being accepted as a per-CPU scratch map.
#include "../../libnativeloader/src/native_loader.cpp"
#include <cassert>

int main()
{
    CompanionLoad load{};
    NativeMapRule rule{};
    rule.pattern = "string_prefix_maps_heap";
    rule.native_symbol = rule.pattern;
    rule.shape = NativeMapShape{BPF_MAP_TYPE_PERCPU_ARRAY, 4, 260, 1};
    load.map_rules.push_back(rule);
    MapMeta outer{};
    outer.name = "string_prefix_m";
    outer.type = BPF_MAP_TYPE_ARRAY_OF_MAPS;
    outer.key_size = 4;
    outer.value_size = 4;
    outer.max_entries = 8;
    outer.kernel_addr = 0x1111;
    load.exact_map_addrs.emplace(outer.name, outer);
    if (find_exact_map_meta(load, rule.pattern) != nullptr)
        fail("truncated outer map was accepted as the per-CPU scratch map");
    MapMeta scratch = outer;
    scratch.name = rule.pattern;
    scratch.type = BPF_MAP_TYPE_PERCPU_ARRAY;
    scratch.value_size = 260;
    scratch.max_entries = 1;
    scratch.kernel_addr = 0x2222;
    load.exact_map_addrs.emplace(scratch.name, scratch);
    const MapMeta *selected = find_exact_map_meta(load, rule.pattern);
    if (!selected || selected->kernel_addr != scratch.kernel_addr)
        fail("full scratch-map identity did not win over the truncated outer map");
    return 0;
}
