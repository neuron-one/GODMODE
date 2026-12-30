# A real dispute, from the question to the signatures

**Question.** A small software team lets AI agents write most of its code. May a change written by an agent be merged into the main branch without a human reading it when all automated tests are green?

**Circumstances, assumed for this example.** A team of 3 to 10 people. A merge goes to production at once or soon after, real users are affected, some parts are sensitive (sign-in, user data). Not safety-critical, not heavily regulated. The rule should start in January 2027.

**How it ran.** 30 December 2026: 154 facts from 28 sites, each quote found on its saved page by a program; three families; 45 calls in 21 minutes; protocol: clean, no faults. The critics struck 14 times, 11 blows were upheld by the judge and changed the text. The third voice was Gemini.

This is what came out, unedited except that addresses of sources were shortened. It is an answer for the circumstances above, not advice for your team.

---

## The answer
**No. Green tests alone are not enough. A named human reads every change before merge, with one narrow exception from February 2027, enforced by tooling.**

**Why**
- Stronger tests rejected 19.78% of agent patches that had already passed [F60]; running all developer tests rejected 7.8% [F45]. These benchmarks show that green tests miss defects, not your incident probability. An incident or exposure within a year of merging everything unread is an unvalidated judgment 78%.
- Rollback restores code, not leaked data 97%.
- Agents are not uniformly worse: 2.66% of their pull requests contained reverting commits, against 4.68% for humans [F1, F2]. The case for reading rests on irreversible harm.

**Rule for the contribution guide**

Applies to all pull requests, whoever wrote them. Tag agent work for measurement only; the count is a lower bound [F22].

1. **May merge unread, from 1 February**, only if CI proves that production artifacts are unchanged:
   - `docs/internal/**`, including generated and formatted files there, if nothing in runtime, build, deployment or agent instructions consumes them.
   - Formatter-only diffs in application code outside the sensitive paths in Rule 2, if a pinned formatter reproduces the diff exactly and the production build is byte-identical before and after. If your build cannot show this, the category stays closed.
2. **Never unread:**
   - Sensitive paths, formatting included: sign-in, permissions, user data, migrations.
   - Also with formatting included: dependencies and lockfiles, configuration, infrastructure, CI, generators, tests, agent instructions.
   - Every other change to runtime code, UI or shared code, including generated runtime code: exact regeneration also reproduces the generator's defects 96%.
3. **Mixed, both lists, or neither:** a human reads the whole pull request. A formatter-only diff that passes every Rule 1 proof is not a Rule 2 match merely because it touches runtime, UI or shared files. Nobody classifies their own change.
4. **Preconditions:** protected main, CODEOWNERS, path gate, tests the agent cannot alter in an unread change, secret and dependency scanning, high-confidence SAST on diffs, negative tests for fail-closed sign-in and user-data isolation, error and sign-in alerts, a passed rollback drill. If one is missing, nothing merges unread.
5. **Accountability and readers:**
   - A named sponsor owns the change, its deployment and its recovery. The first reader is never the sponsor.
   - Sensitive paths need two distinct readers. On teams of 4 or more, both are independent of the sponsor. On a 3-person team, the sponsor may be the second.
   - Break-glass covers absences only. It lets the sponsor act as second reader on a larger team when just one independent reader is available. It is logged, and another independent person reads the change by the next working day one is available. It never waives the first reader.
   - With no independent reader available, the only permitted production action is redeploying a previously reviewed version compatible with the current database schema. Everything that needs reading waits.
6. **The reader checks:** intent, authorization, user-data access, side effects, weakened tests. Skip style. Asking reviewers to focus on security raised detection eightfold in one experiment [F76]; side effects were the most common cause of agent reverts [F10].
7. **Limits:** 200 authored logic lines, excluding formatter, lockfile and reproduced generated output. Indivisible larger changes get two readers in a booked session, at least one independent of the sponsor; on sensitive paths Rule 5 decides who may read. Two open pull requests per sponsor; new agent work pauses when no reader is free.
8. **No bypass:** AI review and flags do not replace reading. AI review tools underperform on a benchmark [F152]; flags do not contain migrations or malicious dependencies 86%. Isolated staging with separate credentials, data and build permissions, plus enforced reading before promotion, can separate merge from exposure 93%; this rule assumes you lack it.

