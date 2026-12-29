<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cover-dark.svg">
  <img src="assets/cover-light.svg" alt="GODMODE 2.0. Three models argue. You decide." width="100%">
</picture>

# GODMODE 2.0

[Install](#install) | [The dispute](#the-dispute) | [What is inside](#what-is-inside) | [The guards](#the-guards)

A working order for Claude Code. One person decides. Claude leads the work, proves it, and is not allowed to destroy it by accident. For the hard questions three different families of models argue over the same facts, and a program keeps the score.

## Install

```
git clone https://github.com/neuron-one/GODMODE
cd GODMODE
python install.py --dry-run     # shows every step, changes nothing
python install.py
```

Windows, macOS, Linux. Python 3.10 or newer, no other packages. Your own `CLAUDE.md` gets one line, your settings get three guards, a copy of both is kept, `python install.py --uninstall` takes everything back.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/install-dark.svg">
  <img src="assets/install-light.svg" alt="What the installer changes in your .claude folder: one line in CLAUDE.md, three guards in settings.json, 14 skills, one agent, one new folder" width="100%">
</picture>

> **You had version 1?** Install this one anew. The skills of version 1 lay in folders inside folders, and Claude Code no longer sees such skills. It says nothing about it.

### The first ten minutes

Start a new session and say one of these in your own words:

| You say | What happens |
|---|---|
| "challenge my plan: ..." | it asks the uncomfortable questions one by one, before a line is written |
| "premortem this launch" | it assumes the launch failed and works back to the reasons |
| "this screen feels unfinished, fix the details" | type, colour, spacing, states and texts are checked and repaired |
| "do my tests notice mistakes?" | it plants faults into a copy of the code and shows which ones no test caught |
| "is it safe to release?" | it goes through the release, the way back and the backup, and says what is missing |
| "let three models argue: ..." | the dispute below |

## The dispute

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/dispute-dark.svg">
  <img src="assets/dispute-light.svg" alt="Same facts, private vote, clash, critics, signatures, you decide" width="100%">
</picture>

Ask one model twice and it agrees with itself. Let three agents of one family debate and they share the same blind spots. Here Claude, GPT and a third family (Gemini or DeepSeek) get one closed list of checked facts and go through phases with a different role in each.

What the program does and no prompt can promise:

- **No giving in.** A vote moves by more than 10 points only with a fact from the list. "The others convinced me" is put back to the old number.
- **No judge in his own case.** Whoever wrote the decision does not decide which criticism is right.
- **No silent consensus.** The way and its details are signed apart. Two against one is shown as two against one.
- **No hidden faults.** Every run ends with a protocol: clean, mended or broken. A broken run gives no result.

Step by step, with who holds which role:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/score-dark.svg">
  <img src="assets/score-light.svg" alt="Thirteen steps of the dispute in three lines, one for each family, with their roles" width="100%">
</picture>

```
/dispute Should we split the monolith before the second team starts in March?
```

<!-- EXAMPLE -->

It runs on your subscriptions through the command line programs of Claude Code, Codex and Antigravity, about 45 calls in 30 to 50 minutes. It is meant for decisions that are costly to undo, not for lookups. It is not proven that it beats one strong model with the same facts; what we see is that it catches overclaims and shows how firm an answer is.

## What is inside

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/inside-dark.svg">
  <img src="assets/inside-light.svg" alt="Fourteen skills and one agent: before the work, in the work, before it ships" width="100%">
</picture>

| Skill | What it does |
|---|---|
| `dispute` | three model families decide a hard question on the same facts |
| `challenge-plan`, `interview`, `premortem` | the hard questions before the work, not after it |
| `task-contract`, `intent` | what "done" means; for large work goal and plan as files that survive the chat |
| `ui-details` | everything static that makes a screen finished: type, colour, spacing, states, text, accessibility |
| `motion` | everything that moves, with the physics of weight and bounce, and when not to move at all |
| `testing` | breaks your code on purpose and shows which faults no test noticed |
| `security-audit` | a whole repository read in parts, every finding attacked by a second agent |
| `release` | a switch that proves the new version and returns by itself; backups that were really restored |
| `verify-deep`, `skill-check` | checks a result, checks a skill before you let it in |
| `desktop-apps` | hands for Windows programs that have no commands |

Also: 32 rules on two pages, an agent for database schemas, templates for a launch (`templates/READINESS.md` is the list to start with).

## The guards

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/guards-dark.svg">
  <img src="assets/guards-light.svg" alt="A forced push is stopped, a password is stopped before it is sent, a dropped table asks first, tests run" width="100%">
</picture>

Three small programs, called by Claude Code itself:

| Guard | Stops |
|---|---|
| Commands | forced deletion, forced push to the main branch, throwing away uncommitted work, erasing disks; asks before dropped tables and deleted volumes |
| Prompts | a password or key pasted into the chat, before it is sent and written to the session file |
| Skills | commands a skill tries to run while it is only being loaded |

They stop slips, not an attacker. What they do and do not do: [SECURITY.md](SECURITY.md).

## Take only a part

```
python install.py --skills motion,ui-details
python install.py --only guards
```

Or as a plugin, skills and the agent without rules and guards:

```
/plugin marketplace add neuron-one/GODMODE
/plugin install godmode@neuron-one
```

A skill of yours with the same name is never overwritten: the installer names it and leaves it alone.

## Measured, not promised

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/audit-dark.svg">
  <img src="assets/audit-light.svg" alt="One pass over 235 files: 5 to 7 findings. In parts: 49. GPT found about 36 of the same and about ten new ones" width="100%">
</picture>

- `testing`: for a small module a strong model needs no testing skill at all. With and without one it caught 38 to 40 of 40 planted faults. So this skill does not teach writing tests, it finds the code that no test really checks.
- `security-audit`: on a real product of 235 files one pass gave 5 to 7 findings, the audit in parts 49 confirmed ones. GPT on the same code found about 36 of them and about ten new ones. Two families see more than one.
- `desktop-apps`: nine presses in the calculator in 0.8 seconds, the window never came forward. Drawing in the background reports "sent" and draws nothing, and the skill says so.

These are our own small tests, not a benchmark.

## Skills we use and do not copy

[docs/OTHER_SKILLS.md](docs/OTHER_SKILLS.md)

## Licence and credits

MIT. A good part stands on the work of others, all of them named in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Made by NEURON.ONE. We build tools, products and working orders of this kind for companies: open an issue with the word "work" if you have something hard.
