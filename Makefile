PYTHON ?= python3
HUGO ?= hugo
PANDOC ?= pandoc
CONTENT_DIR := .build/content

.PHONY: preprocess build serve test clean new

preprocess:
	$(PYTHON) scripts/preprocess.py --pandoc $(PANDOC)

build: preprocess
	$(HUGO) --contentDir $(CONTENT_DIR) --gc --minify

serve: preprocess
	$(HUGO) server --contentDir $(CONTENT_DIR) --buildDrafts --disableFastRender

test:
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) scripts/preprocess.py --pandoc $(PANDOC)
	$(HUGO) --contentDir $(CONTENT_DIR) --buildDrafts --destination /tmp/academic-blog-test

new:
	@test -n "$(SLUG)" || (echo "Usage: make new SLUG=my-post" && exit 1)
	$(HUGO) new content "posts/$(SLUG)/index.md"
	@touch "content/posts/$(SLUG)/references.bib"
	@echo "Created content/posts/$(SLUG)/"

clean:
	rm -rf .build public resources/_gen
