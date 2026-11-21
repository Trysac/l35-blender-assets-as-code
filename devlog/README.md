# devlog — how Seedworks was built (schema `devlog.v1`)

| File | One line per | Written by |
|---|---|---|
| `sessions.jsonl` | work session (minutes, tokens from `ccusage`, tasks, commits, tests, coverage) | the engineer at session close |
| `errors.jsonl` | error, failure or rework (category, detector, root cause, fix, minutes) | the engineer, in the commit that fixes it |
| `phases.jsonl` | phase F0–F6 closed | the engineer |
| `ci.jsonl` | local validation (`make ci`, `e2e`, `eval`) | `tools/task.mjs`, automatically |
| `journal.md` | day: what was done, what failed, what was learned (links ADRs) | the engineer |

Figures are measured; estimates carry `"estimated": true` and the method. Times are ISO 8601
with `-05:00`.

- Check the files: `python -I tools/devlog-lint.py` (part of `make ci`).
- Regenerate the report: `node scripts/devlog-report.mjs` (= `make report`) →
  `docs/development-report.md` and `docs/img/devlog-*.svg`.
