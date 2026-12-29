# Invariants - <project>

What must never break. An agent reads this before it changes money, access, data or migrations. Each line can be checked, best by a test named next to it. A broken invariant is mended in the code, not here. No wishes and no details of the implementation.

Tier: <green / yellow / red> | Last read by the owner: <date>

| # | Rule | Where it is enforced | Test |
|---|---|---|---|
| M1 | A balance is never negative, also with two payments at once | constraint in the database | `test_two_withdrawals` |

## Money
Currency and rounding (how many places, which way, at which step) / payment is never taken twice for one order / who may refund and up to how much / sums of a document equal the sum of its lines / tax is computed in one place

## Access
Roles and what each may do / a removed person loses keys, sessions and links at once / how long a session lives / what happens after N wrong passwords

## Whose data
No request of one customer returns a row of another; checked in the database, not only in the code / what is deleted with an account and when

## Repeats
Which operations may come twice (network, impatient click, queue) and how the second one is recognised / which may never be repeated on their own

## Changes of the database
The previous version works with the new schema / nothing is dropped before the last version that reads it is gone / how one goes back

## Law
Which personal data, where they are kept, how long, how they are deleted on request, who looked at them

## Speed and size
Slowest acceptable answer of the main path / largest input accepted

## Only here
<what is special in this product>

## Changes
<date> - <rule> - <why, after which failure>
