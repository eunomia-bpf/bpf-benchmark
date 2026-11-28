# Nine original defaults in the linked caller

The original default declarations, source rows, chunks, values and local
storage witnesses are reused. Their actual linked expression evaluations
and casts feed nine real stores, with writable access derived from the
same allocation. Twenty-seven source transitions reach the original next
statement and retain all nine typed readbacks.

One linked caller entry, both context callbacks, the five CB stores and
these default stores compose on the same execution and heap. Allocation-name
separation preserves both ABI pointers and all five CB words. Provider
traces, source temporaries, caller frame, access and allocation frontier
remain. Original interfaces are unchanged; later table/register/header
initialization and native/global correspondence remain open.
