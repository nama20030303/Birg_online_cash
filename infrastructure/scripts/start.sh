#!/bin/sh
set -eu
[ -f .env ] || { echo 'Create .env from .env.example first' >&2; exit 1; }
docker compose up --build -d
