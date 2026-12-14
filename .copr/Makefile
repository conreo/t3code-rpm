# Fedora COPR make_srpm hook.
# COPR invokes: make -f .copr/Makefile srpm outdir="<outdir>" spec="<spec>"
SHELL := /bin/bash
spec ?= t3code.spec
outdir ?= .

.PHONY: srpm
srpm:
	@set -euo pipefail; \
	spec_path="$(spec)"; \
	if [ ! -f "$$spec_path" ]; then \
	  echo "Spec file not found: $$spec_path" >&2; \
	  exit 1; \
	fi; \
	workdir="$$(mktemp -d)"; \
	trap 'rm -rf "$$workdir"' EXIT; \
	mkdir -p "$$workdir/SOURCES" "$(outdir)"; \
	rpmspec -P "$$spec_path" | awk '/^Source[0-9]*:[[:space:]]*https?:\/\// { print $$2 }' | while IFS= read -r raw; do \
	  url="$${raw%%#/*}"; \
	  if [ "$$raw" != "$$url" ]; then \
	    fname="$${raw#*#/}"; \
	  else \
	    fname="$${url##*/}"; \
	  fi; \
	  echo "Downloading $$fname from $$url"; \
	  curl -fsSL --retry 3 --retry-delay 5 -o "$$workdir/SOURCES/$$fname" "$$url"; \
	done; \
	rpmbuild -bs \
	  --define "_topdir $$workdir" \
	  --define "_sourcedir $$workdir/SOURCES" \
	  --define "_srcrpmdir $(outdir)" \
	  --define "_source_payload w0.gzdio" \
	  "$$spec_path"
