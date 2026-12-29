# Builder check

Adapted from obra/superpowers `brainstorming/references/builder-check.md` (MIT, Jesse Vincent), adopted 01/11/2026.
Finds the places where someone working from the file alone would have to guess, while the originator is still around.

## 1. Fresh reader

A general-purpose subagent with a clean context. Give it only the file path and this prompt, domain filled in:

```
You are a talented [DOMAIN: "software engineer" for plan.md, "analyst who will plan this work" for intent.md].
You have been handed [DOCUMENT_PATH] and asked to plan how to build what it describes. You cannot talk to the
person who wrote it.

Report only the questions you would still need answered before you could plan this well: places where you would
have to guess and a wrong guess would matter. For each: the question and why the answer changes the plan. Rank by
importance.

Skip anything the document explicitly leaves to the builder, anything you could reasonably decide yourself, and
wording nitpicks. If nothing important is left, say "nothing important left".
```

## 2. Sort what comes back

- **Answered already** by the conversation or the project: write the answer into the file.
- **Minor:** a sensible builder settles it without changing what gets built. Settle it, mark it in the file as our call.
- **Theirs:** only the originator can answer it, and the answer changes what gets built.

## 3. One round with the originator

The "theirs" pile in one message, most important first. Update the file, then hand it over with the short list of
our calls so the originator checks those while reading. This is the only round of questions the check produces.
