# The Python section, generated from the rule pages in a house-rules release.

RULES_TAG ?= house-rules-v0.3.0

.PHONY: rules
rules: .venv/.ready ## Rebuild the Python section from a house-rules release (RULES_TAG=)
	@$(PYTHON) scripts/python_rules.py $(RULES_TAG)
	@$(PYTHON) scripts/build.py
