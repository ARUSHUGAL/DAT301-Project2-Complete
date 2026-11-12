.PHONY: all notebook html docs clean

all: html docs

notebook:
	cd analysis && jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 DAT301_Project2.ipynb

html: notebook
	cd analysis && jupyter nbconvert --to html DAT301_Project2.ipynb

docs: notebook
	cd docs && latexmk -pdf -interaction=nonstopmode project_plan.tex contributions.tex report.tex slides.tex phase3_final.tex presentation_script.tex peer_feedback_worksheet.tex

clean:
	cd docs && latexmk -C
	rm -rf analysis/.ipynb_checkpoints
