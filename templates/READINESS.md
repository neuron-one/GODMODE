# Ready for people to use?

Choose the tier by what a failure costs, not by the size of the code. In doubt the higher one. The owner may lower it, in writing, in STATUS.md.

| Tier | A failure means | Examples |
|---|---|---|
| Green | annoyance | internal tool, prototype, content site |
| Yellow | lost trust, lost customers | public product, sign-in, collected contacts |
| Red | lost money, broken law, lost data | payments, finance, health, personal data of many people |

| # | Needed before launch | Green | Yellow | Red |
|---|---|:-:|:-:|:-:|
| 1 | `INVARIANTS.md`: what must never break | short | yes | yes |
| 2 | `AUTONOMY_MATRIX.md`: what an agent may do alone | - | yes | yes |
| 3 | `RELEASE_PLAYBOOK.md`: release and way back | way back only | yes | yes |
| 4 | Test that the main path works after each release | yes | yes | yes |
| 5 | Tests of money, access and limits; checked by breaking the code (skill `testing`) | - | main rules | all rules |
| 6 | Every past failure has a test | - | yes | yes |
| 7 | Health address that touches the database; logs with rotation | yes | yes | yes |
| 8 | Somebody is called when it is down, slow, full, or the backup did not run; tried once | - | yes | yes |
| 9 | Backup restored for real, time and date written down | if there is data | yes | yes |
| 10 | Return to the previous version rehearsed | - | yes | yes |
| 11 | New things behind a switch; first to a small part of the people | - | switch | both |
| 12 | `scan.py` of skill `security-audit`: packages, keys in history, keys in the browser bundle | yes | yes | yes |
| 13 | Full security audit, then a penetration test on a copy, never on the live one | - | audit | both |
| 14 | A hard monthly limit on every paid key, one that stops and does not only warn | yes | yes | yes |
| 15 | Journal of who did what, that cannot be changed | - | - | yes |
| 16 | Second independent review of changes to money, access, personal data | - | yes | yes |
| 17 | What to do at night: who, how, in what order; when it was tried | - | - | yes |

**Four users before a public launch.** Four agents with separate roles walk the main path: one in a hurry, one who distrusts everything, one with a phone on a slow network, one who breaks things on purpose. Each writes where they left and what broke.

**Keys in the browser.** Whatever has the public prefix of the builder (`VITE_`, `NEXT_PUBLIC_`, `REACT_APP_`, `PUBLIC_`, `EXPO_PUBLIC_`, `NUXT_PUBLIC_`) is read by every visitor, whatever `.gitignore` says. Search the built folder after every build: `scan.py <repo> --bundle dist`.

**Before the word "launch".** The tier is in STATUS.md; each line above is done or is listed with a reason why not; the owner has read the list of what is not done and said yes.

Come back to this list after the launch, after each failure, and every half a year.
