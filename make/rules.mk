# The Python section, generated from the rule pages in a house-rules release.

RULES_TAG ?= house-rules-v0.2.0

.PHONY: rules
rules: ## Rebuild the Python section from a house-rules release (RULES_TAG=)
	@python3 scripts/python_rules.py $(RULES_TAG)
