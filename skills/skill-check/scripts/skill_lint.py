"""Lint skills against Anthropic's skill authoring best practices (platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
and code.claude.com/docs/en/skills, read 2026-10-05).

    python skill_lint.py <skills_root_or_skill_dir> [--quiet]

Checks, each tied to the source:
  BODY>500     SKILL.md body over 500 lines ("Keep SKILL.md body under 500 lines")
  NO-TOC       support .md over 100 lines without a contents list at the top ("For reference files longer than 100 lines, include a table of contents")
  NESTED       support file reached only through another support file, not linked from SKILL.md ("Keep references one level deep from SKILL.md")
  ORPHAN       support .md not reachable from SKILL.md at all (Claude never learns it exists)
  DEAD-LINK    a relative link in SKILL.md that points to no file
  DESC-*       description missing / over 1024 chars / first person / no "when to use" / description+when_to_use over 1536
  HIDDEN       skill deeper than skills/<name>/SKILL.md: Claude Code never lists it (measured 25/12/2026, version 2.1.355)
  BACKSLASH    Windows-style path in SKILL.md ("Always use forward slashes")
Exit code 1 if any finding.
"""

import os
import re
import sys
from pathlib import Path

LINK = re.compile(r'\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)|`((?:[\w.-]+/)*[\w.-]+\.(?:md|txt|csv|json|py|js|sh))`|(?<![\w/])((?:references?|reference|docs|templates?|examples?|scripts?|assets|rules?|agents?|data)/[\w./-]+\.\w+)')
TOC = re.compile(r'(^#+\s*(table of )?contents\b|^\s*[-*]\s*\[[^\]]+\]\(#)', re.I | re.M)
WHEN = re.compile(r'(use when|use for|use this|use it|trigger|when the user|when asked|when you|not for|do not use|invoke when|for any)', re.I)
FIRST = re.compile(r"\b(I will|I can|I'll|I help|we will)\b")


NOT_OURS = {'synced', '.trash', 'last30days-skill'}


def frontmatter(text):
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.S)
    if not m:
        return {}, text
    fm, body = m.group(1), text[m.end():]
    out, key = {}, None
    for line in fm.splitlines():
        km = re.match(r'^([\w-]+):\s*(.*)$', line)
        if km:
            key = km.group(1)
            out[key] = km.group(2).strip()
        elif key and line.startswith((' ', '\t')):
            out[key] += ' ' + line.strip()
    for k, v in out.items():
        v = v.strip()
        if v[:1] in '>|':
            v = v[1:].lstrip('-+').strip()
        out[k] = v.strip('"\'')
    return out, body


def links(text, base: Path):
    found = set()
    for m in LINK.finditer(text):
        raw = next(g for g in m.groups() if g)
        if raw.startswith(('http:', 'https:', 'mailto:', '/', '~', '$')):
            continue
        p = (base / raw).resolve()
        found.add((raw, p))
    return found


def lint_skill(skill: Path):
    findings = []
    text = (skill / 'SKILL.md').read_text(encoding='utf-8', errors='replace')
    fm, body = frontmatter(text)
    n = body.count('\n') + 1
    if n > 500:
        findings.append(('BODY>500', f'{n} lines'))
    d = fm.get('description', '')
    if not d:
        findings.append(('DESC-MISSING', ''))
    else:
        if len(d) > 1024:
            findings.append(('DESC>1024', f'{len(d)} chars'))
        if len(d) + len(fm.get('when_to_use', '')) > 1536:
            findings.append(('DESC>1536', 'listing truncates'))
        if FIRST.search(d):
            findings.append(('DESC-FIRST-PERSON', ''))
        if not WHEN.search(d + ' ' + fm.get('when_to_use', '')):
            findings.append(('DESC-NO-WHEN', d[:90]))
    if re.search(r'(?<![\w])[A-Za-z]:\[\w]|(?<![\\w])[\w.-]+\[\w.-]+\?[\w.-]*\.(md|py|js|ts|sh|json|txt|csv)\b', body):
        findings.append(('BACKSLASH', 'Windows-style path'))
    direct = links(body, skill)
    for raw, p in direct:
        first = raw.split('/')[0]
        is_md_link = f']({raw}' in body
        in_skill_dir = '/' in raw and (skill / first).is_dir()
        if (is_md_link or in_skill_dir) and str(p).startswith(str(skill.resolve())) and not p.exists() and not any(c in raw for c in '*<{'):
            findings.append(('DEAD-LINK', raw))
    direct_files = {p for _, p in direct if p.exists()}
    support = [f for f in skill.rglob('*.md') if f.name != 'SKILL.md' and 'node_modules' not in f.parts]
    reached = set(direct_files)
    frontier = [p for p in direct_files if p.suffix == '.md']
    while frontier:
        cur = frontier.pop()
        for _, p in links(cur.read_text(encoding='utf-8', errors='replace'), cur.parent):
            if p.exists() and p not in reached:
                reached.add(p)
                if p.suffix == '.md':
                    frontier.append(p)
    dir_mentioned = lambda f: any(part + '/' in body for part in f.relative_to(skill).parts[:-1])
    for f in support:
        rf = f.resolve()
        ft = f.read_text(encoding='utf-8', errors='replace')
        rel = f.relative_to(skill).as_posix()
        if ft.count('\n') + 1 > 100 and not TOC.search(ft[:5000]):
            findings.append(('NO-TOC', f'{rel} ({ft.count(chr(10)) + 1} lines)'))
        if rf not in reached and not dir_mentioned(f):
            findings.append(('ORPHAN', rel))
        elif rf in reached and rf not in direct_files and not dir_mentioned(f):
            findings.append(('NESTED', rel))
    return findings


def main():
    root = Path(os.path.expanduser(sys.argv[1]))
    skills = [p.parent for p in root.rglob('SKILL.md') if 'node_modules' not in p.parts]
    total = 0
    by_code = {}
    for s in sorted(skills):
        f = lint_skill(s)
        if root.name == 'skills' and len(s.relative_to(root).parts) > 1 and s.relative_to(root).parts[0] not in NOT_OURS:
            f.append(('HIDDEN', 'not at the top level of the skills folder'))
        total += len(f)
        for code, _ in f:
            by_code[code] = by_code.get(code, 0) + 1
        if f and '--quiet' not in sys.argv:
            print(f'\n{s.relative_to(root).as_posix() or "."}')
            for code, msg in f:
                print(f'  {code:18} {msg}')
    print(f'\n{len(skills)} skills, {total} findings: ' + ', '.join(f'{k}={v}' for k, v in sorted(by_code.items())))
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
