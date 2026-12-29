# Check: <short name>

Date: <YYYY-MM-DD>
Range: <base sha>..<head sha>
Checker: fresh subagent (not the executor)
Verdict: PROVEN | PARTLY PROVEN | NOT PROVEN

## File drift (plan_drift.py)
- Unplanned: <files, each explained or reverted>
- Planned, untouched: <files, each explained or a gap>

## Proof (proof_verdict.py, proof.json)
- Script verdict: <PROVEN | PARTLY PROVEN | NOT PROVEN>
- Tests: <executed / passed / failed / skipped, from the results file>
- Canary: <path:line> -> tests went red: yes | no
- Named, not run: <constraint ids>
- Waiting for a person: <constraint ids and what to check>

## Constraints (fresh subagent)
- C1 - met | violated | unresolved - <evidence>

## Proposed outcome
achieved | partial | not - <evidence>

## Other checks
- <command> -> <actual result>

## Gaps
- <what is missing for PROVEN>
