#!/bin/sh
set -eu
umask 077

: "${S3_ENDPOINT:?S3_ENDPOINT is required}"
: "${S3_BUCKET:?S3_BUCKET is required}"

while :; do
stamp=$(date -u +%Y%m%dT%H%M%SZ)
filename="trainer-$stamp.dump"
target="/tmp/$filename"

echo "Creating PostgreSQL backup: $filename"
pg_dump --format=custom --file="$target"

echo "Checking backup archive..."
pg_restore --list "$target" >/dev/null

echo "Uploading backup to S3..."
aws --endpoint-url "$S3_ENDPOINT" \
    s3 cp "$target" "s3://$S3_BUCKET/$filename"

aws --endpoint-url "$S3_ENDPOINT" \
    s3api head-object \
    --bucket "$S3_BUCKET" \
    --key "$filename" >/dev/null

touch /tmp/backup-ready
echo "SUCCESS: s3://$S3_BUCKET/$filename"

rm -f "$target"
sleep "${BACKUP_INTERVAL_SECONDS:-86400}"
done
