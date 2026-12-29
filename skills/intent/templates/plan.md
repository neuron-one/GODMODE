# Plan: <short name>

Intent: intent.md (accepted <YYYY-MM-DD>)
Base commit: <sha from git rev-parse HEAD>
Status: draft | approved | done

## Approaches
The 2-3 options shown to the owner, their trade-offs, which one was picked and why. Our calls marked as ours.

## Files that change
One path per line in backticks. A directory ends with / and covers everything under it.
- `path/to/file.ext` - what changes

## Order of work
1. <step> - done when <observable>

## Risks
- What could break: <...>
- Riskiest step: <n>, de-risked by <...>
- Rejected alternatives: <option> - <why not>

## Proof
Read by scripts/proof_verdict.py. The runner writes JUnit XML (pytest --junitxml, jest-junit, vitest --reporter=junit, gotestsum).
Test command: `<command that runs the full suite and writes the results file>`
Test results: `<path/to/junit.xml>`
Canary: `<path/to/changed_file:LINE>` -> `<replacement line that must make tests fail>`
Every intent Constraint, by id: a test as the runner names it, or manual with how a person checks it.
- C1: `<tests/test_x.py::test_name>`
- C2: manual - <who checks what>
Other checks:
- <command> -> <expected result>

## Deviations
Filled during implementation, in the same commit as the code that deviates.
- <YYYY-MM-DD> <what changed vs plan and why>
