---
name: advisors
description: Second opinion from another family of models - GPT, Gemini, DeepSeek or Grok reads the project and our skills itself, read-only, and answers in one call; Grok also searches X and the web. Use for "ask GPT", "ask Gemini", "ask DeepSeek", "ask Grok", "second opinion", "let another model look at it", "what do people on X say", a security review before a release, two failed fixes of one bug, a plan that is hard to undo. Not for a decision that must be argued out by three families (dispute), not for a simple question or a first attempt.
---

# Advisors

They advise, you do the work, the owner decides. Nobody is required: each one is connected by the person who uses it.

| Advisor | Connected by | Good at |
|---|---|---|
| gpt | Codex CLI, own ChatGPT subscription | code, architecture, security: finds other holes than Claude |
| gemini | Antigravity CLI, own Google subscription | long documents, a second opinion on a text |
| deepseek | paid key `DEEPSEEK_API_KEY` | an independent view for little money |
| grok | paid key `XAI_API_KEY` | search in X and the web; reads code too |

`python scripts/ask.py check` asks each of them one word and says who is ready. Keys stand in the environment or in `~/.config/godmode/keys.env`. Never type a key into the chat, never ask the owner to do so.

## Steps

1. **May it leave the computer?** The text goes to the company of that model. Material of a client, personal data, a contract with a secrecy clause: ask the owner first and name the company. A folder that must never go: a line in `~/.config/godmode/closed.txt`.
2. **Write one full task.** They see nothing of this conversation: the goal, what exists, what was tried and what it showed, what may not change, the form of the answer. Form and examples: `rules/advisors.md` of GODMODE.
3. **Ask.**
   ```
   python scripts/ask.py gpt "<task>" --dir <project> --out review.md
   python scripts/ask.py deepseek "<task>" --dir <project> --skill security-audit
   python scripts/ask.py gemini "<task>" --file docs/plan.md
   python scripts/ask.py grok "<question>" --search --since 2026-01-01
   ```
   `--dir` lets GPT, DeepSeek and Grok look through the project themselves (a git repository); Gemini gets the files you name. `--skill` gives them a procedure to follow. DeepSeek and Grok can also open the skills of GODMODE on their own; other skills of the owner only by name in `~/.config/godmode/skills.txt`.
4. **Check every finding** in the code or at the source before you repeat it. Tell the owner what holds, what does not and why, in your own words.

## What is closed

DeepSeek and Grok can list, read and search the project and open skills. They cannot write or run anything, and they do not see files that git ignores, `.env`, key files or anything outside the project and the skills. Keys and passwords inside a file are cut out by pattern: that catches the usual forms, not every one. GPT runs in the read-only sandbox of Codex: it changes nothing, but it can read what your user can read. A folder that holds a closed one is refused for it.

## Gotchas

- Two advisors who agree are not proof: they learned from the same texts.
- Grok gives way when it is argued with. Take what it finds, not its verdict, and open each post before you quote it.
- "It looks good" without a file and line means it did not look. Ask again with `--dir`.
- DeepSeek and Grok cost money for every call; a large project read whole costs the most. Name the folder or the files that matter. The answer ends with the number of tokens.
- One question to four advisors at once is four times the reading for you. One, chosen for the job, is the rule; three families that argue are the skill `dispute`.
- Names of models change every few months: `ADVISOR_DEEPSEEK_MODEL` and the like set another one without touching the script.
