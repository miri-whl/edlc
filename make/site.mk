# Serve the site on this machine. miri-py's docs use ports 8000 and 8001.

PORT ?= 8010

.PHONY: site
site: build ## Build and serve the site locally until Ctrl-C (PORT=8010)
	@echo "EDLC site: http://localhost:$(PORT)/"
	@python3 -m http.server $(PORT) --bind 127.0.0.1 --directory docs