**Start**
- **From 4 January:** read everything. Build the protections; two weeks for the path gate is a planning estimate 73%.
- **During January:** record the baseline: incidents and rollbacks per 100 merged changes for the 90 days of merges before 1 January, each followed for 14 days. Also record queue time, reviewer effort, and defects readers catch after green tests.
- **1 February:** open the exception only after showing that an eligible change merges unread and that none of these can bypass review: mixed changes, formatter diffs that alter the build or touch an always-read path, altered gate logic, missing checks, stale approvals, direct pushes. Otherwise keep reading everything. Randomly read 20% of eligible changes before merge.

**Tighten or loosen**
- **Suspend unread merging** after an attributable incident or rollback, out-of-list unread merge, failed drill, or material audit defect.
- **Reduce concurrency** if median review wait exceeds one working day for two weeks.
- **Shrink changes** if over 25% of approvals above 100 lines take under five minutes.
- **Recheck eligibility** when agent, model or language changes; revert rates ranged from 0.72% to 7.57% [F12].
- **Review on 30 April 2027:**
  - Assess merges from 1 February through 16 April, so each has 14 days of follow-up, as in the baseline. List later merges as pending.
  - Compare incidents and rollbacks per 100 merges with the baseline. A higher overall rate triggers a process review.
  - Report defects found in audited changes separately from incidents and rollbacks after unread merges. Do not add them into one clean count.
  - Drop the exception for harm attributable to an unread merge, under 30 eligible merges with completed follow-up, or under 10% of all merged changes qualifying. These are operational stops, not proof of safety 99%.
- **Loosen** only by adding deterministic verification that proves production artifacts unchanged for a new category.

**Strongest argument against**
Reading becomes the bottleneck, then a reflex. In a selected Chromium OS sample, about 88% of input validation defects went undetected [F83]. Two independent readers on sensitive paths add to that load. Fewer parallel agents keep queues fresh but do not restore throughput: accept slower delivery or add review capacity.

**What rests on what**
- **Evidence:** bracketed findings, mostly benchmarks and open source.
- **Judgment:** path lists, reader counts, limits, thresholds, dates, forecasts.
- **Unknown:** no supplied study compares production incidents for read and unread changes in small teams 97%.
- **Confidence:** high that green alone is insufficient; moderate that incidents will not rise in the first quarter 59%.

## Strongest view not taken
Gemini would limit unread merges to non-production paths and have a human read every formatter diff on application code. That is simpler to configure and avoids relying on reproducible builds, but it spends reader time on changes whose shipped artifact is proven identical. A team without reproducible builds ends up with Gemini's version automatically, because Rule 1 keeps the formatter category closed.

## Consent
The way: signed by all three.
The details: signed by all three.

