ROOT := $(abspath ../../..)
LABEL ?= $@
.PHONY: before after
before after:
	python3 regression.py $@ $(LABEL)
