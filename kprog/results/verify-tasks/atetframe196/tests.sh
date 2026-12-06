#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-atetframe196
export PYTHONPATH="$PWD/kprog/arm64:$PWD/kprog"
python3 -m unittest kprog.arm64.test_ascii_case_select > /workspaces/kprog-raw/atetframe196/test_ascii_case_select.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_bounded_compare_induction > /workspaces/kprog-raw/atetframe196/test_bounded_compare_induction.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_frame_index_spills > /workspaces/kprog-raw/atetframe196/test_frame_index_spills.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_map_value_provenance > /workspaces/kprog-raw/atetframe196/test_map_value_provenance.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_map_value_tags > /workspaces/kprog-raw/atetframe196/test_map_value_tags.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_sp_writeback_ranges > /workspaces/kprog-raw/atetframe196/test_sp_writeback_ranges.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_spill_half_storage > /workspaces/kprog-raw/atetframe196/test_spill_half_storage.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_spill_register_aliases > /workspaces/kprog-raw/atetframe196/test_spill_register_aliases.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_spill_tag_identity > /workspaces/kprog-raw/atetframe196/test_spill_tag_identity.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_stack_index_provenance > /workspaces/kprog-raw/atetframe196/test_stack_index_provenance.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_stack_release_lifetimes > /workspaces/kprog-raw/atetframe196/test_stack_release_lifetimes.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_stack_restore_decode > /workspaces/kprog-raw/atetframe196/test_stack_restore_decode.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_typed_restore_selector > /workspaces/kprog-raw/atetframe196/test_typed_restore_selector.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_word_copy_induction > /workspaces/kprog-raw/atetframe196/test_word_copy_induction.log 2>&1 < /dev/null
python3 -m unittest kprog.arm64.test_zero_spill_paths > /workspaces/kprog-raw/atetframe196/test_zero_spill_paths.log 2>&1 < /dev/null
printf "complete\n" > /workspaces/kprog-raw/atetframe196/tests.done
