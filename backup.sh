#!/bin/sh
set -eu
umask 077
while :; do
    stamp=$(date -u +%Y%m%dT%H%M%SZ)
    target="/backups/trainer-$stamp.dump"
    pg_dump --format=custom --file="$target.partial"
    pg_restore --list "$target.partial" >/dev/null
    mv "$target.partial" "$target"
    printf '%s OK %s\n' "$(date -u +%FT%TZ)" "$target"
    sleep "${BACKUP_INTERVAL_SECONDS:-86400}"
done
