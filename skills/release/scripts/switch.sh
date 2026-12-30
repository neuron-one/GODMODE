#!/usr/bin/env bash
# Switches a docker compose project to a new release, proves it, and goes back by itself when the proof fails.
# Runs ON THE SERVER, from the new release folder's parent layout:
#   <root>/releases/<id>/...      unpacked code, one folder for each release
#   <root>/current  -> releases/<id>
#   <root>/release.conf           what differs between projects (see below), stays on the server
#
#   switch.sh <root> <id> [service ...]     no service = all of them
#   switch.sh <root> --back                 return to the release before the current one
#
# release.conf:
#   COMPOSE=deploy/docker-compose.yml       path inside the release; our images there: image: "example-web:${RELEASE}"
#   PROVE='curl -fsS -m 10 https://site/health | grep -q "$RELEASE"'   must fail when the new version does not work
#   BEFORE='docker compose exec -T db ...'  optional: backup, migration that the old version survives. A failure stops the release
#   PROVE_SECONDS=90  KEEP=3  MIN_FREE_GB=5
set -Eeuo pipefail
ROOT=${1:?root folder}; ID=${2:?release id or --back}; shift 2
name_ok() { case $1 in ''|.*|-*|*[!A-Za-z0-9._-]*) return 1 ;; esac; }     # it goes into paths and commands
[ "$ID" = "--back" ] || name_ok "$ID" || { echo "a release id may hold only letters, digits, dot, dash and underscore, and starts with a letter or a digit" >&2; exit 2; }
# shellcheck disable=SC1091
. "$ROOT/release.conf"
PROVE_SECONDS=${PROVE_SECONDS:-90}; KEEP=${KEEP:-3}; MIN_FREE_GB=${MIN_FREE_GB:-5}
log() { printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" | tee -a "$ROOT/releases.log"; }
[ -n "${PROVE:-}" ] || { echo "release.conf has no PROVE: a release that cannot be proven does not start" >&2; exit 2; }

if ! mkdir "$ROOT/.switching" 2>/dev/null; then echo "another release is running ($ROOT/.switching)" >&2; exit 2; fi
trap 'rmdir "$ROOT/.switching"' EXIT

BACK=0
OLD=$(basename "$(readlink "$ROOT/current" 2>/dev/null || true)")
if [ "$ID" = "--back" ]; then
  BACK=1                                                  # kept images are used as they are: no build, no BEFORE
  ID=$(awk '$2 == "live" { print $3 }' "$ROOT/releases.log" | grep -vx "$OLD" | tail -1)
  [ -n "$ID" ] || { echo "no earlier release in releases.log" >&2; exit 2; }
fi
[ -d "$ROOT/releases/$ID" ] || { echo "no folder releases/$ID" >&2; exit 2; }
free=$(df -Pk "$ROOT" | awk 'NR == 2 { print int($4 / 1048576) }')
[ "$free" -ge "$MIN_FREE_GB" ] || { echo "only $free GB free, a full disk stops the database too" >&2; exit 2; }

dc() { local id=$1; shift; RELEASE=$id docker compose -f "$ROOT/releases/$id/$COMPOSE" "$@"; }
prove() { # two good answers in a row, or the time is up
  local id=$1 good=0 end=$((SECONDS + PROVE_SECONDS))
  while [ "$SECONDS" -lt "$end" ]; do
    if RELEASE=$id bash -o pipefail -c "$PROVE" >/dev/null 2>&1; then good=$((good + 1)); [ "$good" -ge 2 ] && return 0; else good=0; fi
    sleep 2
  done
  return 1
}

log "start $ID (now ${OLD:-nothing})"
dc "$ID" config -q
if [ "$BACK" = 0 ]; then
  before=$(docker images --no-trunc --format '{{.Repository}}:{{.Tag}} {{.ID}}')
  dc "$ID" build "$@"                                                     # the old release keeps working meanwhile
  # written down: what this script made itself. Nothing else is ever deleted
  dc "$ID" config --images | grep -- ":$ID\$" | sort -u | while read -r image; do
    made=$(docker images --no-trunc --format '{{.Repository}}:{{.Tag}} {{.ID}}' "$image" | head -n 1)
    [ -z "$made" ] || grep -qxF -- "$made" <<<"$before" || echo "$made" >> "$ROOT/images.log"
  done || true
fi
if [ -n "${BEFORE:-}" ] && [ "$BACK" = 0 ]; then RELEASE=$ID bash -Eeuo pipefail -c 'cd "$1" && eval "$2"' _ "$ROOT/releases/$ID" "$BEFORE" || { log "stopped $ID: BEFORE failed, nothing was switched"; exit 1; }; fi

if dc "$ID" up -d --no-build "$@" && prove "$ID"; then
  ln -sfn "releases/$ID" "$ROOT/current"
  log "live $ID"
  # Only now, and only images this script made (images.log) for releases older than the last KEEP live ones.
  keep=$(awk '$2 == "live" { print $3 }' "$ROOT/releases.log" | tac | awk '!s[$0]++' | head -n "$KEEP")
  if [ -f "$ROOT/images.log" ]; then
    sort -u "$ROOT/images.log" | while read -r image made; do
      if grep -qxF -- "${image##*:}" <<<"$keep"; then echo "$image $made"; continue; fi
      now=$(docker images --no-trunc --format '{{.ID}}' "$image" | head -n 1)
      [ "$now" != "$made" ] || docker rmi "$image" >/dev/null 2>&1 || echo "$image $made"      # another image under the same name stays
    done > "$ROOT/images.new"
    mv "$ROOT/images.new" "$ROOT/images.log"
  fi
  exit 0
fi

log "failed $ID"
dc "$ID" ps -a || true
dc "$ID" logs --tail 40 "$@" || true
if [ -n "$OLD" ] && [ -d "$ROOT/releases/$OLD" ]; then
  dc "$OLD" up -d --no-build "$@" || true
  if prove "$OLD"; then log "back on $OLD, it answers"; else log "!! back on $OLD, and it does NOT answer: a person is needed now"; fi
else
  log "!! no earlier release to return to"
fi
exit 1
