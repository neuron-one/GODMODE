# Security

**Found a hole?** Do not open a public issue. Use "Report a vulnerability" on the Security tab of this repository. We answer within a week.

**What this software does on your computer**
- `install.py` copies files into `~/.claude`, adds one line to `CLAUDE.md` and three guards to `settings.json`. No network, no other folders; it does not write through a link that leads elsewhere, except that a linked `CLAUDE.md` or `settings.json` is changed at its real place, and it says so. `--dry-run` names every file first, `--uninstall` takes it back.
- The guards read the text of a command or of your prompt on your computer and send it nowhere. `secret_prompt_guard.py` keeps a log with the time and the kind of secret, never its value. A prompt it stopped may still be in the history of Claude Code on your disk.
- `dispute` sends your question, context and facts to the companies whose models take part.
- `advisors` sends your task, and with `--dir` the files the model asks for, to the company of that model. DeepSeek and Grok read through our program: only a git repository and the skills of GODMODE, without ignored files, key files and closed folders, with keys of the usual forms cut out. GPT reads through Codex, which can read whatever your user can read.
- The voices of a dispute are started without tools in an empty folder. Gemini cannot be stopped from using a tool beforehand; an answer for which it used one is thrown away.
- `security-audit` sends names and versions of packages, private ones too, to osv.dev; the full audit gives your source to Claude Code, like any other work with it.
- `desktop-apps` needs a separate program that can press everything on the desktop. It is not included, and it is not installed without your decision.

**What it writes on your disk**
- `~/.claude/godmode`: the rules, the guards, the list of installed files, backups, the log of the prompt guard.
- `~/.claude/state/dispute_log.jsonl`: one line for each dispute with its folder and its faults. The dispute itself lies in the folder you name.
- `~/.config/godmode`: only what you put there, your keys and the list of closed folders.
Delete any of it when you like.

**What it is not.** The guards stop slips, not an attacker: they read text and can be got round. Permission rules and a sandbox are the wall.
