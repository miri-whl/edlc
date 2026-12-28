# Makefile for the EDLC site. The targets live in make/, one file per topic.

.DEFAULT_GOAL := help

include make/build.mk
include make/site.mk
include make/lint.mk
include make/rules.mk

.PHONY: help
help: ## Show this help
	@grep -hE '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-11s %s\n", $$1, $$2}'
