---
name: handoff
description: Closing of a session so that the next one starts where this one ended - what was decided and learned goes into the notes, the state of unfinished work into HANDOFF.md. Use for "wrap up", "hand off", "we stop here", "save where we are", before a long break, before the context is full or the work moves to another window. Not for one single thing to remember (notes), not for the status of a project (STATUS.md).
---

# Hand-off

Topic, if named: $ARGUMENTS

Now the results are known. In the middle of the work one writes down hopes.

1. **Look back over the whole session**, also over what was summarized away. List: decisions, results, corrections by the owner, surprises, what is still open.
2. **Notes.** What will be needed in a month goes through the skill `notes`: `find` first, change the old note, or a new one. Usually none to three. A decision of last time whose result is now known: write the result into it, also when we were wrong.
3. **STATUS.md**, only if phase, focus, blockers or a decision changed.
4. **HANDOFF.md** in the project. Look first: another window may have left its own, then add yours below instead of writing over it.

```
# HANDOFF - <topic> - <date>
TASK        what and why, one sentence
STATE       done and proven by what / in progress / blocked and by what
RUNNING     processes, branches, uncommitted files, things others wait for
NEXT        ordered steps with paths, clear to somebody who was not here
TRIED       what did not work and why, so that nobody tries it again
QUESTIONS   for the owner
```

5. **Prove it.** Read HANDOFF.md as somebody who knows nothing: could they do the first step without a question? Every "done" names its evidence.
6. Tell the owner in a few lines: what was remembered, what is open, where the file is.

The next session begins with "read HANDOFF.md and go on". When its work is done, the file is removed: an old hand-off misleads worse than none.