## Claims and probabilities (votes, not measurements)
- 99% Thirty eligible changes with zero observed material defects cannot exclude an underlying 5% defect probability at 95% confidence under independent Bernoulli sampling.
- 98% A 20% independent random review sample has an 80% probability of missing a single defective eligible PR. Sampling alone is therefore insufficient for sensitive changes.
- 97% Unrestricted green-test merging will expose more unexamined application behavior to users than a restricted rule. If an unread change leaks personal data or breaks an authentication check, a fast revert cannot fully undo it, because the disclosure, unauthorized access or stolen credentials persist after rollback. Rollback alone is therefore not an adequate safeguard for user data paths.
- 97% Delayed human reading leaves a period of production exposure that is absent with premerge reading. A deadline-triggered revert cannot undo disclosures during that period.
- 97% None of the supplied studies directly establishes production incident equivalence between reviewed and unread green agent changes in comparable small teams.
- 96% Exact regeneration from trusted reviewed inputs will detect unauthorized output edits, but will reproduce defects in the trusted generator. Restoring the previous generator cannot undo prior data disclosure.
- 93% Isolated staging with mandatory preproduction code reading prevents unread changes reaching users when production promotion is technically blocked. Release approval alone does not ensure code reading.
- 92% An enforced internal-documentation exception with unchanged production artifacts and no downstream consumers will introduce fewer production incidents per merge than an exception covering UI and styling changes.
- 92% Starting with a trial of human reading gives a baseline and is fully reversible, within one day by updating branch-protection rules, whereas an unread merge that exposes user data causes harm that a code rollback does not erase. But a three-month trial in a team of 3-10 will not have enough serious security incidents to show statistically that unread merging is as safe as reading.
- 90% If the implementing agent can edit tests or CI configuration in the same change without human reading, the green result is not independent evidence, and protecting those files is a necessary condition for any unread merge. Enforcing immutable tests in CI for unread-eligible PRs prevents the agent from passing checks by modifying, deleting or skipping existing test assertions in the same PR.
- 89% AI reviewer plus scanners instead of a human: gives cheap extra detection, but no independent study in the register shows that it matches human review at catching missing authorization in production changes of small teams. It will miss at least one material defect in a representative set of 100 deliberately defective changes spanning authorization, requirements and data handling. On runtime code it produces either over 30% non-actionable review noise or, when tuned to suppress false alarms, missed true security vulnerabilities.
- 88% Human approves intent and acceptance criteria, nobody reads code: catches misunderstood requirements early, but misses side effects nobody specified. Unintended side effects were the most common coded cause of agent reverting commits in the 2026 MSR study. Protected acceptance tests and approved requirements will leave at least one unintended behavior undetected across 100 nontrivial agent changes; additional tests can correct the coverage gap after discovery.
- 86% Merging unread behind feature flags or in isolated staging speeds main-branch integration and limits exposure for ordinary features, but does not contain changes to shared database schemas, dependencies, build pipelines or unflagged code, which can still cause production regressions. A flag alone does not contain a destructive database migration or a malicious dependency that runs during the build, and a mistake there can be irreversible.
- 82% Universal human reading will increase median merge waiting time compared with automatic merging of the same green changes. The delay is recoverable by reducing concurrent work.
- 82% Agent-specific published revert rankings alone will fail to establish which model and language combinations are safe for this team's unread merges; local task mix and version changes require reassessment. Switching coding agents, upgrading the underlying model or adding a weakly typed language shifts defect or revert rates enough to invalidate previously calibrated unread-merge thresholds.
- 81% During the first 100 green application PRs, focused human reading will identify at least one material defect missed by automation.
- 79% Instructing human reviewers to focus explicitly on authorization, user-data access and unintended side effects on green PRs catches more severe pre-merge defects than unstructured general code reading.
- 78% Green tests for everything: gives the fastest delivery, but fails because green tests miss faulty agent patches and silent authentication or data-access failures. In an audit of agent patches that passed the original SWE-Bench Verified tests, stronger tests rejected more than 10% of them. On a 3-10 person team whose code auto-deploys, merging all agent-written changes unread on green tests causes at least one user-facing production incident or security exposure within 12 months.
- 73% Risk allowlist: a team of 3-10 on GitHub or GitLab can enforce the path-based split with code owners, protected branches and one custom CI check, without buying a new product, within two working weeks.
- 73% Risk allowlist: its main failure is indirect effect. Without a default-to-human rule for shared code and configuration, a path list covering only sign-in and user data folders will miss at least one change that alters sign-in or data access behavior within a year. A path allowlist permitting unread merges of runtime UI or shared-component code lets at least one unintended side effect or client-side security defect reach production within 12 months when components share state, bundles or APIs.
- 73% Risk allowlist: under a narrow list, fewer than 30% of agent-written changes will qualify for unread merge in the first quarter, so the time saved will be modest.
- 68% Limiting unread merges to CI-enforced documentation, schema-validated static copy, formatting and CI-reproduced generated code removes mechanical review load while keeping zero unread changes to authentication, user-data logic, migrations or tests.
- 59% With the allowlist, protected tests and rehearsed rollback in place, the team's rate of user-facing incidents per merged change in the first quarter of use will not exceed its rate in the preceding quarter.
- 46% Human reads everything: gives the widest coverage, but on a team of 3-10 people whose agents write most code it leads to rubber-stamping. Without an exemption for non-behavioral and deterministic diffs, median review time per changed line drops and approvals in under 60 seconds on non-trivial diffs rise; within three months more than a quarter of approvals of changes over 400 lines will be given in under ten minutes. The cost is false assurance; the rule itself can be reversed at once.
- 46% Exactly reproducible output: byte-identical regeneration in CI from reviewed inputs with a pinned tool is the safest unread category, and it will cover less than 15% of agent-written changes in a typical product team.
- 31% Random reading of a share of eligible changes gives the only direct estimate of what the gates miss without a flag, but it cannot bound rare failures. A 20% sample at fewer than 100 eligible changes per quarter will not reliably detect a serious defect rate of 1%; auditing 15% over a four-month trial on a 3-10 person team detects defect rates above 5% in eligible categories, yet cannot statistically bound failure rates below 1%.

