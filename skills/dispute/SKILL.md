---
name: dispute
description: Dispute of three model families (Claude, GPT and Gemini or DeepSeek) for a hard decision of any kind - a choice between ways, a technology, a plan, a cause, a disputed fact, a forecast. All get the same closed list of checked facts, argue in phases with other roles in each, attack the decision, sign the way and the details apart. Use for "run a dispute", "let the models argue", "check this decision with three models", a decision that is costly to undo, positions with no clear winner. Not for a simple question or a lookup, not for ways a plan may fail (premortem).
---

# Dispute

One model asked twice agrees with itself. Three agents of one family share one training and one set of blind spots. Here three different families argue on the same facts, and a program, not good will, keeps the order, counts the votes and refuses empty concessions.

`scripts/dispute.py` runs it, `scripts/facts.py` checks the facts, `scripts/protocol.py` tells what went wrong, `scripts/test_dispute.py` tests the guards without any model. Never play the dispute by hand in the chat and never let Claude agents stand in for the other families.

## What it needs

Python 3.10 or newer, and three voices: `claude` (Claude Code), `codex` (Codex CLI, signed in), and as the third `agy` (Antigravity CLI, signed in) or a `DEEPSEEK_API_KEY`. Check: `python scripts/voices.py`. Subscriptions are used, paid keys of Claude, GPT and Gemini are taken out of the environment. On Windows set `PYTHONUTF8=1`.

## Steps

1. **The question.** One sentence that can be decided, with what the answer is for and by when. Tell the owner in plain words what will be asked and why.
2. **What only the owner knows.** Write it to a context file: goal, limits, what was tried. What is assumed is marked as assumed. Ask at most 4 questions, only those whose answer would turn the decision.
3. **What may leave the computer.** The question, the context and the facts go to three companies. No keys, no personal data; ask before sending anything of a client. DeepSeek only for public questions.
4. **Facts.** Split the question into 4-8 sub-questions. For each search the web in several wordings, open the pages, save their text into a folder, and write `facts.json`: 40-250 facts, one precise claim each, with the exact quote, address, date and who says it. Search also for what speaks against the likely answer. Then
   `python scripts/facts.py check facts.json` and `python scripts/facts.py quotes facts.json <folder of pages>`.
   A register that fails is mended, never disputed on. Format: the head of `facts.py`.
5. **Dispute**, in the background, 20-50 minutes, about 45 calls:
   `python scripts/dispute.py run <folder> "<question>" --facts facts.json --pages <folder of pages> --context context.md [--third deepseek]`
   `--pages` looks up every quote once more and tells the voices that the words are checked; too few facts stop the run.
   Stopped = the same command goes on from the last step. A limit is waited out, no family is replaced.
6. **Protocol, right after the run, before a word about the result.** Read `<folder>/protocol.md`; look into each fault. Say in the same message: clean, or what failed and whether it touched the answer. BROKEN (exit 3) = no result is reported before it is mended or run again.
7. **A costly decision: run it twice** in two folders on the same facts. What agrees in both holds better; what differs (dates, prices, thresholds) is a draft.
8. **Report** in plain words: what was asked, what they advise, what holds it, who signed the way and who the details, the strongest view against, what was missing. Percentages are votes, not measurements. It is advice: the owner decides.
9. **Record** the question, the way chosen, the votes, and a sign with a date by which it will be seen who was right. Come back on that date.

## Phases

frame and doubter -> contest of facts (a family never judges the facts it brought) -> options -> blind conclusions and private vote -> clash with swapped sides where votes differ by 25 points -> solutions and ballot (choice, design) -> draft -> two merciless critics -> defence -> trial by the other family -> new vote -> repair -> signatures, up to four rounds while objections still change the text.

## Rules kept by code

- A vote moves by more than 10 points only if it names a fact of the register; without it the old vote stands. Whether the fact carries the move is not checked: read the reasons.
- Numbers are the mean of private votes; the author cannot write his own.
- The author corrects only blows upheld by a judge who neither wrote nor struck.
- The way and the details are signed apart; consent after an objection without a reason is shown as a reservation; no agreement is shown as no agreement.
- Every task carries a code at both ends: a cut task is refused, not answered. A missing vote is left out and told, never counted as 50.

## Gotchas

- Agreement of the three, or of two runs, is not proof: same facts, same frame.
- What is not in the facts is not in the dispute. Read "Missing in the register" in the answer.
- Not proven: that this beats one strong model with the same facts. What is seen in tests: it catches overclaims, keeps the minority view, and shows how firm the answer is.
- After a change of the engine: `python scripts/test_dispute.py`, it must end with "all guards hold".
