# Build docs/ from src/. The first run makes .venv with what requirements.txt names.

PYTHON := .venv/bin/python

.venv/.ready: requirements.txt
	@python3 -c 'import sys; sys.exit(sys.version_info < (3, 11) and "The build needs Python 3.11 or newer.")'
	@python3 -m venv .venv
	@$(PYTHON) -m pip install --quiet --disable-pip-version-check -r requirements.txt
	@touch $@

.PHONY: build
build: .venv/.ready ## Build docs/ from src/
	@$(PYTHON) scripts/build.py

.PHONY: links
links: build ## Check every link inside the site
	@$(PYTHON) scripts/check_links.py

.PHONY: check-docs
check-docs: build ## Fail if docs/ is out of step with src/
	@$(PYTHON) scripts/check_docs.py

.PHONY: hooks
hooks: .venv/.ready ## Turn on the commit and push hooks in this clone
	@.venv/bin/pre-commit install
