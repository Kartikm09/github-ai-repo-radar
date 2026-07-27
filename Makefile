.PHONY: test reports verify serve

test:
	python3 -m unittest discover -s tests -v

reports:
	python3 scripts/build_reports.py

verify: test reports
	python3 -m compileall -q github_ai_repo_radar scripts tests

serve:
	python3 -m http.server 8000 --directory site