## Missing in the register
- What controlled or matched production evidence compares human-reviewed and unread agent-written changes with equally green tests, measuring incidents, security escapes and rollbacks by risk category?
- What are this team's baseline incident and rollback rates, review workload, and demonstrated capabilities for enforcing protected checks and detecting indirect changes affecting sign-in or user data?
- What is the primary source for Anthropic's reported unreviewed-merge share and revert drop (F131, F132), and what scope, safeguards, and incident rates applied?
- What independent empirical studies measure production incident or escaped-security-bug rates when unread agent merges are restricted to low-risk paths versus full human review in small teams?
- Unrestricted green-test merging will expose more unexamined application behavior to users than a restricted rule. If an unread change leaks personal data or breaks an authentication check, a fast revert cannot fully undo it, because the disclosure, unauthorized access or stolen credentials persist after rollback. Rollback alone is therefore not an adequate safeguard for user data paths.
- Universal human reading will increase median merge waiting time compared with automatic merging of the same green changes. The delay is recoverable by reducing concurrent work.
- Risk allowlist: under a narrow list, fewer than 30% of agent-written changes will qualify for unread merge in the first quarter, so the time saved will be modest.
- Limiting unread merges to CI-enforced documentation, schema-validated static copy, formatting and CI-reproduced generated code removes mechanical review load while keeping zero unread changes to authentication, user-data logic, migrations or tests.
- An enforced internal-documentation exception with unchanged production artifacts and no downstream consumers will introduce fewer production incidents per merge than an exception covering UI and styling changes.
- Merging unread behind feature flags or in isolated staging speeds main-branch integration and limits exposure for ordinary features, but does not contain changes to shared database schemas, dependencies, build pipelines or unflagged code, which can still cause production regressions. A flag alone does not contain a destructive database migration or a malicious dependency that runs during the build, and a mistake there can be irreversible.
- Isolated staging with mandatory preproduction code reading prevents unread changes reaching users when production promotion is technically blocked. Release approval alone does not ensure code reading.
- Delayed human reading leaves a period of production exposure that is absent with premerge reading. A deadline-triggered revert cannot undo disclosures during that period.
- Starting with a trial of human reading gives a baseline and is fully reversible, within one day by updating branch-protection rules, whereas an unread merge that exposes user data causes harm that a code rollback does not erase. But a three-month trial in a team of 3-10 will not have enough serious security incidents to show statistically that unread merging is as safe as reading.
- Exactly reproducible output: byte-identical regeneration in CI from reviewed inputs with a pinned tool is the safest unread category, and it will cover less than 15% of agent-written changes in a typical product team.
- Exact regeneration from trusted reviewed inputs will detect unauthorized output edits, but will reproduce defects in the trusted generator. Restoring the previous generator cannot undo prior data disclosure.
- Random reading of a share of eligible changes gives the only direct estimate of what the gates miss without a flag, but it cannot bound rare failures. A 20% sample at fewer than 100 eligible changes per quarter will not reliably detect a serious defect rate of 1%; auditing 15% over a four-month trial on a 3-10 person team detects defect rates above 5% in eligible categories, yet cannot statistically bound failure rates below 1%.
- A 20% independent random review sample has an 80% probability of missing a single defective eligible PR. Sampling alone is therefore insufficient for sensitive changes.
- Thirty eligible changes with zero observed material defects cannot exclude an underlying 5% defect probability at 95% confidence under independent Bernoulli sampling.
- If the implementing agent can edit tests or CI configuration in the same change without human reading, the green result is not independent evidence, and protecting those files is a necessary condition for any unread merge. Enforcing immutable tests in CI for unread-eligible PRs prevents the agent from passing checks by modifying, deleting or skipping existing test assertions in the same PR.
- With the allowlist, protected tests and rehearsed rollback in place, the team's rate of user-facing incidents per merged change in the first quarter of use will not exceed its rate in the preceding quarter.
- During the first 100 green application PRs, focused human reading will identify at least one material defect missed by automation.

