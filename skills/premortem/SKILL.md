---
name: premortem
description: Premortem of a plan before the commitment - the plan has already failed, explain how. Finds concrete causes of failure, the unspoken assumption under each, the earliest sign, and changes the plan. Use for "premortem this", "what could kill this", "stress test this plan", "find the blind spots", before a launch, a hire, a contract, a large spend or more than a month of work. Not for a vague idea without a plan (challenge-plan), not for a choice between ways (dispute), not for a decision that can no longer be changed.
---

# Premortem

Method of Gary Klein ("Performing a Project Premortem", Harvard Business Review, 2007). Asked "what could go wrong", people and models give polite risks. Told "it has failed, say why", they give causes. Keep the past tense from start to end.

## 1. Enough to begin

Read STATUS.md, the plan and the notes first. Three things must be clear: what exactly will be done, for whom, and what counts as success by which date. Ask only for what is missing, one question at a time. No measure of success = no premortem, because failure has nothing to be measured against.

## 2. The failure

Say it once, with the date: "It is <date six months from now, or the date of the plan>. It has failed. Here is what happened."

Write the causes. Each one must
- name a detail of this plan (a number, a person, a date, a dependency), so that it would make no sense in another plan;
- be a chain of events, not a noun ("lack of marketing" is not a cause);
- be able to kill the plan, not only to annoy.

As many as are real, usually 4-10. Then look on purpose where plans rarely look: the people who must say yes and gain nothing; the work after the launch; a success larger than the plan can serve; what the plan depends on and does not control; what a rival or a platform does in answer; the one person who holds it all; the date nobody challenged.

## 3. Each cause, on its own

For 5 or more heavy causes give each to a separate agent with the full plan and only its cause, so that they do not repeat each other. For each:

| Story | Assumption | Earliest sign | Cheapest test |
|---|---|---|---|
| when it turned and why nobody stopped it, up to 100 words | what everyone took for granted, one sentence | something that can be seen or counted, with a date | what would show it this week, for little money |

## 4. The verdict

- **Most likely** and **most harmful**: often two different causes.
- **The assumption under several causes at once**: the main finding.
- **The changed plan**: every change names the cause it answers. "Think about the price" is not a change; "sell to 10 people at the full price before 1 March, stop at fewer than 3" is.
- **Stop line**: what number on what date ends it. Written now, before anyone is in love with the work.
- **Not checked**: what the plan rests on and nobody knows.

Save as `premortems/<date>-<name>.md` in the project. In the chat: the most likely failure, the common assumption, the one change that matters most.

## Gotchas

- Causes that fit any start-up are padding: remove them, do not reword them.
- Do not soften the verdict because the owner is fond of the plan, and do not invent doom because the skill is called premortem. A sound plan may come out with two small changes: say so.
- Probabilities here are guesses. Order the causes, do not give them percentages.
- The signs are worth something only if somebody looks: put the dates into STATUS.md.
