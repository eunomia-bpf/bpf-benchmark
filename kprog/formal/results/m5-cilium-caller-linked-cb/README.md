# CB initialization in the actual linked caller

This proof uses the original five CB assignments, row expressions, offsets
and following source statement. Each actual linked-world Mint32 store
derives writable access from the same allocated ABI storage. Fifteen source
transitions execute all five stores and reach the original default setup.

The same linked caller entry and two actual context callbacks then compose
with those stores. Data/data_end pointer loads survive by disjoint byte
ranges. The final CB values, actual provider traces, caller frame, access,
allocation frontier and source temporaries remain attached to that execution.
The original APIs are unchanged. Later default/register/header initialization
and native/global correspondence remain open.