## Facts
- F1: Across 33,580 agentic pull requests by five AI coding agents (Claude, Copilot, Cursor, Devin, OpenAI Codex), 2.66% contained at least one reverting commit. (https://dl.acm.org/doi/full/10.1145/3793302.3793587) [SOLID]
- F2: Human-authored pull requests in the same study had a revert rate of 4.68%, about 1.76 times the aggregate AI agent rate. (https://dl.acm.org/doi/full/10.1145/3793302.3793587) [SOLID]
- F10: In a manual coding of 500 reverting commits by AI coding agents, unintended side effects were the most common cause (22.33%), followed by overengineering (22.13%), functional incorrectness (17.71%) and dependency management problems (12.47%). (https://dl.acm.org/doi/full/10.1145/3793302.3793587) [SOLID]
- F12: Revert rates differ more than tenfold across individual AI coding agents, from 0.72% to 7.57% of their pull requests. (https://dl.acm.org/doi/full/10.1145/3793302.3793587) [REPEAT]
- F22: The aichurn tool's AI-assisted label is a lower bound: an agent that does not sign its commits is counted as human, so the human side can contain AI-written code. (https://github.com/ginmp8/aichurn) [SOLID]
- F45: Wang, Pradel and Liu (ICSE 2026 paper) found that on SWE-bench Verified, on average 7.8% of plausible patches from three issue-solving agents are incorrect when all developer tests in the repository are run, lowering resolution rates by 4.5 absolute points. (https://arxiv.org/pdf/2503.15223) [SOLID]
- F60: Re-evaluating patches from the top-30 SWE-Bench Verified leaderboard agents that passed the original tests, the authors' strengthened test suites rejected 19.78% of them (2,184 of 11,041) as insufficiently correct. (https://raw.githubusercontent.com/mlresearch/v306/main/assets/yu26b/yu26b.pdf) [REPEAT]
- F76: In a 2022 online experiment with 150 valid participants, Braz, Aeberhard, Çalikli and Bacchelli (University of Zurich and University of Glasgow) found that simply asking reviewers to focus on security increased the probability of vulnerability detection eight times. (https://arxiv.org/pdf/2202.04586) [SINGLE]
- F83: In Chromium OS code reviews, reviewers missed about 88% of improper input validation (CWE-20) security defects, which were 72 occurrences. (https://arxiv.org/pdf/2102.06909) [SOLID]
- F152: On the SWR-Bench study, mainstream automated code review tools and LLMs underperform, and ACR tools detect functional errors better than other issue types. (https://dl.acm.org/doi/pdf/10.1145/3808144) [SOLID]
