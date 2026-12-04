TECTONIC ?= tectonic
PANDOC   ?= pandoc
REFDOC   ?= ../Format_Tugas_Laporan_NLP.docx

.PHONY: pdf docx clean

pdf:
	$(TECTONIC) -X compile main.tex

docx:
	mkdir -p out
	$(PANDOC) main.tex --citeproc --csl=apa.csl --reference-doc=$(REFDOC) -o out/laporan.docx

clean:
	rm -rf out main.pdf
