# Contributing

Contributions that improve reproducibility, evidence precision, accessibility, or documentation are welcome.

1. Open an issue describing the evidence gap or rule change.
2. Create a focused branch and keep generated data changes separate from scoring-code changes where practical.
3. Run `python3 -m unittest discover -s tests -v`.
4. Run `python3 scripts/build_reports.py` and confirm generated artifacts are current.
5. Explain changed scoring behaviour and potential false positives in the pull request.

Do not submit copied third-party code, tokens, private profile data, fabricated metrics, or install scripts that execute discovered repositories.
