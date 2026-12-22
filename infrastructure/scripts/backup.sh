#!/bin/sh
set -eu
# Writes an unencrypted backup; store encrypted/off-site, with restrictive permissions.
umask 077
mkdir -p backups
docker compose exec -T db pg_dump -U playearn -Fc playearn > "backups/playearn-$(date -u +%Y%m%dT%H%M%SZ).dump"
