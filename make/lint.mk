# The free prose checks from CONTRIBUTING.md. Both run offline and call no model.
# `make -j2 lint` runs them at the same time.

PAGES = $(shell find docs -name '*.html' | sort)
# The Python section's wording belongs to miri-py, so a clarity finding there is
# fixed in the rule pages upstream. The voice check still reads it.
OWN_PAGES = $(filter-out docs/tools/house-rules/python/%,$(PAGES))

.PHONY: lint lint-voice lint-clarity
lint: lint-voice lint-clarity ## Run the free arghos checks on every page

lint-voice: build
	arghos lint --ban-em-dash --each --allow harness $(PAGES)

lint-clarity: build
	arghos lint --clarity-only $(OWN_PAGES)
