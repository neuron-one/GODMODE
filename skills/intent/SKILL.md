---
name: intent
description: Intent files for large or client work - intent.md interview, plan.md, close with file drift + script-computed proof (PROVEN/PARTLY/NOT, canary). Not for small edits (plan mode) or in-chat contracts (/goal).
argument-hint: capture <task> | plan <slug> | check <slug>
model: opus
effort: high
---

# Intent files (AI-native SDLC, tiered)

Adapted from Anthropic's AI-native SDLC playbook (claude.com/blog/the-ai-native-sdlc-playbook, 2026-08-21): intent, spec and plan live as committed files, not in chat, so a dead session loses nothing and the last step can check the result against what was asked.

Mode: $ARGUMENTS

## When to use (tiers)

1. Trivial (one file, obvious): nothing. Stop.
2. Medium (3+ steps, one session): plan mode only. Stop.
3. Large, multi-session or client work (anything a client will judge): this skill, all three modes.

## Layout

In the repository of the product:

```
intent/<YYYY-MM-DD>-<slug>/
  intent.md   what and why, in the originator's words
  spec.md     optional: only when brand, security or UX policies constrain the work
  plan.md     how: files, order, risks, proof
  check.md    drift check result
```

Commit each file when it is accepted. The commit chain is the audit trail.

## Mode `capture <task>`

0. Look before you ask: read STATUS.md, the handoff, the files and earlier conversation the task touches. Never ask what the project already answers.
1. Interview the originator like an analyst, not a coder. Run the `/challenge-plan` process on the task (premises, ambiguity, gaps, hardest questions first). Ask about the problem and the outcome, never about implementation. Rules from obra/superpowers brainstorming:
   - one question per message, built on the last answer or on something found;
   - open questions first, their words carry intent a menu cannot; AskUserQuestion menus only to choose between known options or when they are stuck;
   - a concrete proposal with its reason often beats a question;
   - as soon as one part is clear, play it back in 150-250 words: what they said goes in as theirs, anything filled in is marked "our proposal" with the reason; end by asking what is wrong or missing.
2. Draft `intent.md` from [templates/intent.md](templates/intent.md). Rules:
   - originator's words; no stack, no files, no design;
   - every Constraint is checkable later (a fresh agent can say met / not met);
   - unknowns go to Open questions, never get guessed;
   - a default they never heard is one they could not reject: every filled-in point is marked as our call.
3. Builder check on the draft: [references/builder-check.md](references/builder-check.md), reader = an analyst who will plan the work. One round of their questions.
4. Show the draft. The originator corrects it. Repeat until they accept.
5. Set Status: accepted, commit. Do not start the plan in the same turn.

## Mode `plan <slug>`

1. Read `intent.md` (and `spec.md` if present) from the folder. Nothing else is the source of truth.
2. Lay out the approaches in a message of their own before writing the plan: generate several, drop the ones that work against the intent or that existing code rules out, show the 2-3 left with their trade-offs, recommendation first. The owner picks. If there is genuinely one sensible way, say why the others do not fit.
3. Enter plan mode. Write `plan.md` from [templates/plan.md](templates/plan.md), with an Approaches section (options, trade-offs, which was picked and why). Record `Base commit:` = `git rev-parse HEAD`.
4. Interrogate the plan before showing it:
   - What could this break?
   - Which step is riskiest, and how is it de-risked?
   - What was considered and rejected, and why?
5. Builder check on `plan.md` ([references/builder-check.md](references/builder-check.md), reader = an engineer): iterate until an engineer who never saw this conversation could implement from the files alone. Open questions from the intent are either answered or listed as blockers.
6. The owner approves, commit. Implement in a fresh session that starts by reading intent.md and plan.md. A throwaway spike the owner agreed to may be built earlier; keeping what it produced is a new request that goes through the plan.

During implementation: when the work departs from the plan, update `plan.md` (Deviations section) in the same commit as the code. A silent deviation is what makes the next agent treat code as the truth.

## Mode `check <slug>`

Run before saying done. Executor is not the checker.

1. Deterministic file drift:
   ```bash
   python <this skill>/scripts/plan_drift.py intent/<folder>/plan.md
   ```
   It lists files changed since the base commit that the plan does not name, and planned files never touched. Exit 1 on any drift.
2. Every unplanned file is either explained in Deviations or reverted. Every untouched planned file is either done elsewhere (say where) or a gap.
3. Proof computed by script (method of Anthropic's code-modernization plugin):
   ```bash
   python <this skill>/scripts/proof_verdict.py intent/<folder>/plan.md
   ```
   - clean run: results file deleted, counts read from the runner's JUnit XML; zero tests executed = NOT PROVEN;
   - every Constraint id (`C1`...) maps to a test or to `manual`; a test absent from the results or skipped = "named, not run";
   - canary: the plan's line is broken on purpose, tests must go red, the file is restored byte for byte from a backup.

   Writes `proof.json`. Verdict PROVEN / PARTLY PROVEN / NOT PROVEN, recomputed every run. Never type counts by hand.
   `manual` items are listed as waiting for a person and never ticked by an agent.
4. Semantic check by a fresh subagent (general-purpose, clean context). Give it only: intent.md, plan.md, proof.json, the output of `git diff <base>..HEAD`, and the `/verify-deep` method. It answers per item with evidence:
   - each Constraint: met / violated / unresolved;
   - the Proposed outcome: achieved / partial / not;
   - each item under "Other checks" in plan.md: run it, quote the result.
5. Write `check.md` from [templates/check.md](templates/check.md), commit with the last change.
6. Final verdict = the script verdict, which the other checks can only lower:
   - unexplained drift or a violated Constraint -> NOT PROVEN;
   - an unresolved Constraint or a partial outcome -> at most PARTLY PROVEN.

   Never round up. Report what is missing and what waits for a person.

Self-test of the proof script (needs pytest): `python scripts/selftest_proof.py`, 6 cases.

## Metrics (cheap)

Count per project from git: intents written, intents whose Constraints changed after plan.md was committed (intent drift), checks that failed first time. Rising drift means capture interviews are too short.
