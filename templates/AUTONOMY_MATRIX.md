# Who may do what - <project>

Tier: <yellow / red> | Last read by the owner: <date>
In doubt the stricter column. A one-time permission is written into STATUS.md and is over after that action.

| Field | The agent alone | The agent, then a person says yes | Only a person |
|---|---|---|---|
| Code | new tests, inner tools, small repairs outside marked modules, notes | architecture, public interfaces, anything in INVARIANTS.md, text people read, prices | - |
| Packages | development tools | everything that runs in production | - |
| Database | local throwaway copy | text of a migration | running it in production, any manual change of live data |
| Release | build, tests, release notes, staging | switching the live version | DNS, certificates, domains |
| Keys and access | - | which key is needed and why | creating, replacing, handing out |
| Money | - | - | payment settings, refunds, prices on the live site |
| People | drafts | texts on the site | letters to customers, contracts, promises |
| Personal data | - | - | export, deletion, showing to a third party |

## What went differently
<date> - <what the agent did or wanted> - <which column it belongs to now>
