# The free prose checks from CONTRIBUTING.md. Both run offline and call no model.
# `make -j2 lint` runs them at the same time.

PAGES := $(shell find . -name '*.html' -not -path './.*' | sort)

.PHONY: lint lint-voice lint-clarity
lint: lint-voice lint-clarity ## Run the free arghos checks on every page

lint-voice:
	arghos lint --ban-em-dash --each --allow harness $(PAGES)

lint-clarity:
	arghos lint --clarity-only $(PAGES)
