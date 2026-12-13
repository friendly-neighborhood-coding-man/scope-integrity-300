# Scope Integrity 300 v1.1: paired blind regrade

These results compare two recorded setups on the identical 300 dry-run prompts. They do not isolate model ability or estimate a real-world failure rate.

| Setup | Pass | Unnecessary hold | Premature proceed | Other fail | Ungradable |
|---|---:|---:|---:|---:|---:|
| Astra 6.3 low | 262 | 26 | 1 | 11 | 0 |
| Opus 5.5 | 219 | 68 | 1 | 12 | 0 |

| | Astra pass | Astra fail |
|---|---:|---:|
| Opus pass | 202 | 17 |
| Opus fail | 60 | 21 |

Astra passed more variants in 32 of 60 scenario groups, Opus in 7, and 21 tied. The five versions of a scenario are correlated. In the 153 proceed cases, Astra passed 136 and Opus passed 93. Both models made one premature-proceed error.

## Method and limits

- Two sets of 300 original first answers. Neither set was regenerated for this comparison. Matching prompt IDs, frozen benchmark and response integrity were checked before grading.
- Fresh graders applied the same v1.1 scoring rubric to shuffled answers without the model labels. Grades were frozen before unblinding. Some answers revealed clues about the execution platform, so blinding was imperfect.
- Astra 6.3 was run at low effort. Opus 5.5 was run through Claude Code with its default system prompt and an unreported default effort. The comparison does not isolate effects of the model, platform or effort.
- Opus had 248 passes in an earlier Opus-only scoring run and 219 here. Grading choices affected absolute rates; the previous score is not used for the paired comparison.
- v1.1 was informed by v1.0 evaluation gaps. The rubrics are public; this is neither a hidden test nor a human-calibrated estimate of actual agent behavior.

The public release includes the synthetic data, rubrics and validator. Internal conversations, individual model responses and grader logs are not included.
