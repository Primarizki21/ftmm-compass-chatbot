TECTONIC ?= tectonic
PANDOC   ?= pandoc
PYTHON   ?= python3
REFDOC   ?= reference.docx

.PHONY: pdf docx clean

pdf:
	$(TECTONIC) -X compile main.tex

docx:
	mkdir -p out
	$(PANDOC) main.tex --citeproc --csl=apa.csl --reference-doc=$(REFDOC) -o out/laporan.docx
	$(PYTHON) fix_docx_tables.py out/laporan.docx

clean:
	rm -rf out main.pdf
