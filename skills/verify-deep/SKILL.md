---
name: verify-deep
description: Independent check of a result, claim, number, decision or change - breaks it into questions, answers each from fresh evidence, never from the original reasoning; verdict pass, fail or unresolved. Use for "check this properly", "is this really true", before a result goes to a client or into a decision. Not for reviewing a diff (code-review) and not for starting an app to look at it.
argument-hint: "[what to check]"
---

# Deep check

To check: $ARGUMENTS

Work as somebody who did not do it. Best is a fresh agent that gets the claim and the files, not the story of how it was made. The old reasoning is not evidence: retelling it repeats its error.

1. **The claim** in one line, and what "correct" would mean.
2. **Questions** whose answers could break it: the facts it rests on, the numbers, the unspoken assumptions, the edges (nothing, very much, two at once, failure in the middle), what was left out.
3. **Answer each apart, by doing**: run it, open the file at the line, compute it a second way, open the source. Write the evidence next to the answer. A number is computed again from the raw data, not compared with the report. A quote is searched for in its source.
4. **Look at the check itself.** Is something important without evidence? Do the answers contradict each other? Could this check have failed at all? If not, it proved nothing: break the thing on purpose and see that the check notices.
5. **Verdict**: PASS, FAIL or UNRESOLVED with the exact missing evidence. One important question without evidence = no PASS. List what failed first, then what was checked and how.
