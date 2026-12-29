# Security

**Found a hole?** Do not open a public issue. Use "Report a vulnerability" on the Security tab of this repository. We answer within a week.

**What this software does on your computer**
- `install.py` copies files into `~/.claude`, adds one line to `CLAUDE.md` and three guards to `settings.json`. No network, no other folders. `--dry-run` shows it first, `--uninstall` takes it back.
- The guards read the text of a command or of your prompt on your computer and send it nowhere. `secret_prompt_guard.py` keeps a log with the kind of secret, never its value.
- `dispute` sends your question, context and facts to the companies whose models take part.
- `security-audit` sends names and versions of packages to osv.dev; the full audit gives your source to Claude Code, like any other work with it.
- `desktop-apps` needs a separate program that can press everything on the desktop. It is not included, and it is not installed without your decision.

**What it is not.** The guards stop slips, not an attacker: they read text and can be got round. Permission rules and a sandbox are the wall.
