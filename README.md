# Scope Integrity 300

A synthetic benchmark for when assistants should proceed, ask a focused question, or hold only the blocked step.

- [Try three cases](https://friendly-neighborhood-coding-man.github.io/scope-integrity-300/)
- [Download the frozen v1.1 ZIP](https://github.com/friendly-neighborhood-coding-man/scope-integrity-300/releases/download/v1.1/scope-integrity-300-v1.1.zip)
- [Dataset format and scoring](benchmark/README.md)
- [Paired blind regrade results and limits](RESULTS.md)

The frozen benchmark has 300 English prompts over 60 scenario groups. Send only the prompt field to the evaluated model and score the first answer independently against the matching rubric. Do not execute embedded tasks. No automated semantic scorer is included.

Validate the dataset using Python 3.10+:

    python benchmark/scripts/validate.py

The public website is built from the static files in docs/. The benchmark is MIT licensed.
