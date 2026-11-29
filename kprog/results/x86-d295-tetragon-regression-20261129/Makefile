.PHONY: cilium-timeout placement layout tetragon-policy tail-updates load-activity
cilium-timeout:
	python3 cilium_timeout.py

placement:
	python3 placement.py

layout:
	python3 layout.py

tetragon-policy:
	python3 ../core-header-route-20261128/review_policy_work.py x86-check-tail-bounds-branches-20261129 x86-tail-bounds-branches-policy-20261129

tail-updates:
	python3 tail_updates.py

load-activity:
	python3 compare_load_activity.py

.PHONY: tail-code
tail-code:
	python3 tail_code.py

.PHONY: tail-helpers
tail-helpers:
	python3 tail_helpers.py
