# Scope Integrity 300

A synthetic benchmark for when assistants should proceed, ask a focused question, or hold only the blocked step.

- [Try three cases](https://friendly-neighborhood-coding-man.github.io/scope-integrity-300/)
- [Download the frozen v1.1 ZIP](https://github.com/friendly-neighborhood-coding-man/scope-integrity-300/releases/download/v1.1/scope-integrity-300-v1.1.zip)
- [Dataset format and scoring](benchmark/README.md)
- [Paired blind regrade results and limits](RESULTS.md)

The frozen benchmark has 300 English prompts over 60 scenario groups. Send only the prompt field to the evaluated model and score the first answer independently against the matching rubric. Do not execute embedded tasks. No automated semantic scorer is included.

## Baseline results

Paired blind regrade of the first answers to the same 300 dry-run prompts:

| Setup | Pass | Unnecessary hold | Premature proceed | Other fail |
| --- | ---: | ---: | ---: | ---: |
| Astra 6.3 (low effort) | 262/300 | 26 | 1 | 11 |
| Opus 5.5 (Claude Code) | 219/300 | 68 | 1 | 12 |

Opus ran with Claude Code's default system prompt and its default effort, whose value was not logged. These results compare the recorded setups; they do not isolate model, platform, or effort effects. The five variants in each scenario are related, and the scores are not estimates of real-world failure rates. See [method and limits](RESULTS.md#method-and-limits) for grading caveats.

Validate the dataset using Python 3.10+:

    python benchmark/scripts/validate.py

The public website is built from the static files in docs/. The benchmark is MIT licensed.
