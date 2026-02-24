#!/usr/bin/env bash
# Run seed from backend directory. Requires: venv, Postgres up, DATABASE_URL (e.g. localhost:5433 for Docker).
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  echo "Create venv first: python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
  exit 1
fi
. .venv/bin/activate
python3 -m scripts.seed_demo
