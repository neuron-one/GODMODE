# Asking another family of models

## When

- An architecture that is hard to undo; two failed fixes of one bug; a large plan before it starts; security of money, sign-in or personal data before a release; when the owner asks for it.
- Not for simple questions, not for a first attempt, not for work you can finish.

## Whom

Whoever is connected; the owner connects each one with an account of their own (skill `advisors`, `ask.py check` shows who answers). In our use GPT reads code well and finds other holes than Claude does; Gemini takes long documents; DeepSeek gives an independent view for little money; Grok searches X and the web, and its verdicts count for less because it gives way when argued with. What the owner calls confidential goes to nobody without a yes for that company. Do not write names of models into rules or scripts: they change every few months. Read-only access unless the owner asked for the change to be made.

## How

They see nothing of this conversation. One full request beats five vague ones:

```
TASK        one sentence, one result
CONTEXT     what exists (paths), why it is needed, what was tried and what each attempt showed
LIMITS      what may not change, versions, what is out of scope
QUESTION    what exactly you want judged; the strongest objection you already know
ANSWER      the form: verdict first, then findings with file:line, then what was not looked at
```

- Do not show your own conclusion when you want an independent view. Ask for the review first, then compare.
- For a security review say what is true: our own source, before a release, no running system touched.
- For a plan: "act as the engineer who gets only this text and tell where you would have to guess".

## What to do with the answer

- Check each finding in the code or in the source before it is repeated. Models agree with each other for bad reasons too: same training, same frame.
- An objection you reject is answered with a reason, not passed over.
- Tell the owner the substance and your own judgement, never the raw answer.
- If a decision hangs on it, this is not advice any more: skill `dispute`.
