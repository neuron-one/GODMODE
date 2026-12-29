---
name: task-contract
description: Short contract for a task before work starts - goal that can be checked, context, what may not be touched, when to stop and ask, how it will be accepted. Use for "frame this task", "write a contract for this task", before handing work to an agent. Not for large work of several sessions (intent).
argument-hint: "[task in one line]"
---

# Task contract

Task: $ARGUMENTS

Look at the code or files the task touches, write the contract, stop and wait for a yes.

```
GOAL         one sentence: what can be observed when it is done
CONTEXT      what exists now (path:line), why now
KEEP         conventions to follow; what may not be touched
STOP AND ASK if two readings lead to different work; if a premise is wrong;
             if the work grows past the goal; after two failed attempts at the same point
ACCEPTANCE   the command, test or file that proves it, and what it must print
```

At most half a page. End with the one or two unknowns that would change the work, as questions.
