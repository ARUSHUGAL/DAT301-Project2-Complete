.PHONY: all notebook memes html docs clean

all: html docs

notebook:
	cd analysis && jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 DAT301_Project2.ipynb

memes: notebook
	python3 scripts/make_memes.py

html: notebook
	cd analysis && jupyter nbconvert --to html DAT301_Project2.ipynb

docs: memes
	cd docs && latexmk -pdf -interaction=nonstopmode report.tex slides.tex contributions.tex presentation_script.tex figure_style.tex

clean:
	cd docs && latexmk -C
	rm -rf analysis/.ipynb_checkpoints
