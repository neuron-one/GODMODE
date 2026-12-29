# Release - <project>

Tier: <green / yellow / red>. Exact commands, not descriptions: at night nobody remembers. How to build the switch: skill `release`.

## Before
- [ ] tests green, number of tests as expected
- [ ] what goes out, in one paragraph a customer would understand
- [ ] INVARIANTS.md touched? second review by: <who>
- [ ] migration tried on a copy with real sizes; the old version works with the new schema
- [ ] new settings are on the server, names compared
- [ ] `scan.py` clean or explained
- [ ] backup younger than <hours>, last restored on <date>
- [ ] the owner said yes to this release

## Release
```
<command>
```
What it prints when it is good: `<text>`

## Look, 10 minutes
Main path by hand from the first page to the result: <steps>. Errors since the switch: `<command>`. Slowest answer: `<where>`.

## Back
At once, without looking for the cause, when: the main path is broken; errors above <1%> for 5 minutes; twice as slow as before; money or access behaves strangely.
```
<command>
```
What does not come back with it: <data written by the new version>. Last rehearsed: <date>, took <minutes>.

## When it burns
| Sign | First step | Then | Whom to call |
|---|---|---|---|
| the site does not answer | | | |
| the database is full or down | | | |
| a payment or mail service is down | | | |
| a key has leaked | replace it, then look | | |

## Journal
| Date | Version | What went out | What went wrong, what we changed |
|---|---|---|---|
