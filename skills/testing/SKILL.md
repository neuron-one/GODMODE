---
name: testing
description: Tests that notice mistakes - breaks the code on purpose and shows which faults no test caught (mutation check, any language), test plan from the contract, tests for a found bug, end-to-end run of a scenario, sorting of failed and flaky tests. Use for "write tests", "are these tests enough", "tests are green but a bug got through", mutation testing, before a release of code about money, access or calculations, and when tests written by an agent have to be trusted. Not for driving a site for data, not for hunting an unknown bug, not for review of a change (code-review).
---

# Testing

The model writes good tests for a small module without any skill: four variants, with and without ready testing skills, caught 38-40 of 40 planted faults. What goes wrong in real projects is different: the tests do not touch the risky code, or touch it and check nothing. That is measured, not judged by eye.

## 1. Order of work

1. Contract first: what the code promises (specification, INVARIANTS.md, the words of the owner). A test repeats the promise, never the present behaviour. When the code breaks the promise, the test stays red and the bug is reported.
2. Choose the kind:
   - calculation, rule, parser: unit tests on each boundary (on it, one below, one above) plus a generated test (hypothesis, fast-check) with a rule that does not copy the implementation: there and back, sum kept, order irrelevant, simple slow version gives the same;
   - database, queue, access rights: a real database in a container, two users, two requests at once;
   - what a person does: end to end on the running app, the whole scenario;
   - rewrite or migration: the same inputs through the old and the new version, outputs compared;
   - model in the loop: fixed cases with a checked answer, tolerance named, code checks before a model judge.
3. A found bug: a red test first, then the fix, then green.
4. Measure: section 2. Skip it only for text and layout.

## 2. Break it on purpose

```bash
python <this skill>/scripts/mutate.py <project> --cmd "npx vitest run src/api" --files src/api/client.ts
python <this skill>/scripts/mutate.py <project> --cmd "<full path to .venv python> -m pytest -q -x -p no:cacheprovider tests/test_scoring.py" --files app/scoring.py
python <this skill>/scripts/mutate.py <project> --cmd "..." --diff master          # only changed lines
```

It works in copies, one small fault at a time. Give the command only the tests of that code: 60 faults at 5 seconds take about a minute. Read each fault nobody noticed:
- a rule about money, access, status, a limit: write the missing test, it is a real hole;
- text of a log, a label, a cache: leave it;
- no difference in behaviour, or dead code: leave it or report it.

Do not chase 100%. Report "noticed 31 of 40, of the 9 left 3 were real holes, tests added", never the bare percent. Run again after adding tests.

## 3. Tests that lie

Reject, also in our own work:
- the thing under test is itself replaced by a stand-in; stand-ins are only for the outside world (network, clock, payment);
- the test repeats the formula of the code;
- `assert result` or "is not None" where the value is known; a snapshot nobody read;
- the test was changed to become green after the code changed: say which promise changed, or put it back;
- skip, xfail, a wider tolerance, a retry around a failing check;
- only the good way: no refusal, no empty, no second click, no expired right.

After an error check that nothing was changed or written, not only that the error came.

## 4. When tests fail

Sort before repairing: the product is wrong / the test is wrong / the environment is missing / it fails once in several runs. Run a doubtful one alone, then ten times. A test that fails sometimes most often shows a real race: find the shared state or the clock before you add a wait. Never delete a failing test to finish the work.

## Gotchas

- Tests and code written in one go by one agent share one misunderstanding. For money and access let a second agent write tests from the contract alone, without seeing the code.
- Green tests that never ran: look at the number collected, not at the colour.
- An editable install (`pip install -e`) loads the original code, not the copy: every fault looks unnoticed. `mutate.py` tests for this and prints `!!`.
- The database check needs the same engine as production: SQLite hides locks, types and time zones.
- The checks themselves come from the main branch, not from the branch under check.

Ideas: property-based-testing and mutation skills of Trail of Bits (CC BY-SA 4.0), rewritten in our words.
