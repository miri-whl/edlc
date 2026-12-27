# The free prose checks from CONTRIBUTING.md. Both run offline and call no model.

PAGES := $(shell find . -name '*.html' -not -path './.*' | sort)

.PHONY: lint
lint: ## Run the free arghos checks on every page
	arghos lint --ban-em-dash --each --allow harness $(PAGES)
	arghos lint --clarity-only $(PAGES)
