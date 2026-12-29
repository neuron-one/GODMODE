---
name: release
description: Release of a product to a server and the way back - readiness review of a deploy, docker compose switch that proves the new version and returns by itself, zero-loss database migrations, rollback, backups that are really restored, monitoring, first hour after the release. Use for "deploy this", "is it ready to ship", "roll back", "back up the database", before the first launch of a product, when writing or changing a deploy script, Dockerfile, compose file or production migration. Not for the store release of a mobile app, not for security holes in the code (security-audit), not for the design of a schema (agent database-architect).
---

# Release

Production, keys and databases: every step that changes a server needs the owner's word for that release. Reading and preparing does not.

## 1. Choose

1. "Is it ready?" -> section 2, then the checklist of the tier (`templates/READINESS.md` of GODMODE).
2. New or weak deploy script on docker compose -> section 3, `scripts/switch.sh`.
3. Cloudflare Workers and Pages: `wrangler deploy` keeps versions, back = `wrangler rollback`. Sections 2, 4 and 5 still apply.
4. A release now -> section 5.
5. Something is broken now -> back first (`switch.sh <root> --back`), reasons after.

## 2. Readiness: walk through the night

Read every file of the build, start, migration, deploy, rollback, backup, proxy and scheduled jobs, and the promises in README. Then go minute by minute: before; the build; the switch; old and new running together; the first hour; the way back; a server lost a week later. At each step ask: what does this command really do, what does it print when it fails, who still works?

Everyone finds the port open to the internet and the `latest` tag. These are the ones reviews leave out:

| Place | Question |
| --- | --- |
| Logs | Rotation set (`max-size`, `max-file`)? Without it container logs fill the disk, and the database stops |
| Restore | When was a backup last restored, by whom, how long did it take? Never = there is no backup |
| Alerts | Who learns, and from where, that the site is down, the disk is at 85%, the queue stands, the backup did not run? A check on the same server does not count |
| Cleaning | Does `prune` or `rmi` run before the new version is proven? Then there is no way back |
| Health check | Does the tool it calls exist in the image (`curl` is absent in slim images)? Can it fail at all (`\|\| true`)? Does it touch the database? |
| Both copies at once | `up -d` replaces all copies together: how long is the break? |
| Old and new together | Can the old version work with the new schema? A renamed column breaks both the overlap and the way back |
| Migration tool | Does it accept `begin`/`concurrently` inside the file? Is the mark "applied" written in the same transaction? Do two copies start it together? |
| Migrations at container start | The old image does not know the newest revision and does not start (`alembic upgrade head` in the entrypoint): the way back is closed |
| Deleting in a migration | Which rows does `delete` or "remove duplicates" really take? Rows with an empty key fall into one group |
| Lock on the release itself | Can two releases run at once? Is the archive complete when a file could not be read? |
| Table lock | Size of the table; rewrite, plain index, constraint check; is `lock_timeout` set? |
| Connections | pool x copies x 2 during the overlap, plus workers, against `max_connections` |
| Stop | Does the process get SIGTERM (not through `npm` or `sh -c`), finish requests and the running job? What happens to a job cut in the middle: lost, twice, stuck? |
| Worker | One bad row: does it stop the queue for ever? Restart policy? |
| New meaning of old data | A field that held e-mails now goes to the SMS sender |
| Settings | Every new variable is on the server BEFORE the switch; compare names, not values |
| Memory | Limits for each container; a build on a 4 GB server together with the live site |
| Browser | HTML must not be `immutable`; old pages ask for old file names after the switch |

A finding needs: the file and line, the minute when it happens, what the customer sees. Try to disprove it. Order: loses data, no way back, stops the service, hides a failure, the rest.

## 3. The switch

`scripts/switch.sh` runs on the server. Order: lock, free disk, build while the old version works, `BEFORE` (backup, migration), start, proof twice in a row, `current` link, cleaning of images older than three releases. No proof within the time: it starts the previous release and says whether that one answers.

What a project needs:
1. Images in the compose file with the release number: `image: "shop-web:${RELEASE}"` next to `build:`.
2. An address that answers only when the database answers and that prints the release: `/health` -> `{"ok":true,"release":"..."}`; `RELEASE` passed as a build argument or variable.
3. `<root>/release.conf` with `COMPOSE` and `PROVE`, format in the head of the script.
4. The local script: `git status` clean, tests, build, then `git archive` (not `tar` of the working folder: it carries uncommitted files) to `<root>/releases/<UTC time>-<short commit>`, then `ssh ... switch.sh <root> <id>`.

Try it once on staging with a release that is broken on purpose: it must come back by itself. A break of a few seconds remains with one copy. If it matters, start the second copy beside the first and move the proxy.

## 4. Database

- A change in three releases: add the new (nullable or with a constant default), write both; move the data in batches; remove the old after the last version that reads it is gone. Then the way back never needs the database.
- `set lock_timeout = '3s'` in each migration; index `concurrently` outside a transaction; constraint `not valid`, then `validate`.
- One process applies migrations, before the switch, never each copy at start.
- Backup: `set -o pipefail`; `pg_dump -Fc` to a temporary name, `pg_restore -f /dev/null` must read it to the end (`--list` accepts a file that was cut off, checked), then rename; a copy outside the server; the success signal goes to an outside timer (it alarms when the signal does NOT come). The promise "at most an hour lost" needs log shipping or the provider's point-in-time recovery, not a nightly dump.
- Restore drill, once a quarter and before the first launch:

```bash
docker run -d --rm --name drill -e POSTGRES_PASSWORD=drill postgres:17-alpine      # the version of the live server
until docker exec drill pg_isready -h 127.0.0.1 -q; do sleep 1; done
time docker exec -i drill pg_restore -U postgres -d postgres --no-owner --exit-on-error < backup.dump
docker exec drill psql -U postgres -c "select count(*), max(created_at) from <main table>"   # compare with the live one
docker stop drill
```

## 5. Release now

1. `python <this skill>/scripts/watch.py before <file> <home> <sign-in> <page with data> <health>`.
2. Name to the owner: what goes out, what the migration does, the way back. Wait for the word. Not on a Friday evening, not while a client's long job runs.
3. Switch. Read the output, not the exit code alone.
4. `python <this skill>/scripts/watch.py after <file> --minutes 10`. Meanwhile by hand on the live site: the main scenario from the first page to the result, one letter or payment in test mode, the log of errors since the switch.
5. Worse and the cause is not clear in 10 minutes: back. A release that went back is a normal result.
6. A line in the project's release journal: time, commit, what went out, what went wrong.

## Gotchas

- Going back returns the code, not the data. Written by the new version and unreadable for the old one = no way back, know it before.
- `docker image prune -f` right after `up` deletes the previous untagged image. With release tags it is harmless; without them it removes the way back.
- `docker compose down -v` deletes the database. It has no place in any script.
- A published Docker port passes by `ufw`. The database has no `ports:` at all.
- `docker compose exec` in a script needs `-T`.
- A project with its own deploy order: use it, add what is missing.

Ideas taken from ln-63-deployment-engineer (levnikolaevich, MIT) and canary of gstack (MIT).
